"""Read source-only request templates that were qualified with this release."""
from copy import deepcopy
import hashlib
import json

PROFILE = 'qualified_native_request_profile_v1'
VERSION = '2026.12.06'
SUPPORTED_VERSIONS = ('2026.12.06', '2026.12.06.1', '2026.12.07.1')


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)


def digest(value):
    return hashlib.sha256(encoded(value).encode()).hexdigest()


def input_signature(body):
    return digest({k: v for k, v in body.items() if k not in ('model', 'max_output_tokens', 'max_tokens')})


def profile(case):
    if case.get('dataset_version') not in SUPPORTED_VERSIONS:
        raise ValueError('Qualified request templates require one of ' + ', '.join(SUPPORTED_VERSIONS))
    value = json.loads(case.get('release_execution_profile_json') or '{}').get(PROFILE)
    if (not isinstance(value, dict) or type(value.get('schema_version')) is not int
            or value['schema_version'] != 1 or value.get('source_only') is not True
            or value.get('tools_execution_allowed') is not False):
        raise ValueError('Missing qualified source-only request profile')
    binding = dict(example_id=case['example_id'], worker_prompt_sha256=case['worker_prompt_sha256'],
                   messages_sha256=case['messages_sha256'],
                   router_input_sha256=hashlib.sha256(case['router_input_json'].encode()).hexdigest(),
                   worker_protocol=case['worker_protocol'])
    if (value.get('source_binding') != binding
            or hashlib.sha256(case['prepared_worker_prompt'].encode()).hexdigest() != binding['worker_prompt_sha256']
            or digest(case['messages']) != binding['messages_sha256']):
        raise ValueError('Qualified request source binding changed')
    templates = value.get('provider_templates', {})
    if set(templates) != {'openai', 'anthropic'}:
        raise ValueError('Both qualified provider templates are required')
    for provider, body in templates.items():
        expected = value.get('provider_input_sha256', {}).get(provider)
        if (not isinstance(body, dict) or 'model' in body or not expected
                or input_signature(body) != expected
                or case.get('effective_native_request_' + provider + '_sha256') != expected):
            raise ValueError('Qualified provider input changed: ' + provider)
        for key in ('max_output_tokens', 'max_tokens'):
            if key in body and (type(body[key]) is not int or body[key] <= 0):
                raise ValueError('Invalid qualified output-token cap')
    context = value.get('neutral_worker_context')
    if (not isinstance(context, dict)
            or set(context) != {'messages', 'tools', 'active_benchmark_instructions'}
            or not isinstance(context['messages'], list) or not context['messages']
            or not isinstance(context['tools'], list)
            or not isinstance(context['active_benchmark_instructions'], str)
            or digest(context) != value.get('neutral_worker_context_sha256')):
        raise ValueError('Qualified worker context changed')
    return value


def request_template(case, provider):
    if provider not in ('openai', 'anthropic'):
        raise ValueError('Unknown provider')
    return deepcopy(profile(case)['provider_templates'][provider])


def worker_request(case):
    value = profile(case)
    result = deepcopy(value['neutral_worker_context'])
    native = case.get('release_native_verified') is True
    result.update(request_eligible=native, native_execution_eligible=native,
                  native_execution_reason='Qualified release request template',
                  native_contract_protocol=value['native_contract_protocol'],
                  execution_mode=case.get('message_mode'),
                  execution_qualification=case.get('execution_qualification'),
                  eligible_for_scored_evaluation=bool(native and case.get('release_public_grader_closed') is True
                                                     and case.get('release_generation_ready') is True),
                  primary_scoring_eligible=case.get('release_primary_scoring_eligible') is True,
                  scoring_track=case.get('case_track'),
                  tool_registry_status='qualified_offline_request_context',
                  message_projection_version=PROFILE, tools_execution_allowed=False,
                  response_generation_performed=False)
    return result
