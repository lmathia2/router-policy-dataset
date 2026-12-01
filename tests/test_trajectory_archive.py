from copy import deepcopy
from pathlib import Path
import json
import tempfile
import unittest
import pyarrow as pa
import pyarrow.parquet as pq
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
import convert_trajectory_archive as c
import verify_trajectory_archive as verify_archive


def row(identity='upstream/task-1',unknown=False):
    messages=[dict(role='system',content='System.'),dict(role='user',content='Inspect a file.'),
        dict(role='assistant',content=None,tool_calls=[dict(id='call-1',type='function',function=dict(name='read',arguments='{"path": "a"}'))]),
        dict(role='tool',tool_call_id='call-1',name='read',content='Observed result.')]
    if unknown:
        messages[1]['content']=[dict(type='vendor_binary',payload='preserve-me')]
    source={name:None for name in c.ARCHIVE_SCHEMA.names}
    source.update(trajectory_id='trajectory/'+identity,source='test_source',source_task_id='task-1',
        native_task_identity=identity,task_group_id='world-1',lineage_anchors_json='[]',
        source_messages_json=c.enc(messages),source_tools_json=c.enc([dict(type='function',function=dict(name='read',parameters=dict(type='object')))]),
        menu_status='publisher_record_tools',source_prefix_sha256=c.sha(c.enc(messages)),
        source_provenance_json='{}',source_prefix_end_exclusive=4)
    return source


class ArchiveTests(unittest.TestCase):
    def test_typed_tool_history_and_exact_mapping(self):
        original=row()
        mapping={original['native_task_identity']:dict(evaluation_split='locked_test',split_component_id='component/parent')}
        actual=c.convert_row(original,mapping)
        self.assertEqual(actual['source_messages_json'],original['source_messages_json'])
        self.assertEqual(actual['messages'][2]['tool_calls'][0]['arguments'],'{"path": "a"}')
        self.assertEqual(actual['messages'][3]['tool_call_id'],'call-1')
        self.assertEqual(actual['evaluation_split'],'locked_test')
        self.assertEqual(actual['split_component_id'],'component/parent')
        self.assertTrue(actual['request_eligible'])
        self.assertFalse(actual['grader_ready'])
        self.assertFalse(actual['evaluation_eligible'])
        self.assertFalse(actual['eligible_for_scored_evaluation'])

    def test_unsupported_parts_are_stored_but_not_executable(self):
        actual=c.convert_row(row(unknown=True))
        self.assertTrue(actual['messages_available'])
        self.assertFalse(actual['request_eligible'])
        self.assertIn('preserve-me',actual['messages'][1]['content'][0]['source_json'])

    def test_fallback_is_per_native_task_and_tampering_fails(self):
        a=row();b=dict(a,trajectory_id='other-model-pass')
        self.assertEqual(c.assignment(a),c.assignment(b))
        changed=dict(a,source_prefix_sha256='0'*64)
        with self.assertRaises(ValueError):
            c.convert_row(changed)
        with self.assertRaises(ValueError):
            c.assignment(a,{a['native_task_identity']:dict(evaluation_split='bad',split_component_id='x')})

    def test_lineage_alias_mapping_precedes_fallback_and_conflicts_fail(self):
        original=row();original['lineage_anchors_json']=json.dumps(['swe/issue-1','shared-initial-user/x'])
        mapped=dict(evaluation_split='locked_test',split_component_id='component/parent')
        self.assertEqual(c.assignment(original,{'swe/issue-1':mapped})['split_component_id'],'component/parent')
        with self.assertRaises(ValueError):
            c.assignment(original,{'swe/issue-1':mapped,
                'shared-initial-user/x':dict(evaluation_split='development',split_component_id='component/different')})

    def test_streaming_shards_are_readable_and_conserve_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory);source=path/'source.parquet';out=path/'out'
            values=[row('task-'+str(i)) for i in range(3)]
            pq.write_table(pa.Table.from_pylist(values,schema=c.ARCHIVE_SCHEMA),source)
            report=c.convert(source,out,max_rows=2,target_bytes=100000)
            self.assertEqual(report['rows'],3)
            self.assertEqual([v['rows'] for v in report['files']],[2,1])
            loaded=pq.read_table([out/v['file'] for v in report['files']])
            self.assertEqual(loaded.schema.field('messages').type,c.MESSAGE_TYPE)
            self.assertEqual(loaded.num_rows,3)
            self.assertEqual(sum(loaded.column('evaluation_eligible').to_pylist()),0)
            with self.assertRaises(ValueError):
                c.convert(source,out)

    def test_mapping_conflict_is_found_before_creating_output(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory);source=path/'source.parquet';out=path/'out'
            value=row();value['lineage_anchors_json']=json.dumps(['same-user'])
            pq.write_table(pa.Table.from_pylist([value],schema=c.ARCHIVE_SCHEMA),source)
            mapping={value['native_task_identity']:dict(evaluation_split='development',split_component_id='a'),
                     'same-user':dict(evaluation_split='locked_test',split_component_id='b')}
            with self.assertRaises(ValueError):
                c.convert(source,out,mapping)
            self.assertFalse(out.exists())

    def test_readback_verifier_checks_typed_hashes_and_mapped_roles(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory);source=path/'source.parquet';out=path/'out';mapfile=path/'map.json'
            values=[row('task-1'),row('task-2')]
            mapping={'task-1':dict(evaluation_split='locked_test',split_component_id='component/parent')}
            mapfile.write_text(json.dumps(mapping))
            pq.write_table(pa.Table.from_pylist(values,schema=c.ARCHIVE_SCHEMA),source)
            c.convert(source,out,mapping)
            report=verify_archive.verify(out,mapfile)
            self.assertEqual(report['rows'],2)
            self.assertEqual(report['typed_message_hash_mismatches'],0)
            self.assertEqual(report['active_archive_assignment_mismatches'],0)

    def test_unselected_archive_bridge_between_selected_tasks_fails_preflight(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory);source=path/'source.parquet';out=path/'out'
            first=row('task-A');first['lineage_anchors_json']=json.dumps(['unmapped-bridge-A'])
            second=row('task-B');second['lineage_anchors_json']=json.dumps(['unmapped-bridge-B'])
            hidden=row('task-A');hidden['trajectory_id']='unselected-pass'
            hidden['lineage_anchors_json']=json.dumps(['unmapped-bridge-A','unmapped-bridge-B'])
            mapping={'task-A':dict(evaluation_split='development',split_component_id='component/A'),
                     'task-B':dict(evaluation_split='locked_test',split_component_id='component/B')}
            pq.write_table(pa.Table.from_pylist([first,second,hidden],schema=c.ARCHIVE_SCHEMA),source)
            with self.assertRaisesRegex(ValueError,'lineage bridge'):
                c.convert(source,out,mapping)
            self.assertFalse(out.exists())


if __name__=='__main__':
    unittest.main()
