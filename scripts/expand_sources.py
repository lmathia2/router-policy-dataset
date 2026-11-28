"""Build an additive, source-audited edition without model inference."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import date, timedelta
import hashlib
import importlib.util
import inspect
import itertools
import json
from pathlib import Path
import random
import re
import sys
from uuid import NAMESPACE_URL, uuid5

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router_policy_dataset import load_cases, verify
from router_policy_dataset.grading import equivalent, grade
from export_public import digest, enc, write_json
from prepare_expansion_sources import article_key
from repartition_public import anchors
from source_stats import write_statistics

PARENT, VERSION = '2026.11.28', '2026.11.28.1'
CLOCK = '2026-11-28'
CRM_SOURCE = 'clbench_constructed_worlds_v1'
OFFICE_SOURCE = 'officebench_constructed_worlds_v1'
NATIVE_OFFICE = 'officebench_native_documents_v1'
HOTPOT_SOURCE = 'hotpotqa_grounded_native_v1'


def sha(v):
    return hashlib.sha256((v if isinstance(v, str) else enc(v)).encode()).hexdigest()


def world_roles(namespace):
    ids = sorted(range(300), key=lambda i: sha(namespace + '/' + str(i)))
    return {i: 'locked_test' if rank < 100 else 'development' if rank < 250 else 'probe_support'
            for rank, i in enumerate(ids)}


def make_row(source, task, world, role, state, instructions, reference, *, phase, family,
             provenance, origin, tools=None, native_hotpot=False):
    eid = source + '/' + sha(task)[:24]
    visible = dict(state=state, question=dict(kind='model_effort_ranking', candidate_configs='supplied_at_invocation',
        instructions='Rank eligible model/effort candidates using the external rate card.',
        worker_request=dict(instructions=instructions)), tool_registry=tools,
        menu_status='constructed_explicit_menu' if tools else 'not_applicable')
    prompt = 'Complete only the worker_request using the supplied state. Return JSON only.\n' + enc(visible)
    component = world if world.startswith('component/') else 'component/' + sha(world)
    spec = dict(kind='expansion_hotpot_native_v1' if native_hotpot else 'expansion_json_exact_v1',
                status='ready', reference=reference, grader='router_policy_dataset.grading.grade',
                ground_truth_scope=origin)
    return dict(dataset_version=VERSION, example_id=eid, source=source, source_url='', source_license='',
        source_task_id=task, task_group_id='world/' + sha(world), native_task_identity='task/' + sha(source + '/' + task),
        evaluation_split=role, source_split=provenance.get('native_source_split', 'constructed'), task_family=family,
        phase=phase, phase_provenance='constructed_checkpoint_from_source' if not native_hotpot else 'native_question_answering',
        worker_protocol='source-expansion-json-v1', router_input_json=enc(visible), prepared_worker_prompt=prompt,
        worker_prompt_sha256=sha(prompt), grader_spec_json=enc(spec), grader_spec_original_sha256=sha(spec),
        source_provenance_json=enc(dict(provenance, data_origin=origin)),
        annotation_disposition='not_in_annotation_panel', annotation_method=None, annotations_json=None,
        annotation_source_payload_json=None, annotation_source_payload_sha256=None, routing_views_json=None,
        grader_requires_external_assets=False, split_component_id=component)


def load_crm(path):
    spec = importlib.util.spec_from_file_location('frozen_expansion_crm', path)
    api = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = api
    spec.loader.exec_module(api)
    class FixedDate(date):
        @classmethod
        def today(cls):
            return cls.fromisoformat(CLOCK)
    api.date = FixedDate
    return api


def native_verdict(api, entities, name, arguments):
    service = api.MockCrmApi()
    stores = {'Client': ('clients', 'client_id'), 'Opportunity': ('opportunities', 'opportunity_id'),
              'Quote': ('quotes', 'quote_id')}
    for kind, values in entities.items():
        attr, idfield = stores[kind]
        for ident, value in values.items():
            getattr(service, attr)[ident] = getattr(api, kind)(**dict(value, **{idfield: ident}))
    try:
        getattr(service, name)(**deepcopy(arguments))
        return True
    except (ValueError, TypeError, KeyError, AttributeError):
        return False


def crm_rows(source):
    api = load_crm(source)
    code = source.read_text()
    roles, rows, signatures, methods = world_roles('crm-worlds-v1'), [], set(), Counter()
    operations = ['modify_opportunity', 'create_quote', 'add_note', 'create_new_contact',
                  'modify_client', 'upload_document', 'create_new_opportunity', 'modify_quote']
    for i in range(300):
        rng = random.Random(sha('crm-payload/' + str(i)))
        uid = lambda value: str(uuid5(NAMESPACE_URL, 'crm-world-v1/' + str(i) + '/' + value))
        clients = {uid('c' + str(j)): dict(name=f'Fictional account {j}', email=f'client{j}.{i}@example.com',
            status=rng.choice(['Active', 'Prospect', 'Inactive'])) for j in range(rng.randint(2, 8))}
        opportunities = {uid('o' + str(j)): dict(name=f'Opportunity {j}', client_id=rng.choice(list(clients)),
            stage=rng.choice(['Prospecting', 'Qualification', 'Proposal', 'Negotiation', 'Closed-Won', 'Closed-Lost']),
            amount=rng.randint(1, 95000), probability=rng.randint(1, 99),
            close_date=(date.fromisoformat(CLOCK) + timedelta(days=rng.randint(0, 365))).isoformat())
            for j in range(rng.randint(3, 12))}
        quotes = {uid('q' + str(j)): dict(opportunity_id=rng.choice(list(opportunities)), amount=rng.randint(1, 90000),
            status=rng.choice(['Draft', 'Sent', 'Approved', 'Rejected', 'Canceled'])) for j in range(rng.randint(2, 6))}
        entities = dict(Client=clients, Opportunity=opportunities, Quote=quotes)
        signature = sha(dict(client_status=sorted(v['status'] for v in clients.values()),
            opportunities=[(v['stage'], v['amount'], v['probability'], v['close_date']) for v in opportunities.values()],
            quotes=[(v['status'], v['amount']) for v in quotes.values()]))
        assert signature not in signatures
        signatures.add(signature)
        chosen = rng.sample(operations, 3)
        for j, name in enumerate(chosen):
            c, o, q = rng.choice(list(clients)), rng.choice(list(opportunities)), rng.choice(list(quotes))
            noisy = rng.random() < .5
            if name == 'modify_opportunity':
                updates = rng.choice([{'amount': -1 if noisy else rng.randint(1, 100000)},
                    {'probability': 100 if noisy else rng.randint(1, 99)},
                    {'notes': '' if noisy else 'Client requested an update'},
                    {'close_date': '2026-11-01' if noisy else '2027-02-01'}])
                args = dict(opportunity_id=o, updates=updates)
            elif name == 'create_quote':
                args = dict(opportunity_id=uid('missing') if noisy and i % 2 else o,
                            amount=-1 if noisy and i % 2 == 0 else rng.randint(1, 90000), status=rng.choice(['Draft', 'Sent']))
            elif name == 'add_note':
                kind = rng.choice(['Client', 'Opportunity', 'Quote'])
                target = {'Client': c, 'Opportunity': o, 'Quote': q}[kind]
                args = dict(entity_type=kind, entity_id=uid('missing') if noisy else target, content='Follow up next week')
            elif name == 'create_new_contact':
                args = dict(client_id=c, first_name='Avery', last_name='Example',
                            email='invalid-address' if noisy else f'contact.{i}.{j}@example.com')
            elif name == 'modify_client':
                args = dict(client_id=c, updates={'status': 'Closed-Won' if noisy else rng.choice(['Active', 'Inactive'])})
            elif name == 'upload_document':
                args = dict(entity_type='Opportunity', entity_id=o, file_name='budget.exe' if noisy else 'budget.pdf')
            elif name == 'create_new_opportunity':
                args = dict(name='Renewal', client_id=c, amount=rng.randint(1, 100000), stage='Proposal',
                            probability=100 if noisy else rng.randint(1, 99))
            else:
                args = dict(quote_id=q, updates={'amount': 10000001 if noisy else rng.randint(1, 100000)})
            result = native_verdict(api, entities, name, args)
            assert result == native_verdict(api, entities, name, args)
            tools = [dict(name=n, description=inspect.getdoc(getattr(api.MockCrmApi, n)) or n,
                          python_signature=str(inspect.signature(getattr(api.MockCrmApi, n))))
                     for n in [name] + [n for n in operations if n != name][:2]]
            state = dict(context=dict(api_implementation=code, runtime=dict(clock=CLOCK,
                python='3.12', pydantic='2.12.5', email_validator='2.4.0',
                date_today_is_snapshot_date=True, network_access=False)), initial_entities=entities,
                proposed_tool_call=dict(name=name, arguments=args), harness=dict(phase='verify'),
                permissions=dict(in_memory_invocation_authorized=True, live_execution=False),
                context_provenance='New independently generated fictional graph; same pinned CL-Bench simulator, not a new real organization.')
            rows.append(make_row(CRM_SOURCE, f'world-{i:03d}/{name}', f'crm-procedural-v1/{i}', roles[i], state,
                'Would the proposed call be accepted without a validation, type, key or attribute error by the supplied API? '
                'Use the snapshot date for date.today(). Do not execute a tool. Return only JSON true or false.', result,
                phase='verify', family='enterprise_crm_analysis', tools=tools,
                provenance=dict(generator='independent_crm_graph_v1', world=i, operation=name,
                    source_revision='5bf1dc5b07dd941e30bbbfdee2bf03b8c7bb93c3', structural_signature=signature,
                    native_oracle_runs=2), origin='constructed_new_world_native_API_ground_truth'))
            methods[name] += 1
    return rows, dict(worlds=300, distinct_structural_signatures=len(signatures), operation_counts=dict(methods),
        native_preflight_replays=1800, native_api_families=1, real_organizations=0)


def office_payload(family, rng):
    n = rng.randint(8, 24)
    if family == 'inventory':
        records = [dict(id=f'SKU-{j:03d}', stock=rng.randint(0, 200), reserved=rng.randint(0, 50),
                        reorder_level=rng.randint(5, 45)) for j in range(n)]
        result = dict(available_units=sum(max(r['stock'] - r['reserved'], 0) for r in records),
                      reorder_ids=[r['id'] for r in records if max(r['stock'] - r['reserved'], 0) < r['reorder_level']])
        rule = 'Available units=max(stock-reserved,0). Sum available units and list IDs with available units strictly below reorder_level, in record order.'
    elif family == 'receivables':
        records = [dict(id=f'INV-{j:03d}', amount_cents=rng.randint(1000, 500000), paid=rng.choice([True, False]),
                        due_date=(date.fromisoformat(CLOCK) + timedelta(days=rng.randint(-60, 30))).isoformat()) for j in range(n)]
        overdue = [r for r in records if not r['paid'] and r['due_date'] < CLOCK]
        result = dict(overdue_cents=sum(r['amount_cents'] for r in overdue), overdue_ids=[r['id'] for r in overdue])
        rule = f'As of {CLOCK}, overdue means unpaid and due_date strictly before the as-of date. Return overdue_cents and overdue_ids in record order. Do not rescale cents.'
    elif family == 'payroll':
        records = [dict(id=f'EMP-{j:03d}', hours=rng.randint(10, 65), hourly_cents=2 * rng.randint(700, 6000),
                        approved=rng.choice([True, True, False])) for j in range(n)]
        result = dict(gross_cents=sum((min(r['hours'], 40) * r['hourly_cents'] +
                    max(r['hours'] - 40, 0) * r['hourly_cents'] * 3 // 2) for r in records if r['approved']),
                      excluded_ids=[r['id'] for r in records if not r['approved']])
        rule = 'Pay approved records only. First 40 hours are at hourly_cents, overtime is 1.5 times that rate. Return total gross_cents and excluded_ids in record order.'
    elif family == 'procurement':
        records = [dict(id=f'ITEM-{j:03d}', quantity=rng.randint(1, 30), deadline_days=rng.randint(3, 14),
                        bids=[dict(vendor=f'VENDOR-{k}', unit_cents=rng.randint(100, 5000), lead_days=rng.randint(1, 18),
                                   approved=rng.choice([True, True, False])) for k in range(4)]) for j in range(n)]
        selected, cost, missing = [], 0, []
        for r in records:
            eligible = [b for b in r['bids'] if b['approved'] and b['lead_days'] <= r['deadline_days']]
            if eligible:
                b = min(eligible, key=lambda b: (b['unit_cents'], b['vendor']))
                selected.append([r['id'], b['vendor']]); cost += r['quantity'] * b['unit_cents']
            else:
                missing.append(r['id'])
        result = dict(selections=selected, total_cents=cost, unavailable_ids=missing)
        rule = 'For each item choose the cheapest approved vendor meeting its deadline_days; ties break by vendor ID. Return selections as [item_id,vendor_id] pairs in record order, total_cents=quantity*unit_cents summed over selected items, and unavailable_ids for items with no eligible bid.'
    elif family == 'calendar':
        records = [dict(id=f'EVENT-{j:03d}', room=rng.choice(['A', 'B', 'C']), start_minute=rng.randint(480, 1000),
                        duration_minutes=rng.choice([15, 30, 45, 60, 90])) for j in range(n)]
        pairs = [[a['id'], b['id']] for a, b in itertools.combinations(records, 2) if a['room'] == b['room'] and
                 max(a['start_minute'], b['start_minute']) < min(a['start_minute'] + a['duration_minutes'], b['start_minute'] + b['duration_minutes'])]
        result = dict(conflicting_pairs=pairs, total_scheduled_minutes=sum(r['duration_minutes'] for r in records))
        rule = 'All events occur on one day. Intervals are [start_minute,start_minute+duration_minutes). A conflict requires same room and strictly positive overlap. Return conflicting_pairs in increasing input-pair order and total_scheduled_minutes counting every event duration once.'
    else:
        records = [dict(id=f'TICKET-{j:03d}', severity=rng.choice(['low', 'medium', 'high', 'critical']),
                        age_minutes=rng.randint(0, 600), sla_minutes=rng.choice([60, 120, 240, 480]),
                        resolved=rng.choice([True, False, False])) for j in range(n)]
        todo = [r for r in records if not r['resolved'] and (r['severity'] == 'critical' or r['age_minutes'] > r['sla_minutes'])]
        result = dict(escalate_ids=[r['id'] for r in todo], open_count=sum(not r['resolved'] for r in records))
        rule = 'Escalate unresolved tickets if critical or age_minutes is strictly greater than sla_minutes. Return escalate_ids in record order and open_count for all unresolved tickets.'
    return records, result, rule


def office_rows():
    roles, rows = world_roles('office-worlds-v1'), []
    families = ['inventory', 'receivables', 'payroll', 'procurement', 'calendar', 'helpdesk']
    for i in range(300):
        family = families[i % len(families)]
        records, reference, rule = office_payload(family, random.Random(sha('office-payload/' + str(i))))
        base = dict(records=records, policy=rule, snapshot_date=CLOCK,
                    provenance='Constructed fictional office fixture, inspired by OfficeBench operations. Not an original OfficeBench task or real business record.')
        provenance = dict(generator='office_records_v1', world=i, family=family, structural_payload_sha256=sha(records))
        for task in ('produce', 'verify', 'workflow'):
            state = deepcopy(base)
            if task == 'produce':
                request, expected, phase = rule + ' Return exactly the specified JSON object, without extra fields.', reference, 'produce'
            elif task == 'verify':
                proposed = deepcopy(reference)
                if (i // 6) % 2:
                    key = next(k for k, v in proposed.items() if isinstance(v, int))
                    proposed[key] += 1
                state['proposed_summary'] = proposed
                request, expected, phase = 'Check every field of proposed_summary against the records and policy. Return only JSON true if every value and list order is correct; otherwise false.', equivalent(proposed, reference), 'verify'
            else:
                status = (i // 6) % 3
                state['harness'] = dict(can_publish=status != 0, artifact_exists=status == 2,
                    failed_checks=['missing_required_output'] if status == 1 else [], phase='verify')
                state['decision_policy'] = 'Escalate if can_publish is false. Otherwise continue if failed_checks is nonempty or artifact_exists is false. Otherwise finish.'
                request, expected, phase = 'Apply decision_policy to the visible harness state. Return exactly {"decision":"continue"}, {"decision":"finish"} or {"decision":"escalate"}.', {'decision': ['escalate', 'continue', 'finish'][status]}, 'verify'
            rows.append(make_row(OFFICE_SOURCE, f'world-{i:03d}/{task}', f'office-procedural-v1/{i}', roles[i], state,
                request, expected, phase=phase, family='office_enterprise', provenance=provenance,
                origin='constructed_independent_office_records_deterministic_policy_ground_truth'))
    assert len({sha(json.loads(r['router_input_json'])['state']['records']) for r in rows}) == 300
    return rows


def native_office_rows(path, old_component):
    rows = []
    for item in json.loads(path.read_text()):
        world = old_component if item['legacy_world_overlap'] else 'office-native/' + item['asset_component_sha256']
        sheet = max(item['sheets'], key=lambda s: len(s['rows']))
        data = sheet['rows']
        numeric = [c for c in range(max(map(len, data))) if sum(c < len(r) and type(r[c]) in (int, float) for r in data[1:]) >= 3]
        if not numeric:
            continue
        col = numeric[-1]
        values = [(i + 1, r[col]) for i, r in enumerate(data) if i and col < len(r) and type(r[col]) in (int, float)]
        threshold = sorted(v for _, v in values)[len(values) // 2]
        measure = bool(re.search(r'score|midterm|final|revenue|income|age|satisfaction|hours|amount|cost|quantity|units|total|hw[0-9]', str(data[0][col]), re.I))
        statistic = sum(v for _, v in values) if measure else sum(v == threshold for _, v in values)
        statistic_rule = (f'sum of numeric data cells in column {col+1}, starting at row 2 and ignoring null/text' if measure else f'number of data rows whose numeric column {col+1} equals {threshold}')
        for variant in ('sum', 'filter', 'audit'):
            state = dict(source_sheet=sheet, harness=dict(phase='gather' if variant == 'filter' else 'verify'),
                         source_format='Lossless values-only projection of the original source worksheet; row/column positions are one-based, including the first header row.')
            if variant == 'sum':
                request = f'Return the {statistic_rule} as {{"total":number}}.'
                expected = {'total': statistic}
            elif variant == 'filter':
                request = f'Return {{"row_numbers":[...]}} for data rows where numeric column {col+1} is strictly greater than {threshold}. Ignore null/text, use original one-based row positions, preserve row order.'
                expected = {'row_numbers': [i for i, v in values if v > threshold]}
            else:
                correct = int(item['asset_component_sha256'][:2], 16) % 2 == 0
                proposed = statistic + (0 if correct else 1)
                state['proposed_total'] = proposed
                request = f'Is proposed_total the correct {statistic_rule}? Return JSON true or false.'
                expected = correct
            rows.append(make_row(NATIVE_OFFICE, item['source_path'] + '/' + variant, world, 'locked_test', state,
                request, expected, phase='gather' if variant == 'filter' else 'verify', family='documents_spreadsheets',
                provenance=dict(source_revision='b978b808667c32b52ce19a67ce1def1de9ae02b7',
                    source_asset=item['source_path'], raw_asset_sha256=item['raw_sha256'],
                    native_asset_component=item['asset_component_sha256'], legacy_world_overlap=item['legacy_world_overlap'],
                    connected_source_asset_sha256=item['connected_source_asset_sha256']),
                origin='constructed_checkpoint_on_unchanged_native_office_values_not_full_original_agent_task'))
    return rows


def hotpot_rows(path):
    rows = []
    for line in path.read_text().splitlines():
        r = json.loads(line)
        passages = [dict(title=t, sentences=ss) for t, ss in zip(r['context']['title'], r['context']['sentences'])]
        state = dict(question=r['question'], passages=passages, harness=dict(phase='produce'),
                     evidence_provenance='Original HotpotQA distractor context. Sentences in each passage are zero-indexed.')
        reference = dict(answer=r['answer'], supporting_facts=[list(f) for f in
            zip(r['supporting_facts']['title'], r['supporting_facts']['sent_id'])])
        rows.append(make_row(HOTPOT_SOURCE, r['id'], 'hotpot-native-disjoint/' + r['id'], r['evaluation_split'], state,
            'Answer using the passages. Return exactly {"answer":"short source answer or yes/no",'
            '"supporting_facts":[["exact passage title",zero_based_sentence_index],...]}. '
            'The native benchmark measures normalized answer match and annotated supporting-fact match.', reference,
            phase='produce', family='grounded_qa_retrieval', provenance=dict(native_question_id=r['id'],
                native_source_split=r['native_source_split'], native_type=r['type'], native_level=r['level'],
                article_keys=sorted(article_key(t) for t in r['context']['title'])),
            origin='native_question_answer_and_support_indices_source_verified_not_expert_reannotated', native_hotpot=True))
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=ROOT)
    args = p.parse_args()
    root, assets = args.repo, ROOT / 'assets/source-expansion-v1'
    out, old = root / 'data/releases' / VERSION, root / 'data/releases' / PARENT
    if out.exists():
        raise ValueError('Immutable edition already exists')
    verify(root, PARENT)
    selection = json.loads((assets / 'selection.json').read_text())
    for name, h in selection['files_sha256'].items():
        assert digest(assets / name) == h
    tracks = {t: load_cases(root, PARENT, t).to_pylist() for t in ('main', 'auxiliary', 'matched')}
    protected = {r['example_id']: sha({k: v for k, v in r.items() if k != 'dataset_version'})
                 for r in tracks['main'] + tracks['auxiliary']}
    old_office = next(r['split_component_id'] for r in tracks['main'] if r['source'] == 'office_mail_evidence')
    crm, crm_audit = crm_rows(assets / 'crm_sandbox.py')
    office, native, hotpot = office_rows(), native_office_rows(assets / 'office-native.json', old_office), hotpot_rows(assets / 'hotpot-native.jsonl')
    new = crm + office + native + hotpot
    sources = json.loads((old / 'sources.json').read_text())
    by_source = {r['source']: r for r in sources}
    for source, parent_source, license, note in [
        (CRM_SOURCE, 'arc_crm_native_preflight', 'MIT AND CC-BY-4.0', 'New procedurally generated graphs, one pinned CL-Bench simulator; not extra native organizations or archived conversations.'),
        (OFFICE_SOURCE, 'office_mail_evidence', 'cc-by-4.0', 'New constructed office records and explicit policies, inspired by OfficeBench operations; not native OfficeBench task completion.'),
        (NATIVE_OFFICE, 'office_mail_evidence', 'apache-2.0', 'Unmodified authored source worksheet values; constructed extraction/aggregation/audit checkpoints. Shared files, partial row copies and native co-occurrence grouped.'),
        (HOTPOT_SOURCE, 'hotpotqa', 'cc-by-sa-4.0', 'Native distractor questions, answers and supporting-fact indices. Native EM/F1 auxiliary metrics, not exhaustive semantic correctness. Article-disjoint selected sources.')]:
        value = dict(by_source[parent_source], source=source, data_license=license,
                     review_status='source_verified_additive_expansion', note=note,
                     internal_catalogue_cases=None, public_cases=sum(r['source'] == source for r in new), public_matched_cases=0,
                     checked_on='2026-11-28')
        if source in (CRM_SOURCE, OFFICE_SOURCE):
            value.update(additional_evidence_urls=[value['evidence_url']],
                evidence_url='https://github.com/lmathia2/router-policy-dataset/blob/main/NOTICE.md',
                code_license='MIT (new generator; pinned upstream code retains its original terms)',
                data_origin_class='constructed_procedural')
        else:
            value['data_origin_class'] = 'native_asset_derived' if source == NATIVE_OFFICE else 'native_annotation'
        sources.append(value); by_source[source] = value
    controls = Counter()
    for r in new:
        rule = by_source[r['source']]
        r.update(source_url=rule['upstream'], source_license=rule['data_license'])
        ref = json.loads(r['grader_spec_json'])['reference']
        assert grade(r, enc(ref))['passed_all']
        assert grade(r, 'not JSON')['passed_all'] is False
        assert grade(r, None)['status'] == 'unknown'
        wrong = (not ref) if type(ref) is bool else {'__wrong__': True}
        assert grade(r, enc(wrong))['passed_all'] is False
        controls[r['source']] += 4
    for values in tracks.values():
        for r in values:
            r['dataset_version'] = VERSION
    tracks['main'].extend(crm + office + native)
    tracks['auxiliary'].extend(hotpot)
    rows = tracks['main'] + tracks['auxiliary']
    assert len({r['example_id'] for r in rows}) == len(rows)
    assert all(sha({k: v for k, v in r.items() if k != 'dataset_version'}) == protected[r['example_id']]
               for r in rows if r['example_id'] in protected)
    seen = defaultdict(set)
    for r in rows:
        for key in anchors(r) + [('component', r['split_component_id'])]:
            seen[key].add(r['evaluation_split'])
        assert sha(r['prepared_worker_prompt']) == r['worker_prompt_sha256']
        assert '/Users/' not in enc(r)
    assert all(len(s) == 1 for s in seen.values())
    assert {r['source'] for r in rows} == {r['source'] for r in rows if r['evaluation_split'] == 'locked_test'}
    out.mkdir(parents=True)
    schema = pq.read_schema(next((old / 'main').glob('*.parquet')))
    for track, values in tracks.items():
        for source in sorted({r['source'] for r in values}):
            group = sorted((r for r in values if r['source'] == source), key=lambda r: r['example_id'])
            for i in range(0, len(group), 1000):
                path = out / track / f'{source}-{i // 1000:04d}.parquet'
                path.parent.mkdir(exist_ok=True)
                pq.write_table(pa.Table.from_pylist(group[i:i + 1000], schema=schema), path, compression='zstd')
    for name in ['all-panel-dispositions.parquet', 'schema.json']:
        (out / name).write_bytes((old / name).read_bytes())
    (out / 'parent-split-audit.json').write_bytes((old / 'split-audit.json').read_bytes())
    assignments = pq.read_table(old / 'split-assignments.parquet').to_pylist()
    assignments.extend(dict(example_id=r['example_id'], evaluation_split=r['evaluation_split'],
        split_component_id=r['split_component_id'], parent_evaluation_split=None, reason='additive_new_source_world') for r in new)
    pq.write_table(pa.Table.from_pylist(assignments, schema=pq.read_schema(old / 'split-assignments.parquet')), out / 'split-assignments.parquet', compression='zstd')
    write_statistics(out, tracks, by_source)
    write_json(out / 'sources.json', sources)
    summary = json.loads((old / 'summary.json').read_text())
    summary.update(dataset_version=VERSION, edition='additive native-source and explicitly constructed world expansion',
        public_main_cases=len(tracks['main']), public_auxiliary_cases=len(tracks['auxiliary']), public_total_cases=len(rows),
        public_splits=dict(Counter(r['evaluation_split'] for r in rows)),
        public_families=dict(sorted(Counter(r['task_family'] for r in rows).items())),
        public_phases=dict(sorted(Counter(r['phase'] for r in rows).items())),
        new_cases=len(new), all_parent_cases_and_splits_unchanged=True,
        new_strict_annotated_view_cases=0)
    write_json(out / 'summary.json', summary)
    audit = dict(version=VERSION, parent=PARENT, model_calls=0, model_effort_responses_generated=0,
        new_cases=len(new), new_by_source=dict(Counter(r['source'] for r in new)),
        new_worlds_by_source={s: len({r['split_component_id'] for r in new if r['source'] == s}) for s in sorted({r['source'] for r in new})},
        new_test_worlds_by_source={s: len({r['split_component_id'] for r in new if r['source'] == s and r['evaluation_split'] == 'locked_test'}) for s in sorted({r['source'] for r in new})},
        crm=crm_audit, source_selection=selection, grader_controls=dict(controls),
        cross_split_known_world_task_exact_input_state_components=0,
        all_parent_task_payloads_labels_views_and_roles_unchanged=True,
        new_rows_in_strict_annotated_comparison=False,
        limitations=['Procedural worlds share generators and are not independent organizations or new native benchmark tasks.',
            'HotpotQA grades match native annotations; alternative semantically valid answers/proofs may differ.',
            'Exact/group checks do not establish absence of unknown semantic duplication or public/pretraining exposure.',
            'New task ground truth is verified; independent state/demand annotations and frozen eight-view qualification are not asserted.'])
    write_json(out / 'expansion-audit.json', audit)
    manifest = dict(dataset_version=VERSION, parent_release=PARENT, parent_release_manifest_sha256=digest(old / 'manifest.json'),
        expansion_script_sha256=digest(Path(__file__)), grader_sha256=digest(ROOT / 'router_policy_dataset/grading.py'),
        source_selection_sha256=digest(assets / 'selection.json'), source_statistics_sha256=digest(ROOT / 'scripts/source_stats.py'),
        files_sha256={str(p.relative_to(out)): digest(p) for p in sorted(out.rglob('*')) if p.is_file()})
    write_json(out / 'manifest.json', manifest)
    print(json.dumps({k: v for k, v in audit.items() if k != 'source_selection'}, indent=2))


if __name__ == '__main__':
    main()
