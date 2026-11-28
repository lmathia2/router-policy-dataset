"""Create a new, publication-filtered edition without altering any parent files.

This is an export from the normalized parent release, not a raw-source downloader.
The internal view adapter is used only to materialize already-qualified frozen
views; readers of the published files do not need the internal workspace.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

import pyarrow as pa
import pyarrow.parquet as pq
from source_policy import policy, row_is_allowed
from source_stats import write_statistics

VERSION = '2026.11.27.1'
HOST_PATH = re.compile(r'/Users/|/private/var/|/var/folders/|[A-Za-z]:\\Users\\')
TEXT_FIELDS = '''dataset_version example_id source source_url source_license source_task_id task_group_id
native_task_identity evaluation_split source_split task_family phase phase_provenance
worker_protocol router_input_json prepared_worker_prompt worker_prompt_sha256 grader_spec_json
grader_spec_original_sha256 source_provenance_json annotation_disposition annotation_method
annotations_json annotation_source_payload_json annotation_source_payload_sha256 routing_views_json'''.split()
SCHEMA = pa.schema([(k, pa.string()) for k in TEXT_FIELDS] + [('grader_requires_external_assets', pa.bool_())])

def enc(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def opaque(value):
    return hashlib.sha256(str(value).encode()).hexdigest()

def remove_host_paths(value):
    if isinstance(value, dict):
        return {k: remove_host_paths(v) for k, v in value.items()}
    if isinstance(value, list):
        return [remove_host_paths(v) for v in value]
    if isinstance(value, str) and (HOST_PATH.search(value) or value.startswith('work/benchmark_v6/')):
        return 'external-asset-reference:' + opaque(value)
    return value

def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n')

def write_track(out, track, rows):
    counts = Counter()
    groups = defaultdict(list)
    for row in rows:
        groups[row['source']].append(row)
    for source, values in sorted(groups.items()):
        values.sort(key=lambda r: r['example_id'])
        for i in range(0, len(values), 1000):
            path = out / track / f'{source}-{i // 1000:04d}.parquet'
            path.parent.mkdir(parents=True, exist_ok=True)
            pq.write_table(pa.Table.from_pylist(values[i:i + 1000], schema=SCHEMA), path, compression='zstd')
            if path.stat().st_size >= 48 * 1024 * 1024:
                raise ValueError('Shard unexpectedly large; reduce chunk size before publication')
        counts[source] += len(values)
    return dict(counts)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--catalogue', type=Path, required=True)
    p.add_argument('--panel', type=Path, required=True)
    p.add_argument('--cohort', type=Path, required=True)
    p.add_argument('--internal-adapter', type=Path, required=True)
    p.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    a = p.parse_args()
    out = a.repo / 'data/releases' / VERSION
    if out.exists():
        raise ValueError('Immutable edition already exists; use a new version, never overwrite')
    sys.path.insert(0, str(a.internal_adapter))
    import codex_only_views_v5 as views
    import typed_runtime as runtime
    view_policy = json.loads((a.cohort / 'view-policy.json').read_text())
    eligible = {r['example_id']: r for r in pq.read_table(a.cohort / 'eligible.parquet').to_pylist()}
    panel = {r['example_id']: r for r in pq.read_table(a.panel / 'cases.parquet').to_pylist()}
    coverage = {r['example_id']: r for r in pq.read_table(a.panel / 'coverage.parquet').to_pylist()}
    all_rows = {}
    source_counts = Counter()
    source_rules = {}
    for track, path in [('main', a.catalogue / 'cases.parquet'), ('auxiliary', a.catalogue / 'native-metrics/cases.parquet')]:
        rows = pq.read_table(path).to_pylist()
        all_rows[track] = rows
        source_counts.update(r['source'] for r in rows)
        for source in sorted({r['source'] for r in rows}):
            source_rules[source] = dict(policy(source, a.repo), internal_catalogue_cases=source_counts[source])
    if sum(source_counts.values()) != 124764 or len(panel) != 1803:
        raise ValueError('Parent release identity/count differs; new export review required')
    out.mkdir(parents=True)
    published = {'main': [], 'auxiliary': [], 'matched': []}
    withheld = Counter()
    public_ids = set()
    for track, rows in all_rows.items():
        for original in rows:
            rule = source_rules[original['source']]
            if not row_is_allowed(original, rule):
                withheld[(original['source'], rule['review_status'] if not rule['public_data_allowed'] else 'uncleared_native_subset')] += 1
                continue
            eid = original['example_id']
            r = panel.get(eid, original)
            task_text = r['router_input_json'] + '\n' + r['prepared_worker_prompt']
            if HOST_PATH.search(task_text):
                withheld[(r['source'], 'nonportable_host_path_in_task')] += 1
                continue
            if hashlib.sha256(r['prepared_worker_prompt'].encode()).hexdigest() != r['worker_prompt_sha256']:
                raise ValueError('Worker input hash mismatch: ' + eid)
            original_spec = json.loads(r['grader_spec_json'])
            spec = remove_host_paths(original_spec)
            provenance = json.loads(r['source_ref_json'])
            provenance = {k: v for k, v in provenance.items()
                          if k in ('dataset', 'repository', 'source_repository', 'revision', 'source_revision', 'source_task_id', 'native_id')}
            status = coverage.get(eid, {}).get('annotation_disposition', 'not_in_annotation_panel')
            value = dict(dataset_version=VERSION, example_id=eid, source=r['source'],
                         source_url=rule['upstream'], source_license=rule['data_license'], source_task_id=str(r['task_id']),
                         task_group_id='world/' + opaque(r['task_group_id']),
                         native_task_identity='task/' + opaque(r['native_task_identity']),
                         evaluation_split=r.get('panel_role') or r['experiment_role'],
                         source_split=str(r.get('split', '')), task_family=r['task_family'],
                         phase=r['phase'], phase_provenance=str(r['phase_provenance']),
                         worker_protocol=r['worker_protocol'], router_input_json=r['router_input_json'],
                         prepared_worker_prompt=r['prepared_worker_prompt'], worker_prompt_sha256=r['worker_prompt_sha256'],
                         grader_spec_json=enc(spec), grader_spec_original_sha256=opaque(r['grader_spec_json']),
                         grader_requires_external_assets=spec != original_spec or r['source'] in ('spider', 'spider_recovery', 'spreadsheetbench_verified'),
                         source_provenance_json=enc(remove_host_paths(provenance)),
                         annotation_disposition=status, annotation_method=None, annotations_json=None,
                         annotation_source_payload_json=None, annotation_source_payload_sha256=None,
                         routing_views_json=None)
            if eid in panel and (r.get('source_annotation_bundle_json') or r.get('source_annotation_partial_bundle_json')):
                bundle = json.loads(r.get('source_annotation_bundle_json') or r['source_annotation_partial_bundle_json'])
                annotation = bundle.get('annotations') or bundle.get('accepted_annotations')
                if HOST_PATH.search(enc(annotation) + r['annotation_source_payload_json']):
                    withheld[(r['source'], 'nonportable_host_path_in_annotation')] += 1
                    continue
                value.update(annotation_method=bundle['profile'], annotations_json=enc(annotation),
                             annotation_source_payload_json=r['annotation_source_payload_json'],
                             annotation_source_payload_sha256=r['annotation_source_payload_sha256'])
            if eid in eligible:
                bundle = json.loads(r['source_annotation_bundle_json'])
                hashes = json.loads(eligible[eid]['view_hashes_json'])
                frozen = {}
                for mode in views.MODES:
                    for flag in (False, True):
                        built = views.build(r, mode, include_phase=flag, annotation_record=bundle,
                            phase_fact=dict(value=r['phase'], source_field='phase', basis='predeclared benchmark caller fact: ' + str(r.get('phase_provenance'))),
                            max_characters=view_policy['max_view_characters'], raw_policy=view_policy['raw_policy'],
                            demand_axes=view_policy['demand_axes'], extra_phase_paths=view_policy.get('extra_phase_paths', ()), verify=False)
                        name = 'phase_on_sha256' if flag else 'phase_off_sha256'
                        if built['evaluator_only_metadata']['view_sha256'] != hashes[mode][name]:
                            raise ValueError('Frozen view differs: ' + eid)
                        frozen[mode + ('_phase_on' if flag else '_phase_off')] = built['router_input']
                value['routing_views_json'] = enc(frozen)
                if HOST_PATH.search(value['routing_views_json']):
                    withheld[(r['source'], 'nonportable_host_path_in_view')] += 1
                    continue
                published['matched'].append(value)
            if HOST_PATH.search(enc(value)):
                raise ValueError('Unexpected host path in publication projection: ' + eid)
            published[track].append(value)
            public_ids.add(eid)
    ready = published['main'] + published['auxiliary']
    if not ready or not published['matched']:
        raise ValueError('Public release must contain actual data and qualified views')
    if len({r['example_id'] for r in ready}) != len(ready):
        raise ValueError('Duplicate published case IDs')
    if max(Counter(r['native_task_identity'] for r in ready).values()) > 3:
        raise ValueError('Task repetition cap exceeded')
    worlds = defaultdict(set)
    for r in ready:
        worlds[r['task_group_id']].add(r['evaluation_split'])
    if any(len(v) != 1 for v in worlds.values()):
        raise ValueError('Public source world crosses evaluation splits')
    counts = {track: write_track(out, track, rows) for track, rows in published.items()}
    write_statistics(out, published, source_rules)
    metadata = []
    for eid, r in coverage.items():
        metadata.append(dict(case_sha256=opaque(eid), example_id=eid if eid in public_ids else None,
            source=panel[eid]['source'], task_family=r['task_family'], phase=r['phase'], evaluation_split=r['panel_role'],
            annotation_disposition=r['annotation_disposition'], question_content_published=eid in public_ids,
            negative_checks_json=r['selected_final_negative_check_counts_json']))
    pq.write_table(pa.Table.from_pylist(metadata), out / 'all-panel-dispositions.parquet', compression='zstd')
    source_list = []
    for source, rule in sorted(source_rules.items()):
        n = sum(counts[t].get(source, 0) for t in ('main', 'auxiliary'))
        source_list.append(dict(rule, public_cases=n, public_matched_cases=counts['matched'].get(source, 0),
            publication_status='included' if n else 'metadata_only',
            observed_declaration_not_a_blanket_relicense=True))
    write_json(out / 'sources.json', source_list)
    summary = dict(dataset_version=VERSION, edition='expanded license-reviewed publication; original edition preserved',
        internal_catalogue_cases=124764, public_main_cases=len(published['main']),
        public_auxiliary_cases=len(published['auxiliary']), public_total_cases=len(ready),
        public_matched_cases=len(published['matched']), public_matched_worlds=len({r['task_group_id'] for r in published['matched']}),
        internal_annotation_panel_cases=1803, internal_strict_qualified=1711, internal_partial_unknown=3,
        internal_bounded_exhausted=89, internal_pending=0,
        public_matched_splits=dict(Counter(r['evaluation_split'] for r in published['matched'])),
        public_families=dict(sorted(Counter(r['task_family'] for r in ready).items())),
        public_phases=dict(sorted(Counter(r['phase'] for r in ready).items())),
        public_matched_families=dict(sorted(Counter(r['task_family'] for r in published['matched']).items())),
        public_matched_phases=dict(sorted(Counter(r['phase'] for r in published['matched']).items())),
        withheld=[dict(source=s, reason=reason, cases=n) for (s, reason), n in sorted(withheld.items())],
        uncleared_source_content_not_republished=True, no_worker_responses_in_public_export=True,
        candidate_roster_and_rate_card_external=True, cache_scenarios_simulated_externally=True,
        frozen_public_subset_selection='recorded source/subset license review and portable source input only; no worker outcomes used',
        all_public_eight_views_match_original_frozen_hashes=True)
    write_json(out / 'summary.json', summary)
    write_json(out / 'schema.json', dict(fields=[dict(name=f.name, type=str(f.type)) for f in SCHEMA],
        json_columns=[f.name for f in SCHEMA if f.name.endswith('_json')],
        task_group_id='SHA256 alias preserving original component equivalence and split membership',
        grader_assets='External runtime assets are not embedded. Redacted host references are opaque identifiers, not downloadable content hashes.'))
    manifest = dict(dataset_version=VERSION,
        parent_catalogue_sha256=digest(a.catalogue / 'cases.parquet'), parent_panel_sha256=digest(a.panel / 'cases.parquet'),
        parent_cohort_manifest_sha256=digest(a.cohort / 'manifest.json'),
        exporter_sha256=digest(Path(__file__)), source_policy_sha256=digest(Path(__file__).with_name('source_policy.py')),
        license_review_sha256=digest(a.repo / 'docs/license-review.json'),
        source_statistics_sha256=digest(Path(__file__).with_name('source_stats.py')),
        files_sha256={str(f.relative_to(out)): digest(f) for f in sorted(out.rglob('*')) if f.is_file()})
    write_json(out / 'manifest.json', manifest)
    print(json.dumps({k: v for k, v in summary.items() if k != 'withheld'}, indent=2))

if __name__ == '__main__':
    main()
