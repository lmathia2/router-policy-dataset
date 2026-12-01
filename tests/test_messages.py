from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router_policy_dataset.messages import (MESSAGE_TYPE, build_case_messages,
    native_messages, normalize_messages, validate_messages, worker_request)


def conversation():
    return [dict(role='system', content='Keep the original system instruction.'),
            dict(role='developer', content='Keep the developer instruction.'),
            dict(role='user', content='Inspect two files.'),
            dict(role='assistant', content=None, tool_calls=[
                dict(id='a', type='function', function=dict(name='read', arguments='{"path": "a"}')),
                dict(id='b', type='function', function=dict(name='read', arguments='{"path":"b"}'))]),
            dict(role='tool', tool_call_id='b', name='read', content='File B contents'),
            dict(role='tool', tool_call_id='a', name='read', content='File A contents')]


def case(messages=None, decision=False):
    source = messages or conversation()
    visible = dict(state=dict(messages=source, permissions=dict(live_tools=False)),
                   question=dict(worker_decision=dict(instructions='Return continue, finish or escalate.')) if decision else {},
                   tool_registry=[dict(type='function', function=dict(name='read', parameters=dict(type='object')))],
                   menu_status='original_registry')
    row = dict(router_input_json=json.dumps(visible), grader_spec_json='SECRET_GRADER',
               candidate_history_json='SECRET_CANDIDATE_RESULT', grader_ready=True)
    return dict(row, **build_case_messages(row))


