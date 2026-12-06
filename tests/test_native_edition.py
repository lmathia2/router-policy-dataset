from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
from router_policy_dataset import load_cases, native_messages, worker_request, native_router_request, verify
from build_native_conversations import assign_groups, native_aliases, cap_duplicate_swe_questions


def fixture(eid,split,task,component=None,aliases=()):
    return dict(example_id=eid,source='fixture',source_task_id=task,
        task_group_id='world/'+eid,native_task_identity='task/'+eid,
        worker_prompt_sha256=eid,router_input_json=json.dumps({'state':{'request':eid}}),
        evaluation_split=split,case_track='main' if split else 'raw_trace',
        lineage_anchors=list(aliases),split_component_id=component)


class NativeEditionTests(unittest.TestCase):
    def test_inherited_components_and_cross_source_issues_join(self):
        rows=[fixture('old-test','locked_test','org__repo-17','inherited-A'),
              fixture('old-companion','locked_test','another','inherited-A'),
              fixture('new',None,'17',aliases=['swe-issue/org__repo-17'])]
        assignments,_,_=assign_groups(rows)
        self.assertEqual({v['evaluation_split'] for v in assignments.values()},{'locked_test'})
        self.assertEqual(len({v['split_component_id'] for v in assignments.values()}),1)
        reverse,_,_=assign_groups(list(reversed(rows)))
        self.assertEqual(assignments,reverse)

    def test_tau_domain_and_arbitrary_integer_ids_do_not_collide(self):
        rows=[fixture('a',None,'17',aliases=['tau2-task/retail/17']),
              fixture('b',None,'17',aliases=['tau2-task/airline/17'])]
        assignments,_,_=assign_groups(rows)
        self.assertNotEqual(assignments['a']['split_component_id'],assignments['b']['split_component_id'])

    def test_unselected_run_can_bridge_active_splits(self):
        rows=[fixture('dev','development','one',aliases=['task-one']),
              fixture('test','locked_test','two',aliases=['task-two'])]
        edges=[dict(native_task_identity='unselected-a',lineage_anchors=['task-one','bridge']),
               dict(native_task_identity='unselected-b',lineage_anchors=['bridge','task-two'])]
        assignments,_,_=assign_groups(rows,edges)
        self.assertEqual(assignments['dev']['evaluation_split'],'locked_test')
        self.assertEqual(assignments['dev']['split_component_id'],assignments['test']['split_component_id'])

    def test_exact_swe_question_cap_does_not_collapse_distinct_mtrag_queries(self):
        rows=[dict(example_id=str(i),source='swegym_openhands',native_task_identity='issue-'+str(i//3),
                   lineage_anchors=['initial-user-sha256/same-goal']) for i in range(6)]
        rows += [dict(example_id='m'+str(i),source='twinrouterbench',native_task_identity='mtrag-'+str(i),
                      lineage_anchors=['initial-user-sha256/shared-history']) for i in range(6)]
        kept,held=cap_duplicate_swe_questions(rows)
        self.assertEqual(len(kept),9)
        self.assertEqual(len(held),3)

    def test_real_edition_is_uniform_and_legacy_payloads_stay_exact(self):
        verify(ROOT)
        original={r['example_id']:r for r in load_cases(ROOT,'2026.11.28.1','all').to_pylist()}
        current=load_cases(ROOT,'2026.12.01',track='all').to_pylist()
        self.assertEqual(len(current),53469)
        self.assertEqual(len(original),len(current))
        seen=defaultdict(set)
        for row in current:
            self.assertTrue(row['messages'])
            self.assertEqual(row['message_count'],len(row['messages']))
            self.assertEqual(row['tool_result_count'],sum(m['role']=='tool' for m in row['messages']))
            prior=original[row['example_id']]
            for field in prior:
                if field not in ('dataset_version','split_component_id','evaluation_split'):
                    self.assertEqual(row[field],prior[field],(row['example_id'],field))
            if prior['evaluation_split']=='locked_test':
                self.assertEqual(row['evaluation_split'],'locked_test')
            for alias in native_aliases(row):seen[alias].add(row['evaluation_split'])
            self.assertEqual(row['execution_qualification'],'requires_contract_review')
        self.assertTrue(all(len(s)==1 for s in seen.values()))

    def test_native_router_projection_excludes_evaluator_and_split(self):
        row=load_cases(ROOT,version='2026.12.01',track='all').slice(0,1).to_pylist()[0]
        row['grader_spec_json']='EVALUATOR_SENTINEL'
        row['annotations_json']='EVALUATOR_SENTINEL'
        row['evaluation_split']='EVALUATOR_SENTINEL'
        row['source_provenance_json']='EVALUATOR_SENTINEL'
        request=native_router_request(row,[dict(id='m-low',model='example',effort='low')],{})
        self.assertNotIn('EVALUATOR_SENTINEL',json.dumps(request))
        self.assertIsInstance(request['task']['messages'],list)
        self.assertFalse(worker_request(row)['eligible_for_scored_evaluation'])


if __name__=='__main__':unittest.main()
