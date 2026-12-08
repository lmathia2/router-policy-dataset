"""Typed conversation storage and source-only native request construction.

This module constructs requests; it never sends them or reads evaluator answers.
Changing historical-message framing does not qualify an existing response grader.
"""
from copy import deepcopy
import json

import pyarrow as pa

MESSAGE_PROJECTION_VERSION = 'native-messages-v1'
BLOCK_TYPE = pa.struct([('type', pa.string()), ('text', pa.string()), ('uri', pa.string()),
                       ('mime_type', pa.string()), ('source_json', pa.string())])
TOOL_CALL_TYPE = pa.struct([('id', pa.string()), ('type', pa.string()),
                           ('name', pa.string()), ('arguments', pa.string())])
MESSAGE_TYPE = pa.list_(pa.struct([
    ('role', pa.string()), ('content', pa.list_(BLOCK_TYPE)),
    ('tool_calls', pa.list_(TOOL_CALL_TYPE)), ('tool_call_id', pa.string()),
    ('name', pa.string()), ('source_message_index', pa.int32()),
    ('source_metadata_json', pa.string()),
]))
ROLES = {'system', 'developer', 'user', 'assistant', 'tool'}
MODES = {'single_turn', 'structured_state', 'native_continuation', 'decision_on_trace',
         'observed_trace_only'}
_MESSAGE_KEYS = {'role', 'content', 'tool_calls', 'tool_call_id', 'name',
                 'source_message_index', 'source_metadata_json'}
_BLOCK_KEYS = {'type', 'text', 'uri', 'mime_type', 'source_json'}
_CALL_KEYS = {'id', 'type', 'name', 'arguments'}
_EVALUATOR_METADATA = ('answer', 'label', 'correct', 'gold', 'reference', 'ground_truth', 'expected',
                       'reward', 'score', 'eval_', 'is_correct', 'success', 'outcome',
                       'evaluation', 'grader', 'solution', 'final_response', 'judgment')


