"""Create a new, grouped split edition from immutable public parent files.

No candidate outcomes, gold labels or annotation judgments inform selection.
Old development/support examples become held out only for fresh training runs.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys

import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router_policy_dataset import load_cases, verify
from export_public import SCHEMA, digest, enc, write_json, write_track
from source_stats import write_statistics

PARENT = '2026.11.27.1'
VERSION = '2026.11.28'
SEED = 'router-policy-grouped-source-coverage-v1'


def sha(value):
    return hashlib.sha256(value.encode()).hexdigest()


def anchors(row):
    # Spider integer row IDs restart in each original source split.
    native = ('spider/' + row['source_split'] + '/' + row['source_task_id']
              if row['source'] == 'spider' else row['native_task_identity'])
    result = [('world', row['task_group_id']), ('native', native),
              ('worker', row['worker_prompt_sha256'])]
    state = json.loads(row['router_input_json']).get('state')
    packed = enc(state)
    if state and len(packed) >= 160:
        result.append(('exact_state', sha(packed)))
    return result


def assign_splits(rows):
    """Union known related rows, preserve all prior test cases, then fill gaps."""
    parent = list(range(len(rows)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    seen = {}
    for i, row in enumerate(rows):
        for key in anchors(row):
            if key in seen:
                parent[find(i)] = find(seen[key])
            else:
                seen[key] = i
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[find(i)].append(row)
    components = {}
    for values in groups.values():
        key = 'component/' + sha('\n'.join(sorted(r['example_id'] for r in values)))
        components[key] = values
    choices, reasons = {}, {}
    priority = {'development': 0, 'probe_support': 1, 'locked_test': 2}
    for key, values in components.items():
        splits = {r['evaluation_split'] for r in values}
        choices[key] = max(splits, key=priority.get)
        reasons[key] = 'preserved' if len(splits) == 1 else 'related_input_component_union'
    by_source = defaultdict(set)
    for key, values in components.items():
        for r in values:
            by_source[r['source']].add(key)
    repaired = []
    for source, keys in sorted(by_source.items()):
        if any(choices[k] == 'locked_test' for k in keys):
            continue
        total = sum(sum(r['source'] == source for r in components[k]) for k in keys)
        target = max(1, math.ceil(total * .2))
        chosen_cases = 0
        for key in sorted(keys, key=lambda k: sha(SEED + '\n' + source + '\n' + k)):
            choices[key] = 'locked_test'
            reasons[key] = 'whole_world_test_only' if len(keys) == 1 else 'source_coverage_group_holdout'
            chosen_cases += sum(r['source'] == source for r in components[key])
            if chosen_cases >= target:
                break
        repaired.append(dict(source=source, available_components=len(keys), requested_test_cases=target,
                             assigned_test_cases=chosen_cases, whole_source_held_out=len(keys) == 1))
    assignments = {}
    for key, values in components.items():
        for r in values:
            assignments[r['example_id']] = dict(evaluation_split=choices[key], split_component_id=key,
                parent_evaluation_split=r['evaluation_split'], reason=reasons[key])
    for row in rows:
        if row['evaluation_split'] == 'locked_test':
            assert assignments[row['example_id']]['evaluation_split'] == 'locked_test'
    return assignments, repaired


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    args = p.parse_args()
    root = args.repo
    old = root / 'data/releases' / PARENT
    out = root / 'data/releases' / VERSION
    if out.exists():
        raise ValueError('Immutable edition exists; use a new version')
    parent_manifest = verify(root, PARENT)
    tracks = {t: load_cases(root, PARENT, t).to_pylist() for t in ('main', 'auxiliary', 'matched')}
    rows = tracks['main'] + tracks['auxiliary']
    assignments, repaired = assign_splits(rows)
    protected = {}
    for row in rows:
        protected[row['example_id']] = sha(enc({k: v for k, v in row.items()
            if k not in ('dataset_version', 'evaluation_split', 'native_task_identity')}))
    for values in tracks.values():
        for row in values:
            row.update(dataset_version=VERSION, evaluation_split=assignments[row['example_id']]['evaluation_split'],
                       split_component_id=assignments[row['example_id']]['split_component_id'])
            if row['source'] == 'spider':
                row['native_task_identity'] = 'task/' + sha('spider/' + row['source_split'] + '/' + row['source_task_id'])
            assert sha(enc({k: v for k, v in row.items() if k not in
                ('dataset_version', 'evaluation_split', 'native_task_identity', 'split_component_id')})) == protected[row['example_id']]
    # Every recorded relationship and native identity must be confined to one split.
    for key in ('task_group_id', 'native_task_identity', 'worker_prompt_sha256', 'split_component_id'):
        groups = defaultdict(set)
        for row in rows:
            groups[row[key]].add(row['evaluation_split'])
        assert all(len(v) == 1 for v in groups.values()), key
    assert {r['source'] for r in rows} == {r['source'] for r in rows if r['evaluation_split'] == 'locked_test'}
    out.mkdir(parents=True)
    schema = SCHEMA.append(pa.field('split_component_id', pa.string()))
    for track, values in tracks.items():
        for source in sorted({r['source'] for r in values}):
            group = sorted((r for r in values if r['source'] == source), key=lambda r: r['example_id'])
            for i in range(0, len(group), 1000):
                path = out / track / f'{source}-{i // 1000:04d}.parquet'
                path.parent.mkdir(exist_ok=True)
                pq.write_table(pa.Table.from_pylist(group[i:i + 1000], schema=schema), path, compression='zstd')
    sources = json.loads((old / 'sources.json').read_text())
    rules = {r['source']: r for r in sources}
    write_statistics(out, tracks, rules)
    write_json(out / 'sources.json', sources)
    report_rows = [dict(example_id=eid, **v) for eid, v in sorted(assignments.items())]
    pq.write_table(pa.Table.from_pylist(report_rows), out / 'split-assignments.parquet', compression='zstd')
    dispositions = pq.read_table(old / 'all-panel-dispositions.parquet').to_pylist()
    for row in dispositions:
        if row.get('example_id') in assignments:
            row['evaluation_split'] = assignments[row['example_id']]['evaluation_split']
    pq.write_table(pa.Table.from_pylist(dispositions), out / 'all-panel-dispositions.parquet', compression='zstd')
    summary = json.loads((old / 'summary.json').read_text())
    summary.update(dataset_version=VERSION, edition='new grouped split protocol; prior editions preserved',
        public_splits=dict(Counter(r['evaluation_split'] for r in rows)),
        public_matched_splits=dict(Counter(r['evaluation_split'] for r in tracks['matched'])),
        all_published_sources_have_locked_test=True)
    write_json(out / 'summary.json', summary)
    schema_doc = json.loads((old / 'schema.json').read_text())
    schema_doc.update(fields=[dict(name=f.name, type=str(f.type)) for f in schema],
        task_group_id='Original source-world alias, preserved; split_component_id additionally unions related inputs.',
        split_component_id='Stable union of original worlds, native tasks, exact worker prompts and nontrivial exact states.')
    write_json(out / 'schema.json', schema_doc)
    audit = dict(protocol=SEED, parent_version=PARENT, new_version=VERSION,
        source_gap_repairs=repaired, total_cases=len(rows),
        changed_split_cases=sum(v['evaluation_split'] != v['parent_evaluation_split'] for v in assignments.values()),
        cross_split_worlds=0, cross_split_native_identities=0, cross_split_exact_worker_inputs=0,
        cross_split_exact_nontrivial_states=0, cross_split_components=0,
        all_prior_test_cases_still_test=True, all_worker_inputs_graders_annotations_and_views_unchanged=True,
        spider_identity_correction='Namespace original row index by original source split; old integer IDs collided across unrelated questions.',
        no_candidate_outcomes_or_gold_used_for_selection=True,
        validity='Retrospective source-group holdout for fresh fits using this edition only. Not pristine if a router saw parent development/support cases.',
        limitations=['No guarantee against pretraining/public-data exposure or undetected semantic near-duplicates.',
            'Single-world sources are test-only, with no within-source adaptation data.',
            'Small source-level samples do not support precise domain-wide estimates.'])
    write_json(out / 'split-audit.json', audit)
    manifest = dict(dataset_version=VERSION, parent_release=PARENT,
        parent_release_manifest_sha256=digest(old / 'manifest.json'),
        splitter_sha256=digest(Path(__file__)), source_statistics_sha256=digest(Path(__file__).with_name('source_stats.py')),
        files_sha256={str(f.relative_to(out)): digest(f) for f in sorted(out.rglob('*')) if f.is_file()})
    write_json(out / 'manifest.json', manifest)
    assert digest(old / 'manifest.json') == manifest['parent_release_manifest_sha256']
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    main()
