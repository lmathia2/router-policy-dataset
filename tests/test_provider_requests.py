from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router_policy_dataset.messages import normalize_messages, worker_request
from router_policy_dataset.provider_requests import (
    ANTHROPIC_SYSTEM_FOLDING, anthropic_messages_request, openai_responses_request)


def source():
    return [dict(role='system', content='Original system policy.'),
            dict(role='developer', content='Original developer policy.'),
            dict(role='user', content='Inspect files.'),
            dict(role='assistant', content='Inspecting the files.', tool_calls=[
                dict(id='call-a', type='function', function=dict(name='read', arguments='{"path": "a"}')),
                dict(id='call-b', type='function', function=dict(name='read', arguments='{"path":"b"}'))]),
            dict(role='tool', tool_call_id='call-b', name='read', content='B contents'),
            dict(role='tool', tool_call_id='call-a', name='read', content='A contents')]


def case(messages=None):
    return dict(messages=normalize_messages(source() if messages is None else messages),
                message_mode='observed_trace_only', execution_qualification='ungraded_observed_trace',
                tool_registry=[dict(type='function', function=dict(name='read', description='Read a file.',
                    parameters=dict(type='object', properties=dict(path=dict(type='string')), required=['path'])))],
                grader_ready=False, grader_spec_json='DO_NOT_READ_GRADER',
                candidate_history_json='DO_NOT_READ_CANDIDATE_RESULTS')


