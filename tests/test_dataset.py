import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
from router_policy_dataset import VERSION, load_cases, release_path, routing_view, router_request, task_input, verify
from export_public import remove_host_paths
from source_policy import policy, row_is_allowed
from source_stats import source_statistics

class DatasetTests(unittest.TestCase):
    def test_code_license_does_not_override_data_license(self):
        self.assertTrue(policy('finqa_official', ROOT)['public_data_allowed'])
        self.assertFalse(policy('routerbench_items', ROOT)['public_data_allowed'])
        self.assertFalse(policy('appworld_completion_readiness', ROOT)['public_data_allowed'])
        self.assertEqual(policy('tau2_cancellation_checkpoint', ROOT)['data_license'], 'mit')
        self.assertEqual(policy('public_terminal_recovery_slice', ROOT)['data_license'], 'apache-2.0')
        self.assertEqual(policy('tatqa_native', ROOT)['data_license'], 'cc-by-4.0')
        self.assertEqual(policy('spreadsheetbench_verified', ROOT)['data_license'], 'cc-by-sa-4.0')

    def test_source_statistics_match_every_published_case(self):
        columns = ['example_id', 'source', 'native_task_identity', 'task_group_id', 'evaluation_split', 'split_component_id']
        tracks = {t: load_cases(ROOT, track=t).select(columns).to_pylist() for t in ('main', 'auxiliary', 'matched')}
        rules = {r['source']: r for r in json.loads((release_path(ROOT) / 'sources.json').read_text())}
        actual = source_statistics(tracks, rules)
        for grouping, stem in [('source', 'source-counts'), ('upstream', 'upstream-counts')]:
            self.assertEqual(actual[grouping], json.loads((release_path(ROOT) / (stem + '.json')).read_text()))
            for r in actual[grouping]:
                self.assertEqual(r['cases'], r['development'] + r['probe_support'] + r['locked_test'])
                self.assertEqual(r['cases'], r['main_cases'] + r['auxiliary_cases'])
                self.assertLessEqual(r['qualified_matched_cases'], r['cases'])

    def test_coqa_only_explicitly_cleared_passage_domains(self):
        rule = policy('coqa', ROOT)
        for domain in ('gutenberg', 'wikipedia'):
            self.assertTrue(row_is_allowed({'source_ref_json': json.dumps({'source_qa_restoration': {'domain': domain}})}, rule))
        for domain in ('cnn', 'race', 'mctest', None):
            self.assertFalse(row_is_allowed({'source_ref_json': json.dumps({'source_qa_restoration': {'domain': domain}})}, rule))

    def test_actual_release_integrity_and_safe_views(self):
        manifest = verify(ROOT)
        rows = load_cases(ROOT, track='matched').to_pylist()
        self.assertGreater(len(rows), 0)
        self.assertEqual(len({r['example_id'] for r in rows}), len(rows))
        for row in rows:
            self.assertIn(row['dataset_version'], [VERSION] + manifest.get('inherited_row_dataset_versions', []))
            self.assertEqual(hashlib.sha256(row['prepared_worker_prompt'].encode()).hexdigest(), row['worker_prompt_sha256'])
            modes = json.loads(row['routing_views_json'])
            self.assertEqual(len(modes), 8)
            for mode in ('prompt_only', 'raw_history', 'typed_state', 'typed_state_judgments'):
                for phase in (False, True):
                    view = routing_view(row, mode, phase)
                    self.assertTrue(set(view) <= {'state', 'question', 'tool_registry', 'menu_status'})
                    self.assertNotIn('grader_spec_json', view)
                    self.assertNotIn('evaluator_only_metadata', view)
        summary = json.loads((release_path(ROOT) / 'summary.json').read_text())
        self.assertEqual(len(rows), summary['public_matched_cases'])
        self.assertEqual(manifest['dataset_version'], VERSION)

    def test_unknowns_are_not_qualified_and_candidates_are_explicit(self):
        with self.assertRaises(ValueError):
            routing_view({'annotation_disposition': 'codex_reviewed_honest_unknown'})
        row = load_cases(ROOT, track='matched').to_pylist()[0]
        candidates = [dict(id='small-low', model='example-small', effort='low')]
        request = router_request(row, candidates, {'unit': 'USD_per_million_tokens'})
        self.assertEqual(request['candidates'], candidates)
        self.assertNotIn('grader_spec_json', request)
        with self.assertRaises(ValueError):
            router_request(row, candidates * 2, {})

    def test_gold_and_history_do_not_enter_task_projection(self):
        poisoned = dict(router_input_json=json.dumps(dict(state={'request': 'Hello'}, question='Answer', gold='EVALUATOR_ONLY')),
                        grader_spec_json='EVALUATOR_ONLY', candidate_history_json='EVALUATOR_ONLY')
        self.assertNotIn('EVALUATOR_ONLY', json.dumps(task_input(poisoned)))

    def test_paths_are_bounded_and_tampering_is_detected(self):
        for version in ('../private', '/tmp', '..'):
            with self.assertRaises(ValueError):
                release_path(ROOT, version)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            release = root / 'data/releases' / VERSION
            release.mkdir(parents=True)
            (release / 'sample.txt').write_text('changed')
            (release / 'manifest.json').write_text(json.dumps(dict(dataset_version=VERSION, files_sha256={'sample.txt': '0' * 64})))
            with self.assertRaises(ValueError):
                verify(root)
        original = {'reference': 42, 'asset': '/Users/PRIVATE/example', 'relative_asset': 'work/benchmark_v6/private.json'}
        redacted = remove_host_paths(original)
        self.assertEqual(original['asset'], '/Users/PRIVATE/example')
        self.assertEqual(redacted['reference'], 42)
        self.assertTrue(redacted['asset'].startswith('external-asset-reference:'))
        self.assertNotIn('work/benchmark_v6/', redacted['relative_asset'])

if __name__ == '__main__':
    unittest.main()
