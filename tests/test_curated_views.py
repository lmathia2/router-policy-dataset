import copy
import json
import unittest

from router_policy_dataset import DEMAND_AXES, routing_view, router_request


class CuratedViews(unittest.TestCase):
    def case(self, version='2026.12.06', act=False):
        state = {'semantic_summary': {'coverage': {'blockers': 'insufficient_context'},
                                     'blockers': ['The requested file is missing.']},
                 'query_judgments': {'operations': {'act': act, 'answer': True},
                                     'demands': {k: 'routine' for k in DEMAND_AXES}}}
        return {'dataset_version': version, 'annotation_disposition': 'qualified_for_strict_comparison',
                'routing_views_json': json.dumps({'typed_state_judgments_phase_off':
                                                  {'state': state, 'question': {'request': 'Classify'}}})}

    def test_projection_preserves_real_blocker_and_canonical_row(self):
        row = self.case()
        original = copy.deepcopy(row)
        view = routing_view(row)
        self.assertNotIn('coverage', view['state']['semantic_summary'])
        self.assertEqual(view['state']['semantic_summary']['blockers'], ['The requested file is missing.'])
        self.assertNotIn('act', view['state']['query_judgments']['operations'])
        self.assertEqual(len(view['state']['query_judgments']['demands']), 15)
        self.assertEqual(row, original)

    def test_older_releases_unchanged_and_execution_contradiction_rejected(self):
        view = routing_view(self.case('2026.12.03'))
        self.assertIn('coverage', view['state']['semantic_summary'])
        self.assertIn('act', view['state']['query_judgments']['operations'])
        with self.assertRaises(ValueError):
            routing_view(self.case(act=True))

    def test_one_fixed_eight_axis_projection(self):
        axes = tuple(DEMAND_AXES[i] for i in (0, 1, 2, 4, 8, 9, 11, 13))
        request = router_request(self.case(), [{'id': 'm-low', 'model': 'm', 'effort': 'low'}],
                                 {'rates': {}}, demand_axes=axes)
        self.assertEqual(tuple(request['task']['state']['query_judgments']['demands']), axes)
        for bad in (axes[::-1], axes[:-1], axes[:-1] + (axes[0],), list(axes)):
            with self.assertRaises(ValueError):
                routing_view(self.case(), demand_axes=bad)


if __name__ == '__main__':
    unittest.main()
