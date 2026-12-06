from collections import defaultdict
import json
from pathlib import Path
import unittest

from router_policy_dataset import load_cases, release_path, routing_view, verify, worker_request
from router_policy_dataset.provider_requests import openai_responses_request, anthropic_messages_request
from router_policy_dataset.qualified_requests import input_signature

ROOT = Path(__file__).resolve().parents[1]
VERSION = '2026.12.06'


class CuratedRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load_cases(ROOT, version=VERSION, track='all').to_pylist()

    def test_exact_coverage_and_group_splits(self):
        manifest = verify(ROOT, VERSION)
        self.assertEqual(manifest['dataset_version'], VERSION)
        self.assertEqual(len(self.rows), 8794)
        self.assertEqual(len({r['example_id'] for r in self.rows}), 8794)
        self.assertEqual(sum(r['case_track'] == 'main' for r in self.rows), 7905)
        self.assertEqual(len({r['task_family'] for r in self.rows}), 17)
        self.assertEqual(len({r['phase'] for r in self.rows}), 6)
        self.assertEqual(len({r['source'] for r in self.rows}), 54)
        self.assertEqual({r['source'] for r in self.rows},
                         {r['source'] for r in self.rows if r['evaluation_split'] == 'locked_test'})
        groups = defaultdict(set)
        for r in self.rows:
            groups[r['split_component_id']].add(r['evaluation_split'])
            self.assertTrue(r['release_generation_ready'])
            self.assertFalse(r['release_unknown_request_hold'])
            if r['case_track'] == 'main':
                self.assertTrue(r['release_primary_scoring_eligible'])
        self.assertTrue(all(len(v) == 1 for v in groups.values()))
        summary = json.loads((release_path(ROOT, VERSION) / 'summary.json').read_text())
        self.assertEqual(summary['excluded_metadata_counts'],
                         dict(annotation_review_negative=24, intrinsic_source=11,
                              financial=31, redundant_legacy_sampling=8))

    def test_every_real_request_uses_the_qualified_input(self):
        for row in self.rows:
            self.assertTrue(worker_request(row)['eligible_for_scored_evaluation'])
            for provider, fn, options in (
                    ('openai', openai_responses_request, {'max_output_tokens': 2048}),
                    ('anthropic', anthropic_messages_request, {'max_tokens': 2048})):
                body = fn(row, model='offline-candidate-control', **options)
                self.assertEqual(input_signature(body), row['effective_native_request_' + provider + '_sha256'])
            raw = row['routing_views_json']
            for mode in ('prompt_only', 'raw_history', 'typed_state', 'typed_state_judgments'):
                on, off = routing_view(row, mode, True), routing_view(row, mode, False)
                self.assertEqual(on['state'].pop('caller_phase'), row['phase'])
                self.assertEqual(on, off)
                if mode.startswith('typed_state'):
                    self.assertNotIn('coverage', off['state']['semantic_summary'])
                if mode == 'typed_state_judgments':
                    self.assertNotIn('act', off['state']['query_judgments']['operations'])
                    self.assertEqual(len(off['state']['query_judgments']['demands']), 15)
            self.assertEqual(row['routing_views_json'], raw)


if __name__ == '__main__':
    unittest.main()
