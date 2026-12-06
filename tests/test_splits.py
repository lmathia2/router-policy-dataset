import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from repartition_public import assign_splits, anchors
from router_policy_dataset import VERSION, load_cases
from collections import defaultdict


def row(eid, source, world, split='development', native=None, worker=None, state=None):
    return dict(example_id=eid, source=source, task_group_id=world, evaluation_split=split,
                native_task_identity=native or eid, worker_prompt_sha256=worker or eid,
                router_input_json=json.dumps({'state': state or {'request': eid}}))


class SplitTests(unittest.TestCase):
    def test_actual_release_has_source_coverage_and_no_known_input_overlap(self):
        columns = ['example_id', 'source', 'task_group_id', 'native_task_identity', 'source_split',
                   'source_task_id', 'worker_prompt_sha256', 'evaluation_split', 'router_input_json', 'split_component_id']
        rows = [r for t in ('main', 'auxiliary') for r in load_cases(ROOT, version='2026.12.03', track=t).select(columns).to_pylist()]
        seen = defaultdict(set)
        report_splits = defaultdict(set)
        for row in rows:
            for key in anchors(row):
                seen[key].add(row['evaluation_split'])
            seen[('component', row['split_component_id'])].add(row['evaluation_split'])
            if row['source'] == 'finqa_official':
                content = json.loads(row['router_input_json'])['state']['messages'][0]['content']
                self.assertTrue(content.startswith('Source financial report\n'))
                report, _ = json.JSONDecoder().raw_decode(content.split('\n', 1)[1])
                key = hashlib.sha256(json.dumps(report, sort_keys=True).encode()).hexdigest()
                report_splits[key].add(row['evaluation_split'])
        self.assertTrue(all(len(s) == 1 for s in seen.values()))
        self.assertTrue(report_splits)
        self.assertTrue(all(len(s) == 1 for s in report_splits.values()))
        self.assertEqual({r['source'] for r in rows}, {r['source'] for r in rows if r['evaluation_split'] == 'locked_test'})
        prior_test = set()
        for t in ('main', 'auxiliary'):
            prior_test.update(load_cases(ROOT, '2026.11.27.1', t, 'locked_test')['example_id'].to_pylist())
        self.assertLessEqual(prior_test, {r['example_id'] for r in rows if r['evaluation_split'] == 'locked_test'})

    def test_related_inputs_stay_together_and_test_never_moves_to_training(self):
        rows = [row('a', 'one', 'w1', 'locked_test', worker='duplicate'),
                row('b', 'two', 'w2', worker='duplicate'),
                row('c', 'two', 'w2'), row('d', 'three', 'w3'),
                row('e', 'three', 'w3')]
        before = copy.deepcopy(rows)
        assigned, repairs = assign_splits(rows)
        self.assertEqual(rows, before)
        self.assertEqual({v['evaluation_split'] for v in assigned.values()}, {'locked_test'})
        self.assertEqual(assigned['a']['split_component_id'], assigned['c']['split_component_id'])
        self.assertTrue(any(r['whole_source_held_out'] for r in repairs))

    def test_selection_is_deterministic_and_every_variant_gets_test(self):
        rows = [row(str(i), 'source-' + str(i % 3), 'world-' + str(i // 2)) for i in range(30)]
        a, _ = assign_splits(rows)
        b, _ = assign_splits(list(reversed(rows)))
        self.assertEqual(a, b)
        for source in {r['source'] for r in rows}:
            self.assertTrue(any(a[r['example_id']]['evaluation_split'] == 'locked_test' for r in rows if r['source'] == source))
        self.assertTrue(any(v['evaluation_split'] == 'development' for v in a.values()))

    def test_spider_row_indices_are_not_shared_tasks_across_original_splits(self):
        rows = [dict(row('train0', 'spider', 'db1', 'locked_test', native='old0'), source_split='train', source_task_id='0'),
                dict(row('test0', 'spider', 'db2', native='old0'), source_split='test', source_task_id='0')]
        assigned, _ = assign_splits(rows)
        self.assertNotEqual(assigned['train0']['split_component_id'], assigned['test0']['split_component_id'])

    def test_exact_nontrivial_state_unions_worlds(self):
        state = {'document': 'shared source text ' * 30}
        rows = [row('a', 's', 'w1', 'locked_test', state=state), row('b', 's', 'w2', state=state)]
        assigned, _ = assign_splits(rows)
        self.assertEqual(assigned['a']['split_component_id'], assigned['b']['split_component_id'])
        self.assertEqual(assigned['b']['evaluation_split'], 'locked_test')
