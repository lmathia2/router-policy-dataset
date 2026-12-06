from copy import deepcopy
import hashlib
import json
import unittest

from router_policy_dataset import worker_request, native_router_request
from router_policy_dataset.provider_requests import openai_responses_request, anthropic_messages_request
from router_policy_dataset.qualified_requests import digest, input_signature, PROFILE


class QualifiedRequests(unittest.TestCase):
    def case(self):
        text = 'The complete qualified task, including supplied context.'
        messages = [{'role': 'user', 'content': text}]
        context = dict(messages=messages, tools=[], active_benchmark_instructions='Response only.')
        bodies = {'openai': dict(instructions='Response only.', input=messages, tools=[],
                                 store=False, max_output_tokens=1024),
                  'anthropic': dict(system='Response only.', messages=messages, tools=[], max_tokens=1024)}
        row = dict(dataset_version='2026.12.06', example_id='fixture', worker_protocol='fixture',
                   prepared_worker_prompt=text, worker_prompt_sha256=hashlib.sha256(text.encode()).hexdigest(),
                   messages=messages, messages_sha256=digest(messages), router_input_json='{}',
                   release_native_verified=True, release_public_grader_closed=True,
                   release_generation_ready=True, release_primary_scoring_eligible=True, case_track='main',
                   grader_spec_json='EVALUATOR_ONLY_SECRET')
        profile = dict(schema_version=1, native_contract_protocol='fixture', source_only=True,
                       tools_execution_allowed=False, provider_templates=bodies,
                       provider_input_sha256={k: input_signature(v) for k, v in bodies.items()},
                       neutral_worker_context=context, neutral_worker_context_sha256=digest(context),
                       source_binding=dict(example_id='fixture', worker_prompt_sha256=row['worker_prompt_sha256'],
                                           messages_sha256=row['messages_sha256'],
                                           router_input_sha256=hashlib.sha256(b'{}').hexdigest(), worker_protocol='fixture'))
        row['release_execution_profile_json'] = json.dumps({PROFILE: profile})
        for provider, value in profile['provider_input_sha256'].items():
            row['effective_native_request_' + provider + '_sha256'] = value
        return row, bodies

    def test_exact_qualified_bodies_only_model_and_cap_change(self):
        row, expected = self.case()
        old = deepcopy(row)
        for provider, call, options in [('openai', openai_responses_request, {'max_output_tokens': 4096}),
                                         ('anthropic', anthropic_messages_request, {'max_tokens': 4096})]:
            body = call(row, model='candidate', **options)
            self.assertEqual(input_signature(body), input_signature(expected[provider]))
            self.assertEqual(body['model'], 'candidate')
            self.assertNotIn('EVALUATOR_ONLY_SECRET', json.dumps(body))
            with self.assertRaises(ValueError):
                call(row, model='', **options)
        self.assertEqual(row, old)
        result = worker_request(row)
        self.assertTrue(result['eligible_for_scored_evaluation'])
        self.assertFalse(result['tools_execution_allowed'])
        request = native_router_request(row, [dict(id='m-low', model='m', effort='low')], {})
        self.assertEqual(request['task']['messages'], result['messages'])

    def test_input_template_context_and_hash_poisons_rejected(self):
        row, _ = self.case()
        for key, value in [('prepared_worker_prompt', 'changed'), ('messages', []),
                           ('router_input_json', '{"changed":true}'),
                           ('effective_native_request_openai_sha256', '0' * 64)]:
            bad = dict(row, **{key: value})
            with self.assertRaises(ValueError):
                openai_responses_request(bad, model='m')
        for path in ('provider', 'context', 'source_only', 'cap'):
            bad = deepcopy(row)
            p = json.loads(bad['release_execution_profile_json'])
            if path == 'provider': p[PROFILE]['provider_templates']['openai']['instructions'] = 'changed'
            if path == 'context': p[PROFILE]['neutral_worker_context']['messages'] = []
            if path == 'source_only': p[PROFILE]['source_only'] = False
            if path == 'cap': p[PROFILE]['provider_templates']['openai']['max_output_tokens'] = 0
            bad['release_execution_profile_json'] = json.dumps(p)
            with self.assertRaises(ValueError):
                worker_request(bad)


if __name__ == '__main__':
    unittest.main()
