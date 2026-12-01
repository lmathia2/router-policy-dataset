from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
from router_policy_dataset import load_cases
from router_policy_dataset.grading import grade, normalize_answer
from expand_sources import (CRM_SOURCE, OFFICE_SOURCE, NATIVE_OFFICE, HOTPOT_SOURCE,
                            office_payload, load_crm, native_verdict, world_roles)
from prepare_expansion_sources import article_key


class ExpansionTests(unittest.TestCase):
    def test_office_arithmetic_has_hand_computed_controls(self):
        class MinimumFixture:
            def randint(self, a, b):
                return 45 if (a, b) == (10, 65) else a
            def choice(self, values):
                return values[0]
        records, actual, _ = office_payload('inventory', MinimumFixture())
        self.assertEqual(actual, {'available_units': 0, 'reorder_ids': [f'SKU-{i:03d}' for i in range(8)]})
        self.assertEqual(office_payload('payroll', MinimumFixture())[1], {'gross_cents': 532000, 'excluded_ids': []})
        self.assertEqual(office_payload('receivables', MinimumFixture())[1], {'overdue_cents': 0, 'overdue_ids': []})
        self.assertEqual(office_payload('procurement', MinimumFixture())[1],
                         {'selections': [[f'ITEM-{i:03d}', 'VENDOR-0'] for i in range(8)], 'total_cents': 800, 'unavailable_ids': []})
        calendar = office_payload('calendar', MinimumFixture())[1]
        self.assertEqual(len(calendar['conflicting_pairs']), 28)
        self.assertEqual(calendar['total_scheduled_minutes'], 120)
        self.assertEqual(office_payload('helpdesk', MinimumFixture())[1], {'escalate_ids': [], 'open_count': 0})

    @classmethod
    def setUpClass(cls):
        cls.rows = [r for t in ('main', 'auxiliary') for r in load_cases(ROOT, version='2026.11.28.1', track=t).to_pylist()
                    if r['source'] in {CRM_SOURCE, OFFICE_SOURCE, NATIVE_OFFICE, HOTPOT_SOURCE}]

    def test_all_new_gold_labels_and_negative_controls(self):
        self.assertEqual(Counter(r['source'] for r in self.rows),
            {CRM_SOURCE: 900, OFFICE_SOURCE: 900, NATIVE_OFFICE: 18, HOTPOT_SOURCE: 500})
        for row in self.rows:
            gold = json.loads(row['grader_spec_json'])['reference']
            self.assertTrue(grade(row, json.dumps(gold))['passed_all'])
            self.assertFalse(grade(row, 'not json')['passed_all'])
            self.assertEqual(grade(row, None)['status'], 'unknown')
            self.assertIsNone(row['routing_views_json'])
            self.assertEqual(row['annotation_disposition'], 'not_in_annotation_panel')

    def test_strict_json_and_boolean_contract(self):
        row = next(r for r in self.rows if type(json.loads(r['grader_spec_json'])['reference']) is bool)
        gold = json.loads(row['grader_spec_json'])['reference']
        for answer in ['"true"', '1', '0', 'NaN', '{"x":1,"x":1}']:
            self.assertFalse(grade(row, answer)['passed_all'])
        self.assertFalse(grade(row, json.dumps(not gold))['passed_all'])
        with self.assertRaises(ValueError):
            grade({'grader_spec_json': '{"kind":"unsupported"}'}, 'false')

    def test_native_crm_truth_reexecutes_from_fresh_graphs(self):
        api = load_crm(ROOT / 'assets/source-expansion-v1/crm_sandbox.py')
        signature_roles = defaultdict(set)
        for row in self.rows:
            if row['source'] != CRM_SOURCE:
                continue
            state = json.loads(row['router_input_json'])['state']
            call = state['proposed_tool_call']
            actual = native_verdict(api, state['initial_entities'], call['name'], call['arguments'])
            self.assertEqual(actual, json.loads(row['grader_spec_json'])['reference'])
            ref = json.loads(row['source_provenance_json'])
            signature_roles[ref['structural_signature']].add(row['evaluation_split'])
        self.assertEqual(len(signature_roles), 300)
        self.assertTrue(all(len(v) == 1 for v in signature_roles.values()))

    def test_hotpot_article_and_legacy_sentence_isolation(self):
        block = json.loads((ROOT / 'assets/source-expansion-v1/legacy-hotpot-blocklist.json').read_text())
        blocked_articles, blocked_sentences = set(block['article_sha256']), set(block['long_sentence_sha256'])
        seen = set()
        for row in self.rows:
            if row['source'] != HOTPOT_SOURCE:
                continue
            state = json.loads(row['router_input_json'])['state']
            for p in state['passages']:
                key = article_key(p['title'])
                self.assertNotIn(key, seen)
                seen.add(key)
                self.assertNotIn(hashlib.sha256(key.encode()).hexdigest(), blocked_articles)
                for sentence in p['sentences']:
                    if len(sentence) >= 100:
                        self.assertNotIn(hashlib.sha256(normalize_answer(sentence).encode()).hexdigest(), blocked_sentences)
            gold = json.loads(row['grader_spec_json'])['reference']
            passages = {p['title']: p['sentences'] for p in state['passages']}
            for title, index in gold['supporting_facts']:
                self.assertTrue(passages[title][index].strip())

    def test_office_worlds_do_not_encode_answer_by_family(self):
        decisions, verdicts = defaultdict(Counter), defaultdict(Counter)
        for row in self.rows:
            if row['source'] != OFFICE_SOURCE:
                continue
            ref = json.loads(row['source_provenance_json'])
            expected = json.loads(row['grader_spec_json'])['reference']
            if row['source_task_id'].endswith('/verify'):
                verdicts[ref['family']][expected] += 1
            if row['source_task_id'].endswith('/workflow'):
                decisions[ref['family']][expected['decision']] += 1
        self.assertEqual(len(verdicts), 6)
        self.assertTrue(all(set(v) == {True, False} for v in verdicts.values()))
        self.assertTrue(all(set(v) == {'continue', 'finish', 'escalate'} for v in decisions.values()))
        for namespace in ('crm-worlds-v1', 'office-worlds-v1'):
            self.assertEqual(Counter(world_roles(namespace).values()),
                             {'locked_test': 100, 'development': 150, 'probe_support': 50})

    def test_prior_cases_and_splits_are_unchanged(self):
        for track in ('main', 'auxiliary', 'matched'):
            old = {r['example_id']: r for r in load_cases(ROOT, '2026.11.28', track).to_pylist()}
            new = {r['example_id']: r for r in load_cases(ROOT, version='2026.11.28.1', track=track).to_pylist()}
            self.assertLessEqual(set(old), set(new))
            for eid, row in old.items():
                row.pop('dataset_version')
                current = dict(new[eid]); current.pop('dataset_version')
                self.assertEqual(row, current)
