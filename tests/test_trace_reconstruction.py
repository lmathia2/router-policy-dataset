"""Raw trace conversion checks; fixtures contain no generated model responses."""
from contextlib import redirect_stdout
from copy import deepcopy
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest

import pyarrow as pa
import pyarrow.parquet as pq


ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location('public_raw_trace_reconstruction',
                                         ROOT/'scripts/reconstruct_raw_traces.py')
trace=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(trace)


def messages():
    return [dict(role='system',content='Source policy'),dict(role='user',content='Task source '+('x'*170)),
            dict(role='assistant',tool_calls=[dict(id='a',function=dict(name='shell',arguments='{"x":1}')),
                                             dict(id='b',name='read',arguments='{}')]),
            dict(role='tool',tool_call_id='a',name='shell',content='A'),
            dict(role='tool',tool_call_id='b',name='read',content='B'),
            dict(role='assistant',content='FUTURE_ANSWER_SENTINEL')]


class TraceReconstructionTests(unittest.TestCase):
    def test_parallel_results_close_before_assistant_and_exclude_future(self):
        original=messages()
        positions,error,stats=trace.scan_prefixes(original)
        self.assertEqual(positions,[2,5])
        self.assertIsNone(error)
        self.assertEqual(stats['tool_results'],2)
        self.assertNotIn('FUTURE_ANSWER_SENTINEL',trace.enc(original[:positions[-1]]))
        bad=deepcopy(original);bad[4]['tool_call_id']='a'
        self.assertEqual(trace.scan_prefixes(bad)[1],'unpaired_or_duplicate_tool_result')
        bad=deepcopy(original);bad.insert(4,dict(role='assistant',content='premature'))
        self.assertEqual(trace.scan_prefixes(bad)[1],'turn_before_all_tool_results')
        self.assertEqual(trace.scan_prefixes(original[:4])[1],'dangling_tool_calls_at_trace_end')

    def test_native_issue_aliases_and_domain_namespaces(self):
        a=trace.task_identity('cmu_swebench',dict(task_id='django__django-11163'),Path('a'))
        b=trace.task_identity('swegym_openhands',dict(instance_id='django__django-11163'),Path('b'))
        self.assertEqual(a[1],b[1])
        a=trace.task_identity('cmu_tau2bench',dict(task_id='0',domain='airline'),Path('a'))
        b=trace.task_identity('cmu_tau2bench',dict(task_id='0',domain='retail'),Path('b'))
        self.assertNotEqual(a[1],b[1])
        self.assertEqual(trace.selected_positions(list(range(30))),[0,15,29])

    def test_explicit_source_roots_produce_portable_relative_ids(self):
        with tempfile.TemporaryDirectory() as temp:
            relative=[]
            for directory in ('machine_a','machine_b'):
                project=Path(temp)/directory
                external=project/'external'
                raw=project/'work/benchmark_v6/raw'
                external.mkdir(parents=True);raw.mkdir(parents=True)
                trace.configure_sources(external_root=external,raw_root=raw,project_root=project)
                relative.append((trace.source_relative_path(raw/'SWE-Gym__OpenHands-Sampled-Trajectories/data/part.parquet'),
                                 trace.source_relative_path(external/'agent_trajectories/search.jsonl')))
            self.assertEqual(relative[0],relative[1])
            with self.assertRaises(ValueError):
                trace.configure_sources(external_root=external,raw_root=external,project_root=raw)

    def test_parquet_projection_never_reads_evaluator_fields(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'trace.parquet'
            pq.write_table(pa.Table.from_pylist([dict(instance_id='issue',run_id='run',messages=messages(),
                reward=1,patch='SECRET_PATCH',resolved=True,target_tier='SECRET_TIER')]),path)
            row=next(trace.rows('swegym_openhands',path,'parquet'))[1]
            self.assertEqual(set(row),{'instance_id','run_id','messages'})
            self.assertNotIn('SECRET_',json.dumps(row))

    def test_small_end_to_end_outcomes_do_not_select_runs(self):
        with tempfile.TemporaryDirectory() as temp:
            project=Path(temp);external=project/'external';raw=project/'work/benchmark_v6/raw'
            source=external/'agent_trajectories';source.mkdir(parents=True);raw.mkdir(parents=True)
            trace.configure_sources(external_root=external,raw_root=raw,project_root=project)
            path=source/'search.jsonl'
            records=[dict(id='run-'+str(i),task_id='q',domain='fixture',messages=messages(),
                          reward=i,eval_details={'ground_truth':'EVALUATOR_ONLY'}) for i in range(2)]
            path.write_text(''.join(json.dumps(row)+'\n' for row in records))
            with redirect_stdout(io.StringIO()):first=trace.build(project/'first')
            for row in records:
                row['reward']=100-row['reward'];row['eval_details']['ground_truth']='CHANGED_GOLD'
            path.write_text(''.join(json.dumps(row)+'\n' for row in records))
            with redirect_stdout(io.StringIO()):second=trace.build(project/'second')
            fields=('example_id','native_task_identity','source_messages','source_prefix_sha256')
            projections=[]
            for name in ('first','second'):
                projections.append([{k:row[k] for k in fields} for row in
                    map(json.loads,(project/name/'checkpoints.jsonl').read_text().splitlines())])
            self.assertEqual(projections[0],projections[1])
            self.assertLessEqual(first['maximum_cases_per_native_task'],3)
            self.assertEqual(first['provider_calls'],0)
            self.assertEqual(second['raw_records'],2)
            self.assertNotIn('EVALUATOR_ONLY',trace.enc(projections))
            self.assertNotIn('CHANGED_GOLD',trace.enc(projections))


if __name__=='__main__':
    unittest.main()
