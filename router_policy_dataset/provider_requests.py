"""Offline native API body builders; no SDK imports, requests, or generation.

Provider-shape conversion is not semantic grader qualification. Read
``worker_request(case)['eligible_for_scored_evaluation']`` separately.

Checked primary references on 2026-12-01:
https://developers.openai.com/api/reference/resources/responses/methods/create
https://platform.claude.com/docs/en/api/messages/create
https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls
https://platform.claude.com/docs/en/build-with-claude/vision
"""
from copy import deepcopy
import base64
import json
import re
from urllib.parse import urlparse

from .messages import worker_request

PROVIDER_PROJECTION_VERSION = 'native-provider-requests-v1'
ANTHROPIC_SYSTEM_FOLDING = 'initial_system_developer_source_order_then_active_benchmark'
_IMAGE_DATA = re.compile(r'^data:(image/(?:jpeg|png|gif|webp));base64,([A-Za-z0-9+/=]+)$')


def _model(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('An explicit nonempty model identifier is required')
    return value


def _tokens(value, *, allow_zero):
    if type(value) is not int or value < (0 if allow_zero else 1):
        raise ValueError('Token limit must be an explicit nonnegative integer' if allow_zero
                         else 'Token limit must be a positive integer')
    return value


def _source(case):
    result = worker_request(case)
    if not result['request_eligible']:
        raise ValueError('Case has no eligible native request: ' + result['native_execution_reason'])
    for message in result['messages']:
        if message.get('name') is not None and message['role'] != 'tool':
            raise ValueError('Named non-tool messages have no supported provider mapping')
    return result


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate tool-argument key')
        result[key] = value
    return result


def _nonfinite(_):
    raise ValueError('Nonfinite tool argument')


def _arguments(value):
    try:
        parsed = json.loads(value, object_pairs_hook=_unique,
                            parse_constant=_nonfinite)
    except (TypeError, ValueError) as error:
        raise ValueError('Tool arguments must be a strict JSON object') from error
    if not isinstance(parsed, dict):
        raise ValueError('Tool arguments must be a strict JSON object')
    return parsed


def _function(tool):
    function = tool['function']
    unknown = {k for k, v in function.items() if v is not None and
               k not in {'name', 'description', 'parameters', 'strict'}}
    if unknown:
        raise ValueError('Unsupported source tool options: ' + ', '.join(sorted(unknown)))
    if not isinstance(function.get('parameters'), dict):
        raise ValueError('Tool definition requires its source JSON parameter schema')
    if function.get('description') is not None and not isinstance(function['description'], str):
        raise ValueError('Tool description must be text')
    if function.get('strict') is not None and type(function['strict']) is not bool:
        raise ValueError('Tool strictness must be Boolean')
    return function


def _image(uri):
    if not isinstance(uri, str) or not uri:
        raise ValueError('Image must have an explicit source URL or data URI')
    match = _IMAGE_DATA.fullmatch(uri)
    if match:
        try:
            base64.b64decode(match[2], validate=True)
        except ValueError as error:
            raise ValueError('Invalid base64 image data') from error
        return dict(type='base64', media_type=match[1], data=match[2])
    parsed = urlparse(uri)
    if parsed.scheme not in ('http', 'https') or not parsed.netloc:
        raise ValueError('Local image paths or unsupported URLs are not native image inputs')
    return dict(type='url', url=uri)


def _openai_content(content, *, images_allowed):
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        raise ValueError('Unsupported native OpenAI content')
    result = []
    for block in content:
        if block.get('type') == 'text':
            result.append(dict(type='input_text', text=block['text']))
        elif block.get('type') == 'image_url' and images_allowed:
            image = block['image_url']
            _image(image.get('url'))
            detail = image.get('detail', 'auto')
            if detail not in ('low', 'high', 'auto', 'original'):
                raise ValueError('Unsupported OpenAI image detail')
            result.append(dict(type='input_image', image_url=image['url'], detail=detail))
        else:
            raise ValueError('Unsupported OpenAI content block or role: ' + str(block.get('type')))
    return result


def openai_responses_request(case, *, model, max_output_tokens=None):
    """Return a plain Responses API body without sending or scoring it.

    The curated edition uses its exact qualified template. For older editions,
    source system/developer roles remain explicit input items. The separate
    active benchmark instruction is bound to the API's ``instructions`` field;
    this does not assert priority equivalence with any legacy flattened prompt.
    """
    if case.get('dataset_version') in ('2026.12.06', '2026.12.06.1', '2026.12.07.1'):
        from .qualified_requests import request_template
        body = request_template(case, 'openai')
        body['model'] = _model(model)
        if max_output_tokens is not None:
            body['max_output_tokens'] = _tokens(max_output_tokens, allow_zero=False)
        return body
    request = _source(case)
    items = []
    for message in request['messages']:
        role = message['role']
        if role == 'tool':
            items.append(dict(type='function_call_output', call_id=message['tool_call_id'],
                              output=_openai_content(message['content'], images_allowed=True)))
            continue
        content = message.get('content')
        if content is not None and content != '' and content != []:
            items.append(dict(role=role, content=_openai_content(content, images_allowed=role == 'user')))
        elif not message.get('tool_calls'):
            raise ValueError('Empty native message has no provider representation')
        for call in message.get('tool_calls', []):
            _arguments(call['function']['arguments'])
            items.append(dict(type='function_call', call_id=call['id'],
                              name=call['function']['name'], arguments=call['function']['arguments']))
    tools = []
    for original in request['tools']:
        function = _function(original)
        tool = dict(type='function', name=function['name'], parameters=deepcopy(function['parameters']))
        for key in ('description', 'strict'):
            if function.get(key) is not None:
                tool[key] = deepcopy(function[key])
        tools.append(tool)
    body = dict(model=_model(model), instructions=request['active_benchmark_instructions'],
                input=items, tools=tools, store=False)
    if max_output_tokens is not None:
        body['max_output_tokens'] = _tokens(max_output_tokens, allow_zero=False)
    return body


def _anthropic_content(content, *, images_allowed):
    if isinstance(content, str):
        return [dict(type='text', text=content)]
    if content is None:
        return []
    if not isinstance(content, list):
        raise ValueError('Unsupported native Anthropic content')
    result = []
    for block in content:
        if block.get('type') == 'text':
            result.append(dict(type='text', text=block['text']))
        elif block.get('type') == 'image_url' and images_allowed:
            image = block['image_url']
            if image.get('detail', 'auto') != 'auto':
                raise ValueError('Explicit image detail has no declared Anthropic mapping')
            result.append(dict(type='image', source=_image(image.get('url'))))
        else:
            raise ValueError('Unsupported Anthropic content block or role: ' + str(block.get('type')))
    return result


def _tool_errors(case):
    """Only an explicit source Boolean is an error flag; never infer one from output."""
    messages = case.get('messages') or []
    if isinstance(messages, str):
        messages = json.loads(messages)
    result = {}
    for message in messages:
        if message.get('role') != 'tool':
            continue
        metadata = message.get('source_metadata_json')
        metadata = json.loads(metadata) if metadata else {}
        value = metadata.get('source_fields', {}).get('is_error')
        if value is not None:
            if type(value) is not bool:
                raise ValueError('Source tool error flag must be an explicit Boolean')
            result[message['tool_call_id']] = value
    return result


def anthropic_messages_request(case, *, model, max_tokens):
    """Return a plain first-party Claude Messages API body, without sending it.

    The curated edition uses its exact qualified template. For older editions,
    only an initial system/developer prefix can be represented by the declared
    top-level system folding. Late/interleaved high-priority messages, assistant
    prefills, non-user-first histories and unsupported content fail closed.
    """
    if case.get('dataset_version') in ('2026.12.06', '2026.12.06.1', '2026.12.07.1'):
        from .qualified_requests import request_template
        body = request_template(case, 'anthropic')
        body['model'] = _model(model)
        body['max_tokens'] = _tokens(max_tokens, allow_zero=False)
        return body
    request = _source(case)
    tool_errors = _tool_errors(case)
    messages, system = [], []
    conversational = False
    index = 0
    source = request['messages']
    while index < len(source):
        message = source[index]
        role = message['role']
        if role in ('system', 'developer'):
            if conversational:
                raise ValueError('Late system/developer message cannot use initial-prefix system folding')
            blocks = _anthropic_content(message['content'], images_allowed=False)
            text = ''.join(block['text'] for block in blocks)
            system.append(dict(type='text', text='Source ' + role + ' message:\n' + text))
        elif role == 'tool':
            conversational = True
            results = []
            while index < len(source) and source[index]['role'] == 'tool':
                result = source[index]
                item = dict(type='tool_result', tool_use_id=result['tool_call_id'],
                            content=_anthropic_content(result['content'], images_allowed=True))
                if result['tool_call_id'] in tool_errors:
                    item['is_error'] = tool_errors[result['tool_call_id']]
                results.append(item)
                index += 1
            messages.append(dict(role='user', content=results))
            continue
        else:
            conversational = True
            if role not in ('user', 'assistant'):
                raise ValueError('Unsupported Anthropic conversational role')
            content = _anthropic_content(message.get('content'), images_allowed=role == 'user')
            for call in message.get('tool_calls', []):
                content.append(dict(type='tool_use', id=call['id'], name=call['function']['name'],
                                    input=_arguments(call['function']['arguments'])))
            if not content:
                raise ValueError('Empty native message has no Anthropic representation')
            messages.append(dict(role=role, content=content))
        index += 1
    if not messages or messages[0]['role'] != 'user':
        raise ValueError('This Anthropic adapter requires a user-first conversation')
    if messages[-1]['role'] != 'user':
        raise ValueError('Assistant prefill requires separate model-specific qualification')
    system.append(dict(type='text', text='Active benchmark instructions:\n' + request['active_benchmark_instructions']))
    tools = []
    for original in request['tools']:
        function = _function(original)
        tool = dict(name=function['name'], input_schema=deepcopy(function['parameters']))
        for key in ('description', 'strict'):
            if function.get(key) is not None:
                tool[key] = deepcopy(function[key])
        tools.append(tool)
    return dict(model=_model(model), max_tokens=_tokens(max_tokens, allow_zero=True),
                system=system, messages=messages, tools=tools)