def _enc(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def _read(value):
    return json.loads(value) if isinstance(value, str) else deepcopy(value)


def _source_metadata(value):
    if isinstance(value, dict):
        return {k: _source_metadata(v) for k, v in value.items()
                if not any(word in k.lower() for word in _EVALUATOR_METADATA)}
    if isinstance(value, list):
        return [_source_metadata(v) for v in value]
    return deepcopy(value)


def _block(part):
    result = dict(type='opaque', text=None, uri=None, mime_type=None, source_json=None)
    if isinstance(part, str):
        result.update(type='text', text=part)
    elif isinstance(part, dict):
        kind = part.get('type')
        if kind in ('text', 'input_text', 'output_text') and isinstance(part.get('text'), str):
            result.update(type='text', text=part['text'])
        elif kind in ('image_url', 'input_image'):
            uri = part.get('image_url')
            if isinstance(uri, dict):
                uri = uri.get('url')
            if not isinstance(uri, str):
                raise ValueError('Image block requires an explicit image URL')
            result.update(type='image_url', uri=uri)
        else:
            result['type'] = kind if isinstance(kind, str) else 'opaque'
        result['source_json'] = _enc(part)
    else:
        result['source_json'] = _enc(part)
    return result


def normalize_messages(source):
    """Preserve source role order, text, tool links and non-executed metadata.

    Syntactically valid but unpaired source histories remain storable. Call
    validate_messages before constructing an executable native request.
    """
    source = _read(source)
    if not isinstance(source, list) or not source:
        raise ValueError('A nonempty ordered message list is required')
    output = []
    for index, original in enumerate(source):
        if not isinstance(original, dict) or original.get('role') not in ROLES:
            raise ValueError('Every message requires a recognized source role')
        content = original.get('content')
        if content is None:
            blocks, shape = [], 'null'
        elif isinstance(content, str):
            blocks, shape = [_block(content)], 'string'
        elif isinstance(content, list):
            blocks, shape = [_block(v) for v in content], 'list'
        else:
            raise ValueError('Message content must be text, content blocks or null')
        calls = []
        for call in original.get('tool_calls') or []:
            if not isinstance(call, dict):
                raise ValueError('Tool calls must be objects')
            function = call.get('function', call)
            if not isinstance(function, dict):
                raise ValueError('Tool function must be an object')
            arguments = function.get('arguments', '')
            calls.append(dict(id=call.get('id'), type=call.get('type') or 'function',
                              name=function.get('name'),
                              arguments=arguments if isinstance(arguments, str) else _enc(arguments)))
        extra = {k: _source_metadata(v) for k, v in original.items()
                 if k not in {'role', 'content', 'tool_calls', 'tool_call_id', 'name', 'source_message_index'}
                 and not any(word in k.lower() for word in _EVALUATOR_METADATA)}
        # Unknown call fields, flat call syntax and non-string argument objects
        # are retained as source metadata, not interpreted as model instructions.
        if any(set(v) - {'id', 'type', 'function'} or not isinstance(v.get('function'), dict)
               or set(v.get('function', {})) - {'name', 'arguments'}
               or not isinstance(v.get('function', {}).get('arguments', ''), str)
               for v in original.get('tool_calls') or []):
            extra['original_tool_calls'] = deepcopy(original['tool_calls'])
        if original.get('function_call'):
            extra['unsupported_legacy_function_call'] = deepcopy(original['function_call'])
        output.append(dict(role=original['role'], content=blocks, tool_calls=calls,
                           tool_call_id=original.get('tool_call_id'), name=original.get('name'),
                           source_message_index=original.get('source_message_index', index),
                           source_metadata_json=_enc(dict(content_shape=shape, source_fields=extra))))
    return output


def validate_messages(messages, require_closed=True):
    """Validate canonical shape and tool-call/result linkage without executing."""
    if not isinstance(messages, list) or not messages:
        raise ValueError('A nonempty ordered message list is required')
    pending, seen = {}, set()
    for message in messages:
        if not isinstance(message, dict) or set(message) != _MESSAGE_KEYS or message['role'] not in ROLES:
            raise ValueError('Invalid canonical message shape or role')
        if not isinstance(message['content'], list) or not isinstance(message['tool_calls'], list):
            raise ValueError('Content and tool calls must be lists')
        for block in message['content']:
            if not isinstance(block, dict) or set(block) != _BLOCK_KEYS or not isinstance(block['type'], str):
                raise ValueError('Invalid canonical content block')
            if any(block[k] is not None and not isinstance(block[k], str)
                   for k in ('text', 'uri', 'mime_type', 'source_json')):
                raise ValueError('Content-block values must be strings or null')
            if block['type'] == 'text' and not isinstance(block['text'], str):
                raise ValueError('Text block must retain source text')
            if block['source_json'] is not None:
                _read(block['source_json'])
        for field in ('name', 'tool_call_id', 'source_metadata_json'):
            if message[field] is not None and not isinstance(message[field], str):
                raise ValueError('Message metadata must be a string or null')
        if message['source_message_index'] is not None and type(message['source_message_index']) is not int:
            raise ValueError('Source message index must be an integer or null')
        metadata = _read(message['source_metadata_json']) if message['source_metadata_json'] else {}
        if metadata.get('source_fields', {}).get('unsupported_legacy_function_call'):
            raise ValueError('Legacy function calls lack verified tool-call IDs')
        role = message['role']
        if pending and role != 'tool':
            raise ValueError('New message precedes pending tool results')
        if role != 'assistant' and message['tool_calls']:
            raise ValueError('Only assistant messages can contain tool calls')
        for call in message['tool_calls']:
            if not isinstance(call, dict) or set(call) != _CALL_KEYS:
                raise ValueError('Invalid canonical tool call')
            if any(not isinstance(call[k], str) or not call[k] for k in ('id', 'type', 'name')):
                raise ValueError('Tool calls require explicit IDs, types and names')
            if call['type'] != 'function' or not isinstance(call['arguments'], str):
                raise ValueError('Only source-explicit function calls are supported')
            if call['id'] in seen:
                raise ValueError('Tool call ID is reused')
            seen.add(call['id'])
            pending[call['id']] = call['name']
        if role == 'tool':
            ident = message['tool_call_id']
            if ident not in pending:
                raise ValueError('Unpaired or duplicate tool result')
            if message['name'] is not None and message['name'] != pending[ident]:
                raise ValueError('Tool result name differs from its call')
            del pending[ident]
        elif message['tool_call_id'] is not None:
            raise ValueError('Only a tool result can carry tool_call_id')
    if require_closed and pending:
        raise ValueError('Conversation ends with unanswered tool calls')
    return messages


def native_messages(case_or_messages):
    """Return ordinary native role/content/tool_calls messages from typed storage."""
    messages = case_or_messages.get('messages') if isinstance(case_or_messages, dict) else case_or_messages
    messages = _read(messages)
    validate_messages(messages)
    output = []
    for message in messages:
        metadata = _read(message['source_metadata_json']) if message['source_metadata_json'] else {}
        blocks = message['content']
        if metadata.get('content_shape') == 'string' and all(v['type'] == 'text' for v in blocks):
            content = ''.join(v['text'] for v in blocks)
        elif not blocks:
            content = None
        else:
            content = []
            for block in blocks:
                if block['type'] == 'text':
                    content.append(dict(type='text', text=block['text']))
                elif block['type'] == 'image_url':
                    original = _read(block['source_json']) if block['source_json'] else {}
                    image = original.get('image_url')
                    if not isinstance(image, dict):
                        image = dict(url=block['uri'])
                    content.append(dict(type='image_url', image_url={k:deepcopy(image[k])
                        for k in ('url','detail') if k in image}))
                else:
                    raise ValueError('Unsupported native content type: ' + block['type'])
        value = dict(role=message['role'], content=content)
        if content is None and not (message['role'] == 'assistant' and message['tool_calls']):
            raise ValueError('Native message lacks source content or assistant tool calls')
        if message['tool_calls']:
            value['tool_calls'] = [dict(id=v['id'], type=v['type'],
                function=dict(name=v['name'], arguments=v['arguments'])) for v in message['tool_calls']]
        for key in ('tool_call_id', 'name'):
            if message[key] is not None:
                value[key] = message[key]
        output.append(value)
    return output


def _task_payload(row):
    value = _read(row['router_input_json'])
    if not isinstance(value, dict) or not isinstance(value.get('state'), dict):
        raise ValueError('Safe router input requires a state object')
    question = value.get('question') or {}
    payload = {k: deepcopy(value[k]) for k in ('state', 'tool_registry', 'menu_status') if k in value}
    if isinstance(question, dict):
        for key in ('worker_request', 'worker_decision'):
            if key in question:
                payload[key] = deepcopy(question[key])
    return payload


def build_case_messages(row):
    """Project source inputs to one message column; preserve all evaluator fields outside it."""
    payload = _task_payload(row) if row.get('router_input_json') else {'state': {}}
    source = payload['state'].get('messages') if row.get('router_input_json') else row.get('messages', row.get('source_messages'))
    decision = any(k in payload for k in ('worker_request', 'worker_decision'))
    if isinstance(source, list) and source:
        messages = deepcopy(source) if set(source[0]) == _MESSAGE_KEYS else normalize_messages(source)
        mode = row.get('message_mode') or ('decision_on_trace' if decision else 'native_continuation' if len(source) > 1 else 'single_turn')
    elif not row.get('router_input_json'):
        prompt = row.get('prompt', row.get('prepared_worker_prompt'))
        if not isinstance(prompt, str):
            raise ValueError('Single-prompt fallback requires an explicit source prompt')
        messages = normalize_messages([dict(role='user', content=prompt)])
        mode = 'single_turn'
    else:
        prompt = row.get('prepared_worker_prompt')
        if not isinstance(prompt, str) or not prompt:
            prompt = _enc(payload)
        messages = normalize_messages([dict(role='user', content=prompt)])
        mode = 'structured_state'
    eligible, reason = True, 'native_message_structure_valid'
    try:
        native_messages(messages)
    except (TypeError, KeyError, ValueError) as error:
        eligible, reason = False, str(error)
    return dict(messages=messages, message_mode=mode, native_execution_eligible=eligible,
                native_execution_reason=reason, execution_qualification='requires_contract_review')


def _tool_registry(case, payload):
    registry = case.get('tool_registry')
    if registry is None:
        registry = payload.get('tool_registry')
    registry = _read(registry)
    if isinstance(registry, dict):
        registry = registry.get('tools')
    if registry is None:
        return []
    if not isinstance(registry, list):
        raise ValueError('Tool registry must be a source-explicit list')
    tools = []
    names = set()
    for tool in registry:
        if not isinstance(tool, dict):
            raise ValueError('Tool definitions must be objects')
        function = tool.get('function', tool)
        name = function.get('name') if isinstance(function, dict) else None
        if not isinstance(name, str) or not name or name in names:
            raise ValueError('Tool registry has missing or duplicate names')
        names.add(name)
        tools.append(dict(type='function', function=deepcopy(function)))
    return tools


def worker_request(case):
    """Return the qualified worker request for the current curated edition.

    Older editions retain their structural source-role projection. Stored source
    messages remain available through native_messages; the executed framing is
    determined by the qualified worker protocol, including legacy wrappers.
    """
    if case.get('dataset_version') in ('2026.12.06', '2026.12.06.1', '2026.12.07.1'):
        from .qualified_requests import worker_request as qualified_worker_request
        return qualified_worker_request(case)
    payload = _task_payload(case) if case.get('router_input_json') else {}
    mode = case.get('message_mode', 'native_continuation')
    if mode not in MODES:
        raise ValueError('Unknown message execution mode')
    try:
        messages = native_messages(case)
        tools = _tool_registry(case, payload)
        names = {t['function']['name'] for t in tools}
        called = {t['function']['name'] for m in messages for t in m.get('tool_calls', [])}
        if called and (not names or not called <= names):
            raise ValueError('Historical tool calls lack matching source tool definitions')
        current = None
        if mode == 'decision_on_trace':
            current = {k: payload[k] for k in ('worker_request', 'worker_decision') if k in payload}
            if not current:
                raise ValueError('Decision-on-trace input lacks a delegated current decision')
        extra_state = {k: v for k, v in payload.get('state', {}).items() if k != 'messages'}
        if extra_state and mode != 'structured_state':
            messages.append(dict(role='user', content='Supplied pre-call state and output contract:\n' + _enc(extra_state)))
        if current:
            messages.append(dict(role='user', content='Current delegated worker task:\n' + _enc(current)))
        result = dict(messages=messages, tools=tools, request_eligible=True,
                      native_execution_eligible=True, native_execution_reason='native_message_structure_valid')
    except (TypeError, KeyError, ValueError) as error:
        result = dict(messages=None, tools=None, request_eligible=False,
                      native_execution_eligible=False, native_execution_reason=str(error))
    qualification = case.get('execution_qualification', 'requires_contract_review')
    raw_registry = case.get('tool_registry', payload.get('tool_registry'))
    raw_registry = _read(raw_registry)
    registry_status = case.get('tool_registry_status')
    if registry_status is None:
        registry_status = raw_registry.get('scope', 'source_supplied_unverified') if isinstance(raw_registry, dict) else 'source_supplied_unverified'
    result.update(execution_mode=mode, execution_qualification=qualification,
                  eligible_for_scored_evaluation=bool(result['request_eligible']
                    and qualification == 'qualified_native_messages' and case.get('grader_ready') is True
                    and (not result.get('tools') or case.get('tool_registry_verified') is True)),
                  tool_registry_status=registry_status,
                  message_projection_version=MESSAGE_PROJECTION_VERSION,
                  tools_execution_allowed=False,
                  active_benchmark_instructions=(
                      'Complete the current delegated worker task using the supplied pre-call state and output contract. '
                      'Do not claim historical assistant statements or tool results prove current task completion. '
                      'No tools may be executed by this offline request builder.'),
                  response_generation_performed=False)
    return result
