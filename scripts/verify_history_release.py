"""Read back every new checkpoint, grader and provider view against original raw rows."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import sys

import pyarrow as pa
import pyarrow.parquet as pq

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from router_policy_dataset import load_cases, verify, worker_request, routing_view
from router_policy_dataset.messages import normalize_messages, validate_messages
from router_policy_dataset.history_tasks import VERSION, AUDIT_KIND, TIER_KIND, audit_task, enc, clean_messages, qualify
from router_policy_dataset.provider_requests import openai_responses_request, anthropic_messages_request
from build_history_release import sha, native_aliases, read, write, check_grader, split_assignments, recover_bfcl_aliases
from export_curated import weights
from source_stats import write_statistics


def source_rows(path, wanted):
    if path.suffix == '.parquet':
        index = 0
        names = pq.read_schema(path).names
        for batch in pq.ParquetFile(path).iter_batches(columns=[k for k in
                ('messages', 'target_tier', 'target_tier_id') if k in names], batch_size=16):
            for row in batch.to_pylist():
                if index in wanted:
                    yield index, row
                index += 1
    else:
        opener = gzip.open if path.suffix == '.gz' else open
        with opener(path, 'rt') as stream:
            for index, line in enumerate(stream):
                if index in wanted:
                    yield index, json.loads(line)


def run(args):
    out = args.repo / 'data/releases' / VERSION
    manifest = verify(args.repo, VERSION)
    parent = args.repo / 'data/releases/2026.12.06.1'
    old_manifest = verify(args.repo, '2026.12.06.1')
    parent_meta = load_cases(args.repo, '2026.12.06.1', 'all', columns=[
        'example_id', 'source', 'native_task_identity', 'task_group_id', 'worker_prompt_sha256',
        'router_input_json', 'evaluation_split', 'split_component_id', 'source_task_id', 'source_split',
        'lineage_anchors', 'messages_sha256', 'case_track', 'phase', 'task_family']).to_pylist()
    files = [out/n for n in manifest['files_sha256'] if n.endswith('.parquet') and
             n.startswith(('main/trace_audit__', 'auxiliary/twinrouterbench_tier'))]
    additions = []
    for path in files:
        additions.extend(pq.read_table(path).to_pylist())
    assert len(additions) == 652
    original_components = {}
    original_twin_components = {}
    catalogue = args.archive.parent.parent / 'catalogue-v3/raw_trace'
    for path in sorted(catalogue.glob('*.parquet')):
        for row in pq.read_table(path, columns=['example_id', 'source', 'split_component_id', 'source_provenance_json']).to_pylist():
            original_components[row['example_id']] = row['split_component_id']
            if row['source'] == 'twinrouterbench':
                original_twin_components.setdefault(json.loads(row['source_provenance_json'])['source_row'], row['split_component_id'])
    # Bind grouping to the complete native request, not the shared final instruction.
    for index, row in enumerate(additions):
        provenance = json.loads(row['source_provenance_json'])
        spec = json.loads(row['grader_spec_json'])
        base = dict(row, messages=row['messages'][:-1], example_id=(
            'original-twin/' + provenance['source_record_id'] if spec['kind'] == TIER_KIND
            else provenance['parent_trace_example_id']))
        prompt = worker_request(row)['messages'][-1]['content']
        new = qualify(base, pq.read_schema(files[0]), source=row['source'], source_url=row['source_url'],
            license_name=row['source_license'], prompt=prompt, reference=spec['reference'], kind=spec['kind'],
            provenance=provenance, tier_only=spec['kind'] == TIER_KIND)
        assert new['example_id'] == row['example_id']
        new['split_component_id'] = (original_twin_components.get(provenance['source_row']) if spec['kind'] == TIER_KIND
            else original_components[provenance['parent_trace_example_id']])
        additions[index] = new
    restored = recover_bfcl_aliases(parent_meta, additions, args.external.parent.parent/'items/full.jsonl')
    assigned, _ = split_assignments(parent_meta, additions, args.archive)
    assert all(assigned[r['example_id']]['evaluation_split'] == r['evaluation_split']
               and assigned[r['example_id']]['split_component_id'] == r['split_component_id'] for r in parent_meta)
    for row in additions:
        row.update(assigned[row['example_id']])
    write(out/'recovered-source-identities.json', restored)
    raw_groups = defaultdict(list)
    counts = Counter()
    gate_counts = Counter()
    for row in additions:
        validate_messages(row['messages'])
        check_grader(row)
        request = worker_request(row)
        assert request['tools'] == [] and not request['tools_execution_allowed']
        assert len(request['messages']) == len(row['messages'])
        assert json.loads(row['prepared_worker_prompt']) == {k:request[k] for k in
            ('messages', 'tools', 'active_benchmark_instructions')}
        for function, options in ((openai_responses_request, dict(max_output_tokens=4096)),
                                  (anthropic_messages_request, dict(max_tokens=4096))):
            body = function(row, model='offline-qualification-only', **options)
            assert body['tool_choice'] in ('none', {'type': 'none'})
        spec = json.loads(row['grader_spec_json'])
        if spec['kind'] == AUDIT_KIND:
            annotation = json.loads(row['annotations_json'])
            annotation['demands'].update(maintain_state='routine', integrate_evidence='routine',
                derive_result='routine', produce_usable_artifact='routine')
            row['annotations_json'] = enc(annotation)
            views = json.loads(row['routing_views_json'])
            for name, view in views.items():
                if name.startswith('typed_state_judgments'):
                    view['state']['query_judgments'] = annotation
            row['routing_views_json'] = enc(views)
            prompt, reference = audit_task(row['messages'][:-1])
            assert reference == spec['reference'] and prompt == request['messages'][-1]['content']
            gate_counts[reference['gate']] += 1
            for mode in ('prompt_only', 'raw_history', 'typed_state', 'typed_state_judgments'):
                off, on = routing_view(row, mode), routing_view(row, mode, True)
                assert on['state'].pop('caller_phase') == 'verify' and on == off
        provenance = json.loads(row['source_provenance_json'])
        original = provenance.get('original_source')
        if spec['kind'] == AUDIT_KIND:
            provenance['original_dataset'] = ('bfcl' if original == 'twinrouterbench' else
                'swebench_verified' if original == 'replay_gap' else Path(provenance['source_relative_path']).stem)
            row['source_provenance_json'] = enc(provenance)
        if spec['kind'] == TIER_KIND:
            path = args.external / 'twinrouterbench/data/train.parquet'
            end = len(row['messages']) - 1
        else:
            path = args.external / provenance['source_relative_path']
            end = json.loads(row['conversation_provenance_json'])['source_prefix_end_exclusive']
        assert end == len(row['messages']) - 1
        raw_groups[path].append((row, provenance['source_row'], end))
        counts[row['source']] += 1
    raw_verified = 0
    source_hashes = {}
    for path, values in sorted(raw_groups.items()):
        source_hashes[str(path.relative_to(args.external))] = sha(path)
        for row, _, _ in values:
            assert json.loads(row['source_provenance_json'])['source_file_sha256'] == source_hashes[str(path.relative_to(args.external))]
        by_index = defaultdict(list)
        for row, index, end in values:
            by_index[index].append((row, end))
        for index, raw in source_rows(path, set(by_index)):
            messages = json.loads(raw['messages']) if isinstance(raw['messages'], str) else raw['messages']
            for row, end in by_index[index]:
                safe = [{k:v for k,v in m.items() if k in
                    ('role', 'content', 'tool_calls', 'tool_call_id', 'name', 'source_message_index')}
                    for m in messages[:end]]
                normalized = normalize_messages(safe)
                if normalized != row['messages'][:-1]:
                    assert clean_messages(dict(messages=normalized)) == row['messages'][:-1], (
                        'Raw prefix mismatch', row['example_id'], str(path), index)
                spec = json.loads(row['grader_spec_json'])
                if spec['kind'] == TIER_KIND:
                    assert end == len(messages) and spec['reference']['tier'] == raw['target_tier']
                else:
                    assert end < len(messages) or json.loads(row['source_provenance_json'])['original_source'] == 'twinrouterbench'
                raw_verified += 1
    assert raw_verified == len(additions)
    updated = {r['example_id']:r for r in additions}
    for name in manifest['files_sha256']:
        if name.startswith(('main/trace_audit__', 'matched/trace_audit__', 'auxiliary/twinrouterbench_tier')) and name.endswith('.parquet'):
            path = out/name
            table = pq.read_table(path)
            pq.write_table(pa.Table.from_pylist([updated[r['example_id']] for r in table.to_pylist()], schema=table.schema), path, compression='zstd')
    # Export hashed relationships, not raw message text, from every archive run.
    nodes = []
    for row in parent_meta + additions:
        keys = native_aliases(row)
        nodes.append(dict(case_id=row['example_id'], keys=[hashlib.sha256(k.encode()).hexdigest() for k in keys],
            split=row['evaluation_split'], component=row['split_component_id']))
    archive_count = 0
    for batch in pq.ParquetFile(args.archive).iter_batches(
            columns=['native_task_identity', 'lineage_anchors_json'], batch_size=512):
        for row in batch.to_pylist():
            keys = json.loads(row['lineage_anchors_json']) + [row['native_task_identity']]
            nodes.append(dict(case_id=None, keys=[hashlib.sha256(k.encode()).hexdigest() for k in keys],
                split=None, component=None))
            archive_count += 1
    parents = list(range(len(nodes)))
    def find(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i
    seen = {}
    for index, node in enumerate(nodes):
        for key in node['keys']:
            if key in seen:
                parents[find(index)] = find(seen[key])
            else:
                seen[key] = index
    groups = defaultdict(set)
    for index, node in enumerate(nodes):
        if node['case_id'] is not None:
            groups[find(index)].add(node['split'])
    assert all(len(splits) == 1 for splits in groups.values())
    pq.write_table(pa.Table.from_pylist(nodes), out/'split-lineage-graph.parquet', compression='zstd')
    inherited = [n for n in old_manifest['files_sha256'] if n.endswith('.parquet') and n.startswith(('main/', 'auxiliary/', 'matched/'))]
    assert all(sha(out/n) == old_manifest['files_sha256'][n] for n in inherited)
    schema = read(out/'schema.json')
    schema['canonical_history_schema'] = 'messages: MESSAGE_TYPE; lineage_anchors: list<string>; null-only old columns unified by loader'
    write(out/'schema.json', schema)
    rows = parent_meta + additions
    matched_ids = set(load_cases(args.repo, '2026.12.06.1', 'matched', columns=['example_id'])['example_id'].to_pylist())
    matched_ids.update(r['example_id'] for r in additions if r['case_track'] == 'main')
    tracks = {t: [r for r in rows if r['case_track'] == t] for t in ('main', 'auxiliary')}
    tracks['matched'] = [r for r in rows if r['example_id'] in matched_ids]
    rules = {r['source']:r for r in read(out/'sources.json')}
    write_statistics(out, tracks, rules)
    summary = read(out/'summary.json')
    summary['splits'] = dict(Counter(r['evaluation_split'] for r in rows))
    summary['added_splits'] = dict(Counter(r['evaluation_split'] for r in additions))
    summary['added_source_split_components'] = {s:len({r['split_component_id'] for r in additions if r['source']==s})
        for s in sorted({r['source'] for r in additions})}
    write(out/'summary.json', summary)
    write(out/'plan-weights.json', {track: weights(values) for track, values in tracks.items()})
    result = dict(status='passed', checked_new_cases=len(additions), raw_prefixes_verified=raw_verified,
        source_files_rehashed=len(source_hashes), source_files_sha256=source_hashes,
        inherited_shards_byte_identical=len(inherited), cross_split_known_alias_groups=0,
        archived_runs_in_lineage_graph=archive_count, source_counts=dict(counts),
        constructed_gate_distribution=dict(gate_counts), provider_templates_checked_per_case=2,
        native_histories_flattened=False, live_provider_acceptance_tested=False,
        provider_calls=0, model_effort_response_generation=False,
        grader_controls='gold, wrong gate/tool/tier, malformed JSON, duplicate keys, absent response')
    write(out/'history-qualification.json', result)
    original_counts = Counter((json.loads(r['source_provenance_json'])['original_source'],
        json.loads(r['source_provenance_json'])['original_dataset'], r['source']) for r in additions)
    write(out/'added-original-source-counts.json', [dict(original_source=k[0], original_dataset=k[1],
        task_variant=k[2], cases=v) for k,v in sorted(original_counts.items())])
    manifest['conversion_code_sha256'] = sha(REPO/'scripts/build_history_release.py')
    manifest['verification_code_sha256'] = sha(__file__)
    manifest['files_sha256'] = {str(p.relative_to(out)):sha(p) for p in sorted(out.rglob('*'))
        if p.is_file() and p.name != 'manifest.json'}
    write(out/'manifest.json', manifest)
    print(enc(result))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=REPO)
    p.add_argument('--external', type=Path, required=True)
    p.add_argument('--archive', type=Path, required=True)
    run(p.parse_args())
