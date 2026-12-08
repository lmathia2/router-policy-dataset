"""Add qualified, provenance-bound tool-history tasks without running models."""
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import sys

import pyarrow as pa
import pyarrow.parquet as pq

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from router_policy_dataset import verify, worker_request
from router_policy_dataset.grading import grade
from router_policy_dataset.history_tasks import VERSION, AUDIT_KIND, TIER_KIND, TIERS, audit_task, qualify, enc
from router_policy_dataset.messages import normalize_messages, MESSAGE_TYPE
from build_native_conversations import native_aliases
from source_stats import write_statistics

PARENT = '2026.12.06.1'
PRIORITY = {'development': 0, 'probe_support': 1, 'locked_test': 2}
UPSTREAM = {'twinrouterbench': ('Amorph/TwinRouterBench', 'apache-2.0'),
    'replay_gap': ('ashritha0907/replay-gap-trajectories', 'cc-by-4.0'),
    'finding_the_right_fit': ('yixuanli97/finding-the-right-fit', 'cc-by-nc-4.0')}


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + '\n')


def permission(source, provenance):
    if source not in UPSTREAM:
        return False, 'trajectory_data_redistribution_license_unresolved'
    if source == 'twinrouterbench':
        # The Apache wrapper does not clear unrelated embedded benchmark assets.
        ident = provenance.get('source_record_id', '')
        if not ident.startswith('bfcl_'):
            return False, 'embedded_benchmark_rights_not_cleared_for_this_addition'
    return True, 'publisher_terms_retained'


def recover_bfcl_aliases(parent_rows, additions, items):
    """Restore official IDs hidden behind older normalized/public case hashes."""
    lookup = {}
    with Path(items).open() as stream:
        for line in stream:
            row = json.loads(line)
            if row.get('source') == 'bfcl' and row.get('meta', {}).get('orig_id'):
                lookup[row['id']] = row['meta']['orig_id']
    restored = []
    for row in parent_rows + additions:
        if row['source'] == 'bfcl':
            ident = lookup.get(row['source_task_id'].removeprefix('full/'))
            if not ident:
                raise ValueError('BFCL original identity not recoverable: ' + row['example_id'])
        elif row['source'] in ('trace_audit__twinrouterbench', 'twinrouterbench_tier'):
            ident = row['source_task_id']
        else:
            continue
        row['lineage_anchors'] = sorted(set((row.get('lineage_anchors') or []) + ['bfcl-official-task/' + ident]))
        restored.append(dict(example_id=row['example_id'], original_dataset='bfcl', official_task_id=ident))
    return restored


def check_grader(row):
    reference = json.loads(row['grader_spec_json'])['reference']
    assert grade(row, enc(reference))['passed_all']
    assert grade(row, None)['status'] == 'unknown'
    assert not grade(row, '{}')['passed_all']
    assert not grade(row, '{"x":1,"x":2}')['passed_all']
    wrong = deepcopy(reference)
    if 'gate' in wrong:
        wrong['gate'] = 'finish_original_task'
        assert not grade(row, enc(wrong))['passed_all']
        wrong = deepcopy(reference)
        wrong['recent_calls'][0]['tool'] += '_wrong'
        assert not grade(row, enc(wrong))['passed_all']
    else:
        wrong['tier'] = TIERS[(TIERS.index(reference['tier']) + 1) % len(TIERS)]
        assert not grade(row, enc(wrong))['passed_all']
    assert worker_request(row)['eligible_for_scored_evaluation']