class ProviderRequestTests(unittest.TestCase):
    def test_openai_preserves_roles_parallel_ids_arguments_and_results(self):
        row = case()
        original = deepcopy(row)
        body = openai_responses_request(row, model='example-model', max_output_tokens=1024)
        self.assertEqual(body['model'], 'example-model')
        self.assertEqual(body['input'][:3], source()[:3])
        self.assertEqual(body['input'][3], dict(role='assistant',content='Inspecting the files.'))
        calls = [v for v in body['input'] if v.get('type') == 'function_call']
        self.assertEqual([v['call_id'] for v in calls], ['call-a','call-b'])
        self.assertEqual(calls[0]['arguments'], '{"path": "a"}')
        results = [v for v in body['input'] if v.get('type') == 'function_call_output']
        self.assertEqual(results, [dict(type='function_call_output',call_id='call-b',output='B contents'),
                                  dict(type='function_call_output',call_id='call-a',output='A contents')])
        self.assertEqual(body['tools'][0]['name'],'read')
        self.assertNotIn('function',body['tools'][0])
        self.assertEqual(body['instructions'],worker_request(row)['active_benchmark_instructions'])
        self.assertFalse(body['store'])
        self.assertEqual(row,original)
        self.assertNotIn('DO_NOT_READ',json.dumps(body))
        self.assertFalse(worker_request(row)['eligible_for_scored_evaluation'])

    def test_anthropic_binds_system_and_groups_parallel_tool_results(self):
        row=case()
        body=anthropic_messages_request(row,model='example-model',max_tokens=1024)
        self.assertEqual(ANTHROPIC_SYSTEM_FOLDING,'initial_system_developer_source_order_then_active_benchmark')
        self.assertEqual([v['text'] for v in body['system'][:2]],
                         ['Source system message:\nOriginal system policy.',
                          'Source developer message:\nOriginal developer policy.'])
        self.assertTrue(body['system'][-1]['text'].startswith('Active benchmark instructions:\n'))
        self.assertEqual([m['role'] for m in body['messages']],['user','assistant','user'])
        assistant=body['messages'][1]['content']
        self.assertEqual(assistant[0],dict(type='text',text='Inspecting the files.'))
        self.assertEqual([v['id'] for v in assistant[1:]],['call-a','call-b'])
        self.assertEqual(assistant[1]['input'],{'path':'a'})
        results=body['messages'][2]['content']
        self.assertEqual([v['tool_use_id'] for v in results],['call-b','call-a'])
        self.assertTrue(all(v['type']=='tool_result' for v in results))
        self.assertEqual(results[0]['content'],[dict(type='text',text='B contents')])
        self.assertEqual(body['tools'][0]['input_schema'],row['tool_registry'][0]['function']['parameters'])
        self.assertNotIn('DO_NOT_READ',json.dumps(body))

    def test_late_system_and_developer_fail_for_anthropic_not_flattened(self):
        for role in ('system','developer'):
            row=case([dict(role='user',content='First'),dict(role=role,content='Late policy'),
                      dict(role='user',content='Current request')])
            with self.subTest(role=role), self.assertRaises(ValueError):
                anthropic_messages_request(row,model='example-model',max_tokens=32)
            self.assertEqual(openai_responses_request(row,model='example-model')['input'][1]['role'],role)

    def test_anthropic_conservative_user_first_and_no_prefill(self):
        for messages in ([dict(role='assistant',content='Welcome'),dict(role='user',content='Question')],
                         [dict(role='user',content='Question'),dict(role='assistant',content='Answer prefix')]):
            with self.assertRaises(ValueError):
                anthropic_messages_request(case(messages),model='example-model',max_tokens=32)

    def test_url_images_stay_native_image_blocks(self):
        row=case([dict(role='user',content=[dict(type='text',text='Describe.'),
            dict(type='image_url',image_url=dict(url='https://example.test/image.png'))])])
        openai=openai_responses_request(row,model='example-model')
        self.assertEqual(openai['input'][0]['content'],[
            dict(type='input_text',text='Describe.'),
            dict(type='input_image',image_url='https://example.test/image.png',detail='auto')])
        anthropic=anthropic_messages_request(row,model='example-model',max_tokens=32)
        self.assertEqual(anthropic['messages'][0]['content'][1],
            dict(type='image',source=dict(type='url',url='https://example.test/image.png')))

    def test_data_uri_images_and_nonrepresentable_detail(self):
        uri='data:image/png;base64,aGVsbG8='
        row=case([dict(role='user',content=[dict(type='image_url',image_url=dict(url=uri))])])
        body=anthropic_messages_request(row,model='example-model',max_tokens=32)
        self.assertEqual(body['messages'][0]['content'][0]['source'],
                         dict(type='base64',media_type='image/png',data='aGVsbG8='))
        row=case([dict(role='user',content=[dict(type='image_url',image_url=dict(url=uri,detail='high'))])])
        self.assertEqual(openai_responses_request(row,model='example-model')['input'][0]['content'][0]['detail'],'high')
        with self.assertRaises(ValueError):
            anthropic_messages_request(row,model='example-model',max_tokens=32)

    def test_tool_result_images_retain_result_link(self):
        messages=source()
        messages[-1]['content']=[dict(type='image_url',image_url=dict(url='https://example.test/result.png'))]
        row=case(messages)
        result=openai_responses_request(row,model='example-model')['input'][-1]
        self.assertEqual(result['call_id'],'call-a')
        self.assertEqual(result['output'][0]['type'],'input_image')
        result=anthropic_messages_request(row,model='example-model',max_tokens=32)['messages'][-1]['content'][-1]
        self.assertEqual(result['tool_use_id'],'call-a')
        self.assertEqual(result['content'][0]['type'],'image')

    def test_anthropic_uses_only_explicit_source_error_flags(self):
        messages=source();messages[-1]['is_error']=True
        result=anthropic_messages_request(case(messages),model='example-model',max_tokens=32)
        self.assertTrue(result['messages'][-1]['content'][-1]['is_error'])
        messages=source();messages[-1]['content']='error-like text is not a typed source flag'
        result=anthropic_messages_request(case(messages),model='example-model',max_tokens=32)
        self.assertNotIn('is_error',result['messages'][-1]['content'][-1])

    def test_invalid_tool_arguments_fail_without_repair(self):
        for arguments in ('not-json','[]','null','{"x":1,"x":2}','{"x":NaN}'):
            messages=source();messages[3]['tool_calls'][0]['function']['arguments']=arguments
            row=case(messages)
            for provider in ('openai','anthropic'):
                with self.subTest(arguments=arguments,provider=provider),self.assertRaises(ValueError):
                    if provider=='openai':
                        openai_responses_request(row,model='example-model')
                    else:
                        anthropic_messages_request(row,model='example-model',max_tokens=32)

    def test_missing_schema_unknown_options_and_local_images_fail_closed(self):
        for mutation in ('missing_schema','unknown_option','local_image','unknown_content'):
            row=case()
            if mutation=='missing_schema':
                row['tool_registry'][0]['function'].pop('parameters')
            elif mutation=='unknown_option':
                row['tool_registry'][0]['function']['unknown_behavior']='must-preserve'
            elif mutation=='local_image':
                row=case([dict(role='user',content=[dict(type='image_url',image_url=dict(url='/tmp/image.png'))])])
            else:
                row=case([dict(role='user',content=[dict(type='unsupported_custom_block',payload='do not flatten')])])
            for provider in ('openai','anthropic'):
                with self.subTest(mutation=mutation,provider=provider),self.assertRaises(ValueError):
                    if provider=='openai':
                        openai_responses_request(row,model='example-model')
                    else:
                        anthropic_messages_request(row,model='example-model',max_tokens=32)

    def test_explicit_model_limits_and_no_hidden_generation(self):
        row=case([dict(role='user',content='Hello')])
        for model in ('',None,7):
            with self.subTest(model=model),self.assertRaises(ValueError):
                openai_responses_request(row,model=model)
        for limit in (True,-1,'32'):
            with self.subTest(limit=limit),self.assertRaises(ValueError):
                anthropic_messages_request(row,model='example-model',max_tokens=limit)
        body=anthropic_messages_request(row,model='example-model',max_tokens=0)
        self.assertEqual(body['max_tokens'],0)
        self.assertNotIn('grader_spec_json',body)
        self.assertNotIn('candidate_history_json',body)


if __name__=='__main__':
    unittest.main()
