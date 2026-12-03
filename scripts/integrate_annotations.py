"""Publish a new immutable annotation edition; never generate model responses."""
from collections import Counter,defaultdict
from pathlib import Path
import argparse
import csv
import json
import shutil
import sys
import pyarrow as pa
import pyarrow.parquet as pq

REPO=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(REPO))
from router_policy_dataset import load_cases,verify,routing_view
from build_native_conversations import enc,filehash,read,write,write_shards
from source_stats import write_statistics

PARENT='2026.12.01'
VERSION='2026.12.03'
FIELDS=('annotation_disposition','annotation_method','annotations_json','annotation_source_payload_json',
        'annotation_source_payload_sha256','routing_views_json')
META=('example_id','source','task_family','phase','evaluation_split','native_task_identity','task_group_id','split_component_id')


def digest(value):
    import hashlib
    return hashlib.sha256(value.encode()).hexdigest()


def prepare(checkpoint,assets):
    """Whitelist public fields; collection receipts, account details and paths stay local."""
    if assets.exists():raise ValueError('Annotation input snapshot already exists')
    manifest=read(checkpoint/'manifest.json')
    for name,want in manifest['files_sha256'].items():
        if filehash(checkpoint/name)!=want:raise ValueError('Changed annotation checkpoint')
    source=pq.read_table(checkpoint/'qualified-cases.parquet').to_pylist()
    rows=[]
    for row in source:
        rows.append(dict(example_id=row['example_id'],source=row['source'],evaluation_split=row['evaluation_split'],
            worker_prompt_sha256=row['worker_prompt_sha256'],router_input_sha256=digest(row['router_input_json']),
            grader_spec_sha256=digest(row['grader_spec_json']),**{key:row[key] for key in FIELDS}))
    coverage=pq.read_table(checkpoint/'coverage.parquet')
    assert len(rows)==2184 and coverage.num_rows==2318
    serialized=enc(rows)
    if any(marker in serialized for marker in ('/Users/','work/benchmark_v6/','access_token','refresh_token')):
        raise ValueError('Private collection data in annotation projection')
    assets.mkdir(parents=True)
    pq.write_table(pa.Table.from_pylist(rows),assets/'annotations.parquet',compression='zstd')
    pq.write_table(coverage,assets/'dispositions.parquet',compression='zstd')
    write(assets/'manifest.json',dict(qualified_cases=2184,campaign_cases=2318,
        source_checkpoint_manifest_sha256=filehash(checkpoint/'manifest.json'),
        protocol='source-only Codex annotation followed by a separate fresh Codex review',
        model='gpt-6.2-sol',effort='medium',independent_provider_claim=False,
        future_worker_responses_used=False,phase_visible_to_extractors=False,
        native_execution_qualification_promoted=False,model_effort_response_generation=False,
        files_sha256={p.name:filehash(p) for p in sorted(assets.glob('*.parquet'))}))