class MessageTests(unittest.TestCase):
    def test_roles_parallel_results_and_exact_arguments_round_trip(self):
        source = conversation()
        canonical = normalize_messages(source)
        self.assertEqual(native_messages(canonical), source)
        self.assertEqual([m['source_message_index'] for m in canonical], list(range(6)))
        table = pa.Table.from_pylist([dict(messages=canonical)], schema=pa.schema([('messages', MESSAGE_TYPE)]))
        sink = pa.BufferOutputStream()
        pq.write_table(table, sink)
        recovered = pq.read_table(pa.BufferReader(sink.getvalue())).to_pylist()[0]['messages']
        self.assertEqual(native_messages(recovered), source)
        self.assertEqual(recovered[3]['tool_calls'][0]['arguments'], '{"path": "a"}')

    def test_invalid_tool_linkage_is_rejected_not_repaired(self):
        for mutation in ('wrong_id', 'duplicate_result', 'new_turn', 'missing_result', 'wrong_name'):
            messages = conversation()
            if mutation == 'wrong_id':
                messages[-1]['tool_call_id'] = 'unknown'
            elif mutation == 'duplicate_result':
                messages.append(deepcopy(messages[-1]))
            elif mutation == 'new_turn':
                messages.insert(-1, dict(role='user', content='Interleaved before pending result'))
            elif mutation == 'missing_result':
                messages.pop()
            else:
                messages[-1]['name'] = 'different_tool'
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                validate_messages(normalize_messages(messages))

    def test_duplicate_calls_and_non_assistant_calls_are_rejected(self):
        source = conversation()
        source[3]['tool_calls'][1]['id'] = 'a'
        with self.assertRaises(ValueError):
            validate_messages(normalize_messages(source))
        source = conversation()
        source[3]['role'] = 'user'
        with self.assertRaises(ValueError):
            validate_messages(normalize_messages(source))

    def test_content_blocks_and_metadata_are_preserved(self):
        source = [dict(role='user', content=[dict(type='text', text='Read this figure.'),
                  dict(type='image_url', image_url=dict(url='https://example.test/image.png', detail='high'))],
                  timestamp='source-time', arbitrary_source_field={'a': 1})]
        canonical = normalize_messages(source)
        native = native_messages(canonical)
        self.assertEqual(native[0]['content'], source[0]['content'])
        metadata = json.loads(canonical[0]['source_metadata_json'])
        self.assertEqual(metadata['source_fields']['timestamp'], 'source-time')
        self.assertEqual(metadata['source_fields']['arbitrary_source_field'], {'a': 1})

    def test_evaluator_metadata_is_not_retained_in_message_projection(self):
        source = [dict(role='user', content='Actual source request.', has_answer=True,
                       metadata=dict(gold_answer='DO_NOT_ROUTE', timestamp='source-time'))]
        canonical = normalize_messages(source)
        self.assertNotIn('DO_NOT_ROUTE', json.dumps(canonical))
        self.assertNotIn('has_answer', canonical[0]['source_metadata_json'])
        self.assertEqual(native_messages(canonical), [dict(role='user',content='Actual source request.')])
        blocks = normalize_messages([dict(role='user',content=[dict(type='text',text='Source text',has_answer=True),
            dict(type='image_url',image_url=dict(url='https://example.test/a.png',detail='high',gold='PRIVATE'))])])
        native = native_messages(blocks)
        self.assertNotIn('has_answer',json.dumps(native))
        self.assertNotIn('PRIVATE',json.dumps(native))

    def test_unknown_content_is_stored_but_not_executable(self):
        source = [dict(role='user', content=[dict(type='unsupported_custom_block', payload='retained')])]
        canonical = normalize_messages(source)
        self.assertEqual(json.loads(canonical[0]['content'][0]['source_json']), source[0]['content'][0])
        with self.assertRaises(ValueError):
            native_messages(canonical)

    def test_flat_tool_calls_are_normalized_without_inventing_ids(self):
        source = [dict(role='assistant', content=None, reasoning='source reasoning metadata',
                      tool_calls=[dict(id='real-id', name='read', arguments={'path': 'a'})]),
                  dict(role='tool', tool_call_id='real-id', content='contents')]
        canonical = normalize_messages(source)
        native = native_messages(canonical)
        self.assertEqual(native[0]['tool_calls'][0]['id'], 'real-id')
        self.assertEqual(json.loads(native[0]['tool_calls'][0]['function']['arguments']), {'path': 'a'})
        self.assertNotIn('reasoning', native[0])
        self.assertEqual(json.loads(canonical[0]['source_metadata_json'])['source_fields']['reasoning'], 'source reasoning metadata')
        source[0]['tool_calls'][0].pop('id')
        with self.assertRaises(ValueError):
            native_messages(normalize_messages(source))

    def test_single_turn_and_structured_state_share_one_schema(self):
        source = [dict(role='user', content='Exact single prompt\nwith whitespace.')]
        row = case(source)
        self.assertEqual(row['message_mode'], 'single_turn')
        self.assertEqual(native_messages(row), source)
        fallback = build_case_messages(dict(prompt='Exact standalone prompt\n  unchanged.'))
        self.assertEqual(native_messages(fallback), [dict(role='user',content='Exact standalone prompt\n  unchanged.')])
        visible = dict(state=dict(records=[1, 2], policy='Count records.'),
                       question=dict(worker_request=dict(instructions='Return an integer.')),
                       tool_registry=None, menu_status='not_applicable')
        row = dict(router_input_json=json.dumps(visible))
        row.update(build_case_messages(row))
        self.assertEqual(row['message_mode'], 'structured_state')
        request = worker_request(row)
        self.assertTrue(request['request_eligible'])
        self.assertIn('Count records.', json.dumps(request['messages']))
        self.assertIn('Return an integer.', json.dumps(request['messages']))

    def test_no_history_preserves_exact_frozen_prompt_without_evaluator_columns(self):
        visible = dict(state=dict(records=[1,2],worker_generation_protocol=dict(id='artifact-python-v1')),
                       question=dict(worker_request=dict(instructions='Generate the artifact.')),
                       tool_registry=None,menu_status='not_applicable')
        prompt='Frozen renderer prefix\nEXACT source input and output contract.\n  Keep whitespace.'
        row=dict(router_input_json=json.dumps(visible),prepared_worker_prompt=prompt,
                 grader_spec_json='PRIVATE_GRADER',candidate_history_json='PRIVATE_RESULTS')
        row.update(build_case_messages(row))
        self.assertEqual(row['message_mode'],'structured_state')
        self.assertEqual(native_messages(row),[dict(role='user',content=prompt)])
        request=worker_request(row)
        self.assertEqual(request['messages'],[dict(role='user',content=prompt)])
        self.assertNotIn('PRIVATE_GRADER',json.dumps(request))
        self.assertNotIn('PRIVATE_RESULTS',json.dumps(request))

    def test_decision_history_keeps_native_roles_and_explicit_review_gap(self):
        row = case(decision=True)
        request = worker_request(row)
        self.assertEqual(request['execution_mode'], 'decision_on_trace')
        self.assertEqual(request['messages'][:6], conversation())
        self.assertIn('Return continue, finish or escalate.', json.dumps(request['messages']))
        self.assertFalse(request['eligible_for_scored_evaluation'])
        self.assertEqual(request['execution_qualification'], 'requires_contract_review')
        self.assertNotIn('SECRET_GRADER', json.dumps(request))
        self.assertNotIn('SECRET_CANDIDATE_RESULT', json.dumps(request))
        request['messages'][0]['content'] = 'caller mutation'
        self.assertEqual(native_messages(row)[0]['content'], conversation()[0]['content'])

    def test_missing_or_incompatible_tool_registry_never_becomes_eligible(self):
        row = case()
        visible = json.loads(row['router_input_json'])
        for registry in (None, [dict(function=dict(name='unrelated', parameters={}))],
                         [dict(function=dict(name='read')), dict(function=dict(name='read'))]):
            visible['tool_registry'] = registry
            row['router_input_json'] = json.dumps(visible)
            request = worker_request(row)
            self.assertFalse(request['request_eligible'])
            self.assertIsNone(request['messages'])
            self.assertFalse(request['eligible_for_scored_evaluation'])

    def test_all_published_sources_normalize_without_losing_rows(self):
        release = ROOT / 'data/releases/2026.11.28.1'
        count, reasons = 0, {}
        for track in ('main', 'auxiliary'):
            for path in (release / track).glob('*.parquet'):
                for row in pq.read_table(path, columns=['router_input_json']).to_pylist():
                    built = build_case_messages(row)
                    self.assertTrue(built['messages'])
                    count += 1
                    if not built['native_execution_eligible']:
                        reason = built['native_execution_reason']
                        reasons[reason] = reasons.get(reason, 0) + 1
        self.assertEqual(count, 53469)
        # Some constructed observations lack a source assistant call. They stay
        # storable and explicitly ineligible rather than inventing linkage.
        self.assertTrue(all(isinstance(k, str) for k in reasons))


if __name__ == '__main__':
    unittest.main()