def split_assignments(parent_rows, additions, archive):
    """Union all archive aliases before assigning additions; never demote a holdout."""
    parents = []
    seen = {}
    def find(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i
    def add(keys):
        i = len(parents)
        parents.append(i)
        for key in keys:
            if key in seen:
                parents[find(i)] = find(seen[key])
            else:
                seen[key] = i
        return i
    row_nodes = {}
    added_ids = {r['example_id'] for r in additions}
    for row in parent_rows + additions:
        row_nodes[row['example_id']] = add(native_aliases(row))
    archive_count = 0
    for batch in pq.ParquetFile(archive).iter_batches(
            columns=['native_task_identity', 'lineage_anchors_json'], batch_size=256):
        for row in batch.to_pylist():
            add(json.loads(row['lineage_anchors_json']) + [row['native_task_identity']])
            archive_count += 1
    groups = defaultdict(list)
    for row in parent_rows + additions:
        groups[find(row_nodes[row['example_id']])].append(row)
    aliases = defaultdict(list)
    for alias, node in seen.items():
        aliases[find(node)].append(alias)
    mapping = {}
    for root, rows in groups.items():
        component = 'history-component/' + hashlib.sha256(enc(sorted(aliases[root])).encode()).hexdigest()
        old = [r['evaluation_split'] for r in rows if r['example_id'] not in added_ids]
        inherited_components = {r['split_component_id'] for r in rows if r['example_id'] not in added_ids}
        if len(inherited_components) == 1:
            component = next(iter(inherited_components))
        bucket = int(hashlib.sha256(component.encode()).hexdigest()[:8], 16) % 100
        split = max(old, key=PRIORITY.get) if old else (
            'development' if bucket < 60 else 'probe_support' if bucket < 80 else 'locked_test')
        if any(r['source'].endswith('finding_the_right_fit') for r in rows):
            split = 'locked_test'
        for row in rows:
            mapping[row['example_id']] = dict(split_component_id=component, evaluation_split=split)
    # Ensure every new source has an actual held-out component without moving any test to train.
    for source in sorted({r['source'] for r in additions}):
        values = [r for r in additions if r['source'] == source]
        if values and not any(mapping[r['example_id']]['evaluation_split'] == 'locked_test' for r in values):
            chosen = min(mapping[r['example_id']]['split_component_id'] for r in values)
            for value in mapping.values():
                if value['split_component_id'] == chosen:
                    value['evaluation_split'] = 'locked_test'
    for row in parent_rows:
        assert PRIORITY[mapping[row['example_id']]['evaluation_split']] >= PRIORITY[row['evaluation_split']]
    # Check the complete graph, including aliases from excluded runs.
    split_by_root = defaultdict(set)
    for ident, node in row_nodes.items():
        split_by_root[find(node)].add(mapping[ident]['evaluation_split'])
    assert all(len(v) == 1 for v in split_by_root.values())
    return mapping, archive_count


def run(args):
    base, work, repo = args.traces, args.work, args.repo
    out = repo / 'data/releases' / VERSION
    if out.exists():
        raise ValueError('New version already exists; never overwrite a published edition')
    old = repo / 'data/releases' / PARENT
    manifest = verify(repo, PARENT)
    files = [old / n for n in manifest['files_sha256'] if n.endswith('.parquet') and n.startswith(('main/', 'auxiliary/'))]
    schema = pa.unify_schemas([pq.read_schema(p) for p in files], promote_options='permissive')
    # Published single-turn shards inferred null-only nested types; restore the canonical history types.
    schema = pa.schema([pa.field(f.name, MESSAGE_TYPE if f.name == 'messages' else
        pa.list_(pa.string()) if f.name == 'lineage_anchors' else
        pa.string() if pa.types.is_null(f.type) and f.name.endswith('_json') else f.type)
        for f in schema])
    meta_columns = ['example_id', 'source', 'native_task_identity', 'task_group_id', 'worker_prompt_sha256',
        'router_input_json', 'evaluation_split', 'split_component_id', 'source_task_id', 'source_split',
        'lineage_anchors', 'messages_sha256', 'case_track', 'phase', 'task_family']
    parent_rows = pq.read_table(files, columns=meta_columns).to_pylist()
    assert len(parent_rows) == 42408
    evidence = {}
    for source, (upstream, license_name) in UPSTREAM.items():
        info = read(args.evidence / (upstream.replace('/', '__') + '.json'))
        assert info['cardData']['license'] == license_name
        evidence[source] = dict(upstream='https://huggingface.co/datasets/' + upstream,
            revision=info['sha'], license=license_name,
            license_document_sha256=sha(args.evidence / (upstream.replace('/', '__') + '.md')))
    work.mkdir(parents=True, exist_ok=True)
    local = work / 'qualified-local'
    local.mkdir(exist_ok=True)
    dispositions = []
    additions = []
    template_rows = {}
    qualified_counts = Counter()
    public_counts = Counter()
    local_buffer = []
    local_shard = 0
    def save_local():
        nonlocal local_buffer, local_shard
        if local_buffer:
            pq.write_table(pa.Table.from_pylist(local_buffer, schema=schema),
                local / f'cases-{local_shard:04d}.parquet', compression='zstd')
            local_shard += 1
            local_buffer = []
    for path in sorted((base / 'catalogue-v3/raw_trace').glob('*.parquet')):
        for batch in pq.ParquetFile(path).iter_batches(batch_size=8):
            for row in batch.to_pylist():
                original = row['source']
                provenance = json.loads(row['source_provenance_json'])
                if original == 'twinrouterbench':
                    template_rows.setdefault(provenance['source_row'], row)
                disposition = dict(example_id=row['example_id'], source=original)
                try:
                    prompt, reference = audit_task(row['messages'])
                    rule = evidence.get(original)
                    prov = dict(provenance, parent_trace_example_id=row['example_id'], original_source=original,
                        original_dataset=('bfcl' if original == 'twinrouterbench' else 'swebench_verified'
                            if original == 'replay_gap' else Path(provenance['source_relative_path']).stem
                            if original == 'finding_the_right_fit' else original.removeprefix('cmu_')),
                        conversion='deterministic_observation_audit_v1', task_transformation='constructed_handoff_audit',
                        source_revision=rule['revision'] if rule else None,
                        original_task_completion_or_next_action_not_graded=True)
                    new = qualify(row, schema, source='trace_audit__' + original,
                        source_url=rule['upstream'] if rule else 'https://huggingface.co/datasets/' + (
                            'SWE-Gym/OpenHands-Sampled-Trajectories' if original == 'swegym_openhands' else 'cx-cmu/agent_trajectories'),
                        license_name=rule['license'] if rule else 'unresolved_trajectory_data_license',
                        prompt=prompt, reference=reference, kind=AUDIT_KIND, provenance=prov)
                    check_grader(new)
                    qualified_counts[original] += 1
                    allowed, reason = permission(original, provenance)
                    disposition.update(qualification='qualified_constructed_contract', publication=reason)
                    if allowed:
                        additions.append(new)
                        public_counts[original] += 1
                    local_buffer.append(new)
                except (ValueError, TypeError, KeyError) as error:
                    disposition.update(qualification='held', reason=str(error))
                dispositions.append(disposition)
                if len(local_buffer) >= 32:
                    save_local()
        print(enc(dict(event='trace_shard_qualified', file=path.name, qualified=sum(qualified_counts.values()),
                       public_candidates=len(additions))), flush=True)
    save_local()
    # Source tier targets apply only to the publisher's full original prefix.
    raw_twin = args.external / 'twinrouterbench/data/train.parquet'
    raw_sha = sha(raw_twin)
    for index, raw in enumerate(pq.read_table(raw_twin).to_pylist()):
        if raw['benchmark'] != 'bfcl':
            continue
        disposition = dict(example_id='original-twin/' + raw['id'], source='twinrouterbench_tier')
        try:
            if raw['target_tier'] not in TIERS:
                raise ValueError('Unknown source tier')
            prefix = json.loads(raw['messages'])
            row = deepcopy(template_rows.get(index) or {})
            row.update(example_id='original-twin/' + raw['id'], source_task_id=str(raw['instance_id']),
                source_split='train', messages=normalize_messages(prefix),
                native_task_identity='twin/bfcl/' + str(raw['instance_id']),
                task_group_id='twin-bfcl/' + str(raw['instance_id']),
                lineage_anchors=['twin/bfcl/' + str(raw['instance_id'])],
                conversation_provenance_json=enc(dict(source_prefix_end_exclusive=len(prefix),
                    source_prefix_sha256=hashlib.sha256(enc(prefix).encode()).hexdigest(),
                    exact_publisher_prefix=True, next_assistant_response_excluded=True)))
            prov = dict(original_source='twinrouterbench', original_dataset='bfcl', source_file='data/train.parquet',
                source_file_sha256=raw_sha, source_row=index, source_record_id=raw['id'],
                source_revision=evidence['twinrouterbench']['revision'], source_step_index=raw['step_index'],
                exact_original_prefix=True, target_origin='publisher_target_tier',
                locally_reexecuted_or_independently_adjudicated=False)
            prompt = ('Predict the publisher\'s cheapest-sufficient tier for the next call at this exact '
                'TwinRouterBench prefix. Return only {"tier":"low"|"mid"|"mid_high"|"high"}. '
                'This is agreement with a fixed publisher tier label, not a claim about a new model roster.')
            new = qualify(row, schema, source='twinrouterbench_tier',
                source_url=evidence['twinrouterbench']['upstream'], license_name='apache-2.0',
                prompt=prompt, reference=dict(tier=raw['target_tier']), kind=TIER_KIND,
                provenance=prov, tier_only=True)
            check_grader(new)
            additions.append(new)
            disposition['qualification'] = 'exact_source_prefix_tier_agreement'
        except (ValueError, TypeError, KeyError) as error:
            disposition.update(qualification='held', reason=str(error))
        dispositions.append(disposition)
    # Cap added variants by native task using identities, never target values.
    cap = Counter()
    selected = []
    for row in sorted(additions, key=lambda r: r['example_id']):
        key = row['native_task_identity']
        if cap[key] >= 3:
            dispositions.append(dict(example_id=row['example_id'], source=row['source'],
                qualification='held', reason='three_added_checkpoints_per_native_task_cap'))
            continue
        cap[key] += 1
        selected.append(row)
    restored = recover_bfcl_aliases(parent_rows, selected, args.external.parent.parent/'items/full.jsonl')
    assignments, archive_count = split_assignments(parent_rows, selected,
        base / 'trace-output-v2/all-trajectory-prefixes.parquet')
    changed = []
    for row in parent_rows:
        value = assignments[row['example_id']]
        if value['evaluation_split'] != row['evaluation_split']:
            changed.append(dict(example_id=row['example_id'], old=row['evaluation_split'], new=value['evaluation_split']))
    for row in selected:
        row.update(assignments[row['example_id']])
    # Parent rows retain their original protocol edition and exact input/grade contracts.
    # Only split/component metadata can change in a cumulative release.
    out.mkdir(parents=True)
    for name in manifest['files_sha256']:
        if name.startswith(('main/', 'auxiliary/', 'matched/')) and name.endswith('.parquet'):
            source = old / name
            target = out / name
            target.parent.mkdir(parents=True, exist_ok=True)
            table = pq.read_table(source)
            ids = table['example_id'].to_pylist()
            splits = [assignments[i]['evaluation_split'] for i in ids]
            components = [assignments[i]['split_component_id'] for i in ids]
            if splits == table['evaluation_split'].to_pylist() and components == table['split_component_id'].to_pylist():
                shutil.copyfile(source, target)
            else:
                for column, values in [('evaluation_split', splits), ('split_component_id', components)]:
                    table = table.set_column(table.schema.get_field_index(column), table.schema.field(column), pa.array(values))
                pq.write_table(table, target, compression='zstd')
        elif not name.endswith('.parquet') and name not in ('sources.json', 'summary.json', 'source-counts.json',
                'source-counts.csv', 'upstream-counts.json', 'upstream-counts.csv', 'schema.json'):
            shutil.copyfile(old / name, out / name)
    for source in sorted({r['source'] for r in selected}):
        rows = [r for r in selected if r['source'] == source]
        for track in ('main', 'auxiliary', 'matched'):
            values = [r for r in rows if r['case_track'] == track or (track == 'matched' and r['case_track'] == 'main')]
            for start in range(0, len(values), 32):
                target = out / track / f'{source}-{start//32:04d}.parquet'
                target.parent.mkdir(exist_ok=True)
                pq.write_table(pa.Table.from_pylist(values[start:start+32], schema=schema), target, compression='zstd')
    rules = {r['source']: r for r in read(old / 'sources.json')}
    for source in sorted({r['source'] for r in selected}):
        original = 'twinrouterbench' if source == 'twinrouterbench_tier' else source.removeprefix('trace_audit__')
        values = [r for r in selected if r['source'] == source]
        rule = evidence[original]
        rules[source] = dict(source=source, upstream=rule['upstream'], data_license=rule['license'],
            public_cases=len(values), public_matched_cases=sum(r['case_track'] == 'main' for r in values),
            public_data_allowed=True, checked_on='2026-12-07', evidence_url=rule['upstream'] + '/blob/' + rule['revision'] + '/README.md',
            source_revision=rule['revision'], review_status='publisher_terms_retained',
            note='Evaluation only; no training/fine-tuning/distillation or commercial use.' if original == 'finding_the_right_fit' else
                'Retain original embedded-source copyrights and licenses; no blanket relicense.',
            original_source=original, observed_declaration_not_a_blanket_relicense=True)
    for r in parent_rows:
        r.update(assignments[r['example_id']])
    rows = parent_rows + selected
    matched_ids = set(pq.read_table([old/n for n in manifest['files_sha256'] if n.startswith('matched/') and n.endswith('.parquet')],
        columns=['example_id'])['example_id'].to_pylist())
    tracks = {t: [r for r in rows if r['case_track'] == t] for t in ('main', 'auxiliary')}
    added_ids = {r['example_id'] for r in selected}
    tracks['matched'] = [r for r in rows if r['example_id'] in matched_ids or (r['example_id'] in added_ids and r['case_track'] == 'main')]
    write_statistics(out, tracks, rules)
    write(out / 'sources.json', list(rules.values()))
    report = dict(dataset_version=VERSION, parent_version=PARENT, inherited_cases=len(parent_rows),
        added_cases=len(selected), public_total_cases=len(rows), public_main_cases=len(tracks['main']),
        public_auxiliary_cases=len(tracks['auxiliary']), public_matched_cases=len(tracks['matched']),
        matched_is_subset_not_additive=True, sources=len(rules),
        splits=dict(Counter(r['evaluation_split'] for r in rows)), families=dict(Counter(r['task_family'] for r in rows)),
        phases=dict(Counter(r['phase'] for r in rows)), added_by_source=dict(Counter(r['source'] for r in selected)),
        added_with_linked_tool_history=sum(r['tool_result_count'] > 0 for r in selected),
        added_tool_result_messages=sum(r['tool_result_count'] for r in selected),
        local_qualified_by_source=dict(qualified_counts), locally_qualified_total=sum(qualified_counts.values()),
        parent_split_promotions=len(changed), prior_locked_test_never_demoted=True,
        archived_trajectory_alias_rows_unioned=archive_count, known_cross_split_alias_conflicts=0,
        no_model_effort_responses_generated=True, provider_calls=0,
        inherited_task_protocol_versions_retained=True, exact_original_agent_continuation_qualification_claimed=False,
        source_tier_labels_not_local_execution_verified=True,
        original_population_and_parent_exclusions_retained=True)
    write(out / 'summary.json', report)
    write(out / 'history-dispositions.json', dispositions)
    write(out / 'split-migrations.json', changed)
    write(out / 'history-source-evidence.json', evidence)
    write(out / 'recovered-source-identities.json', restored)
    write(out / 'schema.json', dict(fields=[dict(name=f.name, type=str(f.type)) for f in schema],
        row_dataset_version='Task protocol edition; inherited rows retain 2026.12.06.1 in this cumulative release.',
        new_grader_kinds=[AUDIT_KIND, TIER_KIND]))
    write(out / 'manifest.json', dict(dataset_version=VERSION, parent_release=PARENT,
        parent_manifest_sha256=sha(old/'manifest.json'), inherited_row_dataset_versions=[PARENT],
        conversion_code_sha256=sha(__file__), provider_calls=0,
        files_sha256={str(p.relative_to(out)): sha(p) for p in sorted(out.rglob('*')) if p.is_file()}))
    write(work / 'summary.json', report)
    print(enc(report), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=REPO)
    p.add_argument('--traces', type=Path, required=True)
    p.add_argument('--external', type=Path, required=True)
    p.add_argument('--evidence', type=Path, required=True)
    p.add_argument('--work', type=Path, required=True)
    run(p.parse_args())