def integrate(repo,version=VERSION,parent=PARENT):
    old=repo/'data/releases'/parent;out=repo/'data/releases'/version
    if out.exists():raise ValueError('Immutable edition already exists; choose a new version')
    verify(repo,parent)
    assets=repo/'assets/annotation-expansion-v1';inputs=read(assets/'manifest.json')
    for name,want in inputs['files_sha256'].items():
        if filehash(assets/name)!=want:raise ValueError('Changed annotation input')
    annotations={r['example_id']:r for r in pq.read_table(assets/'annotations.parquet').to_pylist()}
    dispositions={r['example_id']:r for r in pq.read_table(assets/'dispositions.parquet').to_pylist()}
    assert len(annotations)==2184 and len(dispositions)==2318 and set(annotations)<=set(dispositions)
    assert {k for k,v in dispositions.items() if v['annotation_disposition']=='qualified_for_strict_comparison'}==set(annotations)
    out.mkdir(parents=True)
    for path in old.iterdir():
        if path.is_file() and path.name not in ('manifest.json',):shutil.copy2(path,out/path.name)
    tracks={t:[] for t in ('main','auxiliary','matched')};matched=defaultdict(list);seen=set();touched=set();schema=None
    old_matched=set(load_cases(repo,parent,'matched',columns=['example_id'])['example_id'].to_pylist())
    assert not old_matched&set(annotations)
    for track in ('main','auxiliary'):
        for path in sorted((old/track).glob('*.parquet')):
            table=pq.read_table(path);schema=table.schema;rows=table.to_pylist()
            for row in rows:
                key=row['example_id'];assert key not in seen;seen.add(key)
                row['dataset_version']=version
                if key in dispositions:
                    d=dispositions[key];assert all(row[k]==d[k] for k in ('source','phase','evaluation_split','task_family'))
                    touched.add(key)
                    if key in annotations:
                        a=annotations[key]
                        assert row['worker_prompt_sha256']==a['worker_prompt_sha256']
                        assert digest(row['router_input_json'])==a['router_input_sha256']
                        assert digest(row['grader_spec_json'])==a['grader_spec_sha256']
                        assert row['evaluation_split']==a['evaluation_split']
                        row.update({k:a[k] for k in FIELDS})
                        assert len(json.loads(row['routing_views_json']))==8
                        for mode in ('prompt_only','raw_history','typed_state','typed_state_judgments'):
                            for phase in (False,True):routing_view(row,mode,phase)
                    else:
                        assert not row['annotations_json'] and not row['routing_views_json']
                        row.update(annotation_disposition=d['annotation_disposition'],
                            annotation_method='source_codex_author_then_separate_blind_codex_review')
                metadata={k:row[k] for k in META}
                tracks[track].append(metadata)
                if row['annotation_disposition']=='qualified_for_strict_comparison':
                    matched[row['source']].append(row);tracks['matched'].append(metadata)
            destination=out/track/path.name;destination.parent.mkdir(exist_ok=True)
            pq.write_table(pa.Table.from_pylist(rows,schema=schema),destination,compression='zstd')
    assert touched==set(dispositions) and len(seen)==53469
    assert {r['example_id'] for r in tracks['matched']}==old_matched|set(annotations)
    for source,rows in matched.items():write_shards(out,'matched',rows,schema)
    inventory=read(out/'sources.json')
    counts=Counter(r['source'] for r in tracks['matched'])
    for record in inventory:record['public_matched_cases']=counts[record['source']]
    write(out/'sources.json',inventory)
    rules={r['source']:r for r in inventory};write_statistics(out,tracks,rules)
    panel=pq.read_table(old/'all-panel-dispositions.parquet');records=panel.to_pylist()
    for row in dispositions.values():
        records.append(dict(case_sha256=digest(row['example_id']),**{k:row[k] for k in
            ('example_id','source','task_family','phase','evaluation_split','annotation_disposition')},
            question_content_published=True,negative_checks_json=None))
    pq.write_table(pa.Table.from_pylist(records,schema=panel.schema),out/'all-panel-dispositions.parquet',compression='zstd')
    coverage=[]
    all_rows=tracks['main']+tracks['auxiliary'];matched_ids={r['example_id'] for r in tracks['matched']}
    for dimension in ('source','task_family','phase','evaluation_split'):
        groups=defaultdict(list)
        for row in all_rows:groups[row[dimension]].append(row)
        for value,rows in sorted(groups.items()):
            coverage.append(dict(dimension=dimension,value=value,cases=len(rows),
                qualified_matched=sum(r['example_id'] in matched_ids for r in rows),
                newly_qualified=sum(r['example_id'] in annotations for r in rows),
                campaign_excluded=sum(r['example_id'] in dispositions and r['example_id'] not in annotations for r in rows)))
    write(out/'annotation-coverage.json',coverage)
    with (out/'annotation-coverage.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(coverage[0]),lineterminator='\n');writer.writeheader();writer.writerows(coverage)
    summary=read(old/'summary.json')
    summary.update(dataset_version=version,edition='Reviewed expansion annotations; task inputs and splits unchanged',
        public_matched_cases=len(matched_ids),public_matched_worlds=len({r['task_group_id'] for r in tracks['matched']}),
        new_cases=0,new_strict_annotated_view_cases=len(annotations),annotation_campaign_cases=len(dispositions),
        annotation_campaign_excluded_cases=len(dispositions)-len(annotations),
        public_matched_splits=dict(Counter(r['evaluation_split'] for r in tracks['matched'])),
        public_matched_families=dict(Counter(r['task_family'] for r in tracks['matched'])),
        public_matched_phases=dict(Counter(r['phase'] for r in tracks['matched'])),
        response_generation=False)
    write(out/'summary.json',summary)
    write(out/'annotation-audit.json',dict(parent_version=parent,dataset_version=version,
        inherited_qualified_cases=len(old_matched),new_qualified_cases=len(annotations),qualified_cases=len(matched_ids),
        annotation_campaign_cases=len(dispositions),campaign_dispositions=dict(Counter(r['annotation_disposition'] for r in dispositions.values())),
        public_task_cases=len(seen),task_inputs_graders_native_messages_and_splits_unchanged=True,
        native_execution_qualification_promoted=False,all_matched_views=8,independent_provider_claim=False,
        evaluation_protocol_scope='Frozen legacy worker input; typed native-message execution still requires separate contract qualification',
        response_generation=False))
    write(out/'manifest.json',dict(dataset_version=version,parent_release=parent,
        parent_release_manifest_sha256=filehash(old/'manifest.json'),annotation_input_manifest_sha256=filehash(assets/'manifest.json'),
        integration_code_sha256=filehash(Path(__file__)),
        helper_code_sha256={name:filehash(repo/'scripts'/name) for name in ('build_native_conversations.py','source_stats.py')},
        files_sha256={str(p.relative_to(out)):filehash(p) for p in sorted(out.rglob('*')) if p.is_file()}))
    print(enc(dict(version=version,public_cases=len(seen),qualified_matched_cases=len(matched_ids),new_qualified=len(annotations))))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,default=REPO)
    parser.add_argument('--version',default=VERSION)
    parser.add_argument('--parent',default=PARENT)
    parser.add_argument('--checkpoint',type=Path,help='Maintainer-only: prepare sanitized inputs from the completed local overlay')
    args=parser.parse_args()
    if args.checkpoint:prepare(args.checkpoint,args.repo/'assets/annotation-expansion-v1')
    integrate(args.repo,args.version,args.parent)


if __name__=='__main__':main()
