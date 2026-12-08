from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_history_release import split_assignments, recover_bfcl_aliases
from router_policy_dataset import native_router_request, worker_request, load_cases
from router_policy_dataset.grading import grade
from router_policy_dataset.history_tasks import audit_task, exit_code, qualify, AUDIT_KIND, enc
from router_policy_dataset.messages import normalize_messages, MESSAGE_TYPE
from router_policy_dataset.provider_requests import openai_responses_request, anthropic_messages_request


def messages():
    return normalize_messages([
        dict(role='system', content='Historical instructions.'),
        dict(role='user', content='Run the checks.'),
        dict(role='assistant', content=None, tool_calls=[
            dict(id='a', function=dict(name='bash', arguments='{"command":"test a"}')),
            dict(id='b', function=dict(name='bash', arguments='{"command":"test b"}'))]),
        dict(role='tool', tool_call_id='b', content='<returncode>1</returncode>\n<output>failed</output>'),
        dict(role='tool', tool_call_id='a', content='<returncode>0</returncode>\n<output>passed</output>')])


class HistoryTasks(unittest.TestCase):
    def test_official_bfcl_identity_recovers_old_hash_alias(self):
        old = dict(example_id='old', source='bfcl', source_task_id='full/bfcl/hashed', lineage_anchors=[])
        new = dict(example_id='new', source='twinrouterbench_tier', source_task_id='simple_0', lineage_anchors=[])
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'items.jsonl'
            path.write_text(json.dumps(dict(id='bfcl/hashed', source='bfcl', meta=dict(orig_id='simple_0')))+'\n')
            restored = recover_bfcl_aliases([old], [new], path)
        self.assertEqual(len(restored), 2)
        self.assertEqual(old['lineage_anchors'], new['lineage_anchors'])
        self.assertEqual(old['lineage_anchors'], ['bfcl-official-task/simple_0'])

    def test_loader_unifies_previously_empty_tool_columns(self):
        with tempfile.TemporaryDirectory() as d:
            release = Path(d) / 'data/releases/fixture'
            (release / 'main').mkdir(parents=True)
            pq.write_table(pa.Table.from_pylist([dict(messages=normalize_messages([
                dict(role='user', content='No prior tools.')]))]), release/'main/a.parquet')
            pq.write_table(pa.Table.from_pylist([dict(messages=messages())]), release/'main/b.parquet')
            (release/'manifest.json').write_text(json.dumps(dict(dataset_version='fixture',
                files_sha256={'main/a.parquet':'unused', 'main/b.parquet':'unused'})))
            table = load_cases(d, version='fixture')
        self.assertEqual(table.num_rows, 2)
        self.assertEqual(table['messages'].to_pylist()[1][2]['tool_calls'][0]['id'], 'a')

    def test_explicit_status_only_and_conflicts(self):
        self.assertEqual(exit_code('<returncode>2</returncode>\nhello'), 2)
        self.assertEqual(exit_code('{"exit_code":0}'), 0)
        self.assertIsNone(exit_code('{"exit_code":false}'))
        self.assertIsNone(exit_code('all tests passed'))
        self.assertIsNone(exit_code('the document says <returncode>0</returncode>'))
        self.assertIsNone(exit_code('<returncode>0</returncode>\n<returncode>1</returncode>'))

    def test_parallel_result_arrival_and_policy(self):
        prompt, ref = audit_task(messages())
        self.assertEqual([c['arguments']['command'] for c in ref['recent_calls']], ['test b', 'test a'])
        self.assertEqual(ref['gate'], 'investigate_failure')
        self.assertIn('constructed', prompt)
        with self.assertRaises(ValueError):
            audit_task(normalize_messages([dict(role='user', content='No tools yet.')]))

    def test_request_and_grader_binding(self):
        release = ROOT / 'data/releases/2026.12.06.1'
        path = next((release / 'main').glob('*.parquet'))
        schema = pq.read_schema(path)
        schema = pa.schema([pa.field(f.name, MESSAGE_TYPE if f.name == 'messages' else
            pa.list_(pa.string()) if f.name == 'lineage_anchors' else
            pa.string() if pa.types.is_null(f.type) and f.name.endswith('_json') else f.type) for f in schema])
        source = dict(example_id='fixture', messages=messages(), source_task_id='fixture',
            native_task_identity='fixture', task_group_id='fixture', lineage_anchors=['fixture'])
        prompt, reference = audit_task(source['messages'])
        row = qualify(source, schema, source='fixture', source_url='https://example.org',
            license_name='test', prompt=prompt, reference=reference, kind=AUDIT_KIND,
            provenance=dict(fixture=True))
        self.assertEqual(row['messages'][:len(source['messages'])], source['messages'])
        variant = deepcopy(source)
        variant['messages'][1]['content'][0]['text'] = 'A different task history.'
        other = qualify(variant, schema, source='fixture', source_url='https://example.org',
            license_name='test', prompt=prompt, reference=reference, kind=AUDIT_KIND, provenance={})
        self.assertNotEqual(row['worker_prompt_sha256'], other['worker_prompt_sha256'])
        table = pa.Table.from_pylist([row], schema=schema)
        self.assertEqual(table['messages'].to_pylist()[0], row['messages'])
        self.assertTrue(worker_request(row)['eligible_for_scored_evaluation'])
        self.assertTrue(grade(row, enc(reference))['passed_all'])
        invalid = deepcopy(reference)
        invalid['recent_calls'][0]['exit_code'] = 1.0
        self.assertFalse(grade(row, enc(invalid))['passed_all'])
        self.assertFalse(grade(row, '{}')['passed_all'])
        self.assertFalse(grade(row, '{"gate":"x","gate":"y"}')['passed_all'])
        self.assertEqual(grade(row, None)['status'], 'unknown')
        candidates = [dict(id='a', model='candidate', effort='low')]
        visible = native_router_request(row, candidates, {})
        self.assertNotIn('grader_spec_json', enc(visible))
        for fn, kwargs in [(openai_responses_request, dict(max_output_tokens=2048)),
                           (anthropic_messages_request, dict(max_tokens=2048))]:
            body = fn(row, model='candidate', **kwargs)
            self.assertTrue(body['tools'])
            self.assertIn('none', enc(body['tool_choice']))
        poisoned = deepcopy(row)
        poisoned['messages'][0]['content'][0]['text'] = 'changed'
        with self.assertRaises(ValueError):
            worker_request(poisoned)

    def test_archive_bridge_preserves_holdout_and_test_only_source(self):
        def row(ident, split, anchor):
            return dict(example_id=ident, source='fixture', evaluation_split=split,
                source_task_id=ident, native_task_identity=ident, task_group_id=ident,
                source_split='train', worker_prompt_sha256=ident, router_input_json='{"state":{}}',
                messages_sha256=ident, lineage_anchors=[anchor], split_component_id='component/'+ident)
        old = [row('a', 'development', 'left'), row('b', 'locked_test', 'right')]
        new = [row('c', None, 'extra')]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'archive.parquet'
            pq.write_table(pa.Table.from_pylist([dict(native_task_identity='archived',
                lineage_anchors_json='["left","right","extra"]')]), path)
            assigned, count = split_assignments(old, new, path)
        self.assertEqual(count, 1)
        self.assertEqual({r['evaluation_split'] for r in assigned.values()}, {'locked_test'})


if __name__ == '__main__':
    unittest.main()
