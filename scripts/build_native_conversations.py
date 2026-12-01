"""Build an immutable typed-message edition and an optional local trace catalogue.

Every case is self-contained. External trajectories without redistribution
permission are included only in the local catalogue, never the public edition.
No provider calls, candidate answers or future source outcomes are used.
"""
from pathlib import Path
from collections import Counter, defaultdict
import argparse
import hashlib
import json
import re
import shutil
import sys

import pyarrow as pa
import pyarrow.parquet as pq

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(REPO))
from router_policy_dataset import load_cases, verify
from router_policy_dataset.messages import (MESSAGE_TYPE, MESSAGE_PROJECTION_VERSION,
    build_case_messages, normalize_messages, worker_request, native_messages)
from repartition_public import anchors as parent_anchors
from source_stats import write_statistics

PARENT='2026.11.28.1'
VERSION='2026.12.01'
SEED='native-conversation-groups-v1'
RANK={'development':0,'probe_support':1,'locked_test':2}
ISSUE=re.compile(r'([A-Za-z0-9_.-]+__[A-Za-z0-9_.-]+-\d+)')
EXTRA_FIELDS=[
    pa.field('messages',MESSAGE_TYPE),pa.field('message_mode',pa.string()),
    pa.field('messages_sha256',pa.string()),pa.field('message_count',pa.int32()),
    pa.field('tool_call_count',pa.int32()),pa.field('tool_result_count',pa.int32()),
    pa.field('execution_qualification',pa.string()),pa.field('native_execution_eligible',pa.bool_()),
    pa.field('native_execution_reason',pa.string()),pa.field('native_request_sha256',pa.string()),
    pa.field('grader_ready',pa.bool_()),pa.field('evaluation_eligible',pa.bool_()),
    pa.field('case_track',pa.string()),pa.field('lineage_anchors',pa.list_(pa.string())),
    pa.field('conversation_provenance_json',pa.string()),pa.field('tool_registry_verified',pa.bool_()),
]


def enc(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)


def sha(value):
    return hashlib.sha256(value if isinstance(value,bytes) else value.encode()).hexdigest()


def filehash(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):
            digest.update(block)
    return digest.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n')


def native_aliases(row):
    result=list(row.get('lineage_anchors') or [])
    if row.get('split_component_id'):
        result.append('inherited-component/'+row['split_component_id'])
    result.extend('parent-'+kind+'/'+str(value) for kind,value in parent_anchors(row))
    task=row.get('source_task_id') or ''
    match=ISSUE.search(task)
    if match:
        result.append('swe-issue/'+match[1].casefold())
    if row['source'].startswith('tau2_') and '/' in task:
        result.append('tau2-task/'+task)
    if row['source'].startswith(('terminal_bench_','public_terminal_')):
        # A concrete upstream task name is safe; generic numeric IDs are not.
        if task and not task.isdecimal():
            result.append('terminal-task/'+task)
    if row.get('messages_sha256') and row.get('message_count',0)>1:
        result.append('exact-native-message-input/'+row['messages_sha256'])
    return sorted(set(result))


def assign_groups(rows, archive_edges=()):
    """Union parent components and cross-source native task/prefix identities."""
    parents=list(range(len(rows)))
    def find(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]];i=parents[i]
        return i
    seen={}
    for i,row in enumerate(rows):
        for key in native_aliases(row):
            if key in seen:
                a,b=find(i),find(seen[key])
                if a!=b:parents[a]=b
            else:seen[key]=i
    # Unselected runs can bridge selected tasks. Include their relationships,
    # without treating additional runs as extra evaluation cases.
    for edge in archive_edges:
        i=len(parents);parents.append(i)
        keys=set(edge['lineage_anchors'])|{edge['native_task_identity']}
        for key in keys:
            if key in seen:
                a,b=find(i),find(seen[key])
                if a!=b:parents[a]=b
            else:seen[key]=i
    groups=defaultdict(list)
    for i,row in enumerate(rows):groups[find(i)].append(row)
    all_aliases=defaultdict(set)
    for alias,index in seen.items():all_aliases[find(index)].add(alias)
    assigned={};moved=0;alias_map={}
    for root,alias_set in all_aliases.items():
        group=groups[root]
        aliases=sorted(alias_set)
        component='conversation-component/'+sha(enc(aliases))
        inherited=[r['evaluation_split'] for r in group if r.get('case_track')!='raw_trace']
        if inherited:
            split=max(inherited,key=RANK.get)
        else:
            bucket=int(sha(SEED+'\n'+component)[:8],16)%100
            split='development' if bucket<50 else 'probe_support' if bucket<70 else 'locked_test'
        for row in group:
            moved+=bool(row.get('evaluation_split') and row['evaluation_split']!=split)
            assigned[row['example_id']]=dict(evaluation_split=split,split_component_id=component)
        for alias in aliases:alias_map[alias]=dict(evaluation_split=split,split_component_id=component)
    return assigned,alias_map,dict(components=len(groups),parent_cases_promoted=moved)


def message_fields(row,*,source_messages=None):
    if source_messages is None:
        built=build_case_messages(row)
    else:
        built=dict(messages=normalize_messages(source_messages),message_mode='native_continuation',
            execution_qualification='ungraded_observed_trace',native_execution_eligible=True,
            native_execution_reason='structurally_reconstructed_source_prefix')
    row.update(built)
    messages=row['messages']
    row.update(messages_sha256=sha(enc(messages)),message_count=len(messages),
        tool_call_count=sum(len(m['tool_calls']) for m in messages),
        tool_result_count=sum(m['role']=='tool' for m in messages))
    request=worker_request(row)
    row['native_execution_eligible']=request['request_eligible']
    row['native_execution_reason']=request['native_execution_reason']
    row['native_request_sha256']=sha(enc({k:request.get(k) for k in
        ('messages','tools','active_benchmark_instructions','execution_mode')})) if request['request_eligible'] else None
    return row


def cap_duplicate_swe_questions(rows):
    """Different issue IDs can contain the exact same original problem statement."""
    counts=Counter();kept=[];held=[]
    for row in rows:
        keys=[a for a in row.get('lineage_anchors',[]) if a.startswith('initial-user-sha256/')]
        is_swe=row['source'] in ('swegym_openhands','cmu_swebench','replay_gap')
        if is_swe and keys and any(counts[k]>=3 for k in keys):
            held.append(dict(example_id=row['example_id'],native_task_identity=row['native_task_identity'],
                             reason='exact_original_swe_question_cap_across_distinct_issue_ids'))
            continue
        kept.append(row)
        if is_swe:
            counts.update(keys)
    return kept,held


def trace_row(raw,schema):
    row={field.name:None for field in schema}
    # Provider/debug metadata is provenance, never part of the router input.
    safe_messages=[{k:v for k,v in m.items() if k in
        ('role','content','tool_calls','tool_call_id','name','source_message_index')}
        for m in raw['source_messages']]
    visible=dict(state=dict(messages=safe_messages),
        question=dict(kind='model_effort_ranking',candidate_configs='supplied_at_invocation'),
        tool_registry=raw['source_tools'],menu_status=raw['menu_status'])
    legacy='Observed pre-call source conversation. No continuation grader is qualified.\n'+enc(visible)
    family=('coding' if raw['source'] in ('cmu_swebench','swegym_openhands','replay_gap') else
            'math_logic' if raw['source']=='cmu_mathhay' else
            'grounded_qa_retrieval' if raw['source']=='cmu_search' else
            'office_enterprise' if raw['source']=='cmu_tau2bench' else
            'terminal_operations' if raw['source']=='cmu_terminalbench' else 'tools_workflows')
    row.update(dataset_version=VERSION,example_id=raw['example_id'],source=raw['source'],source_url='',
        source_license='unresolved_external_trajectory_rights',source_task_id=raw['source_task_id'],
        task_group_id=raw['task_group_id'],native_task_identity=raw['native_task_identity'],
        evaluation_split=None,source_split='original_source_trace',task_family=family,
        phase=raw['phase'],phase_provenance=raw['phase_provenance'],
        worker_protocol='native-messages-v1-ungraded-continuation',
        router_input_json=enc(visible),prepared_worker_prompt=legacy,worker_prompt_sha256=sha(legacy),
        grader_spec_json=enc(dict(kind='unqualified_observed_trace_continuation',status='not_ready',
            reason='Observed next action and source run rewards are not step-correctness ground truth.')),
        grader_spec_original_sha256=None,source_provenance_json=enc(raw['source_provenance']),
        annotation_disposition='not_annotated_native_trace',annotation_method=None,
        annotations_json=None,annotation_source_payload_json=None,annotation_source_payload_sha256=None,
        routing_views_json=None,grader_requires_external_assets=False,
        grader_ready=False,evaluation_eligible=False,case_track='raw_trace',
        lineage_anchors=raw['lineage_anchors'],tool_registry_verified=False,
        conversation_provenance_json=enc(dict(source_origin=raw['source_origin'],
            source_prefix_end_exclusive=raw['source_prefix_end_exclusive'],
            source_prefix_sha256=raw['source_prefix_sha256'],
            trajectory_id=raw['trajectory_id'],next_assistant_response_excluded=True,
            source_menu_scope=raw['menu_status'],publication_status='local_only_license_review_required')))
    return message_fields(row,source_messages=raw['source_messages'])


def write_shards(out,track,rows,schema):
    """Small source shards bound memory and keep each case fully self-contained."""
    counts=Counter()
    by_source=defaultdict(list)
    for row in rows:by_source[row['source']].append(row)
    for source,values in sorted(by_source.items()):
        values.sort(key=lambda r:r['example_id'])
        for start in range(0,len(values),250):
            path=out/track/(source+'-'+str(start//250).zfill(4)+'.parquet')
            path.parent.mkdir(parents=True,exist_ok=True)
            pq.write_table(pa.Table.from_pylist(values[start:start+250],schema=schema),path,compression='zstd')
        counts[source]+=len(values)
    return dict(counts)


def conversation_stats(rows):
    by=defaultdict(Counter)
    for row in rows:
        c=by[row['source']];c['cases']+=1;c[row['message_mode']]+=1
        c['multiple_messages']+=row['message_count']>1
        c['with_tool_results']+=row['tool_result_count']>0
        c['with_tool_calls']+=row['tool_call_count']>0
        c['request_structurally_eligible']+=row['native_execution_eligible']
        c['native_grader_qualified']+=row['execution_qualification']=='qualified_native_messages'
        c['legacy_grader_ready']+=row['grader_ready']
    return {k:dict(v) for k,v in sorted(by.items())}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,default=REPO)
    parser.add_argument('--traces',type=Path,help='Capped source-only checkpoints.jsonl; optional for public-only rebuild')
    parser.add_argument('--archive-lineages',type=Path,help='All-trajectory-prefixes.parquet, to union unselected run aliases')
    parser.add_argument('--local-out',type=Path,help='Self-contained full catalogue and local-only trace shards')
    args=parser.parse_args();repo=args.repo
    old=repo/'data/releases'/PARENT;out=repo/'data/releases'/VERSION
    if out.exists():raise ValueError('Immutable edition exists; select a new version, never overwrite')
    verify(repo,PARENT)
    tracks={t:load_cases(repo,PARENT,t).to_pylist() for t in ('main','auxiliary','matched')}
    base_schema=load_cases(repo,PARENT,'main').schema
    schema=pa.schema(list(base_schema)+EXTRA_FIELDS)
    parent_rows=tracks['main']+tracks['auxiliary'];byid={}
    for track in ('main','auxiliary'):
        for row in tracks[track]:
            row.update(dataset_version=VERSION,case_track=track,grader_ready=True,evaluation_eligible=True,
                lineage_anchors=[],tool_registry_verified=False,
                conversation_provenance_json=enc(dict(parent_version=PARENT,source='unchanged_safe_router_input',
                    legacy_worker_protocol=row['worker_protocol'],legacy_worker_prompt_sha256=row['worker_prompt_sha256'],
                    legacy_grades_and_views_protocol_scoped=True)))
            message_fields(row);byid[row['example_id']]=row
    raw_rows=[];conversion_holds=[];cap_holds=[];trace_identity_aliases={}
    parent_task_counts=Counter(a for r in parent_rows for a in native_aliases(r)
                               if a.startswith(('swe-issue/','tau2-task/','terminal-task/','mathhay-task/')))
    raw_task_counts=Counter()
    if args.traces:
        for number,line in enumerate(args.traces.open()):
            raw=json.loads(line)
            trace_identity_aliases[raw['native_task_identity']]=raw['lineage_anchors']
            shared=[a for a in raw['lineage_anchors'] if a in parent_task_counts]
            allowance=min([3-parent_task_counts[a] for a in shared]+[3])
            if raw_task_counts[raw['native_task_identity']]>=max(0,allowance):
                cap_holds.append(dict(example_id=raw['example_id'],native_task_identity=raw['native_task_identity'],
                                      reason='three_case_cap_including_parent_variants'))
                continue
            try:
                row=trace_row(raw,schema)
            except (TypeError,ValueError,KeyError) as error:
                conversion_holds.append(dict(example_id=raw['example_id'],reason=str(error)))
                continue
            raw_task_counts[raw['native_task_identity']]+=1
            raw_rows.append(row)
    combined=parent_rows+raw_rows
    archive_edges=[]
    if args.traces:
        archive=args.archive_lineages or args.traces.parent/'all-trajectory-prefixes.parquet'
        if not archive.exists():raise ValueError('Full raw-trajectory lineage archive is required for leakage-free integration')
        for batch in pq.ParquetFile(archive).iter_batches(columns=['native_task_identity','lineage_anchors_json'],batch_size=512):
            for item in batch.to_pylist():
                archive_edges.append(dict(native_task_identity=item['native_task_identity'],
                    lineage_anchors=json.loads(item['lineage_anchors_json'])))
    assigned,alias_map,split_audit=assign_groups(combined,archive_edges)
    for row in combined:
        row.update(assigned[row['example_id']])
    # Keep the all-run lineage graph fixed while selecting fewer duplicate goals.
    raw_rows,question_cap_holds=cap_duplicate_swe_questions(raw_rows)
    combined=parent_rows+raw_rows
    tracks['matched']=[byid[r['example_id']] for r in tracks['matched']]
    # Validate every inherited component/task/worker input and cross-source alias.
    observed=defaultdict(set)
    for row in combined:
        for anchor in native_aliases(row):observed[anchor].add(row['evaluation_split'])
    assert all(len(v)==1 for v in observed.values())
    for edge in archive_edges:
        matches={enc(alias_map[a]) for a in [edge['native_task_identity']]+edge['lineage_anchors'] if a in alias_map}
        assert len(matches)==1, 'Unselected source trajectory crosses final split components'
    assert max(raw_task_counts.values(),default=0)<=3
    out.mkdir(parents=True)
    source_rules={r['source']:r for r in read(old/'sources.json')}
    for track,values in tracks.items():write_shards(out,track,values,schema)
    for name in ('sources.json','all-panel-dispositions.parquet','expansion-audit.json'):
        shutil.copy2(old/name,out/name)
    dispositions=pq.read_table(out/'all-panel-dispositions.parquet').to_pylist()
    for value in dispositions:
        if value.get('example_id') in assigned:
            value['evaluation_split']=assigned[value['example_id']]['evaluation_split']
    pq.write_table(pa.Table.from_pylist(dispositions),out/'all-panel-dispositions.parquet',compression='zstd')
    write_statistics(out,tracks,source_rules)
    pq.write_table(pa.Table.from_pylist([dict(example_id=eid,**value) for eid,value in sorted(assigned.items())
                                     if eid in byid]),out/'split-assignments.parquet',compression='zstd')
    summary=read(old/'summary.json')
    summary.update(dataset_version=VERSION,edition='typed native-message storage; protocol-scoped legacy grades retained',
        public_splits=dict(Counter(r['evaluation_split'] for r in parent_rows)),
        public_matched_splits=dict(Counter(r['evaluation_split'] for r in tracks['matched'])),
        typed_message_cases=len(parent_rows),public_native_execution_qualified=0,
        conversation_stats=conversation_stats(parent_rows),response_generation=False)
    write(out/'summary.json',summary)
    write(out/'schema.json',dict(message_projection_version=MESSAGE_PROJECTION_VERSION,
        fields=[dict(name=f.name,type=str(f.type)) for f in schema],
        native_scoring_gate='execution_qualification=qualified_native_messages AND grader_ready=true; structural eligibility alone is insufficient',
        compatibility='Legacy prepared_worker_prompt, worker_protocol, grader and frozen views retain their original scope.'))
    audit=dict(parent_version=PARENT,new_version=VERSION,public_cases=len(parent_rows),
        local_trace_checkpoint_cases=len(raw_rows),local_selected_task_groups=len({r['native_task_identity'] for r in raw_rows}),
        trace_conversion_holds=conversion_holds,trace_cap_holds=cap_holds,
        exact_swe_question_cap_holds=question_cap_holds,
        split_audit=split_audit,cross_split_known_relationships=0,
        archive_lineage_records_unioned=len(archive_edges),cross_split_archive_aliases=0,
        prior_test_never_demoted=True,all_cases_have_typed_messages=True,
        public_raw_trajectory_additions=0,public_raw_trajectory_hold='External trajectory licenses remain unverified.',
        native_execution_scoring_not_qualified_by_format_conversion=True,
        legacy_inputs_grader_references_and_views_preserved=True,response_generation=False,
        limits=['No guarantee against public pretraining or unrecognized semantic near-duplicates.',
                'New split memberships require fresh training/retrieval indexes; inherited exposure is not erased.'])
    write(out/'conversation-audit.json',audit)
    if args.local_out:
        local=args.local_out
        if local.exists():raise ValueError('Local output exists; choose a new immutable path')
        local.mkdir(parents=True)
        # Same row/schema and loader across both kinds; no runner key joins needed.
        for track in ('main','auxiliary'):
            write_shards(local,track,tracks[track],schema)
        write_shards(local,'raw_trace',raw_rows,schema)
        write(local/'conversation-audit.json',audit)
        task_map=dict(alias_map)
        for identity,aliases in trace_identity_aliases.items():
            matches=[alias_map[a] for a in aliases if a in alias_map]
            if matches:
                assert all(v==matches[0] for v in matches)
                task_map[identity]=matches[0]
        for row in raw_rows:
            task_map[row['native_task_identity']]=dict(evaluation_split=row['evaluation_split'],
                split_component_id=row['split_component_id'])
        write(local/'trace-task-split-map.json',task_map)
        write(local/'manifest.json',dict(dataset_version=VERSION,status='local_only_extended_catalogue',
            active_parent_cases=len(parent_rows),ungraded_trace_cases=len(raw_rows),
            files_sha256={str(f.relative_to(local)):filehash(f) for f in sorted(local.rglob('*')) if f.is_file()},
            response_generation=False))
    write(out/'manifest.json',dict(dataset_version=VERSION,parent_release=PARENT,
        parent_release_manifest_sha256=filehash(old/'manifest.json'),
        projection_code_sha256=filehash(repo/'router_policy_dataset/messages.py'),
        conversion_code_sha256=filehash(__file__),
        raw_trace_selection_sha256=filehash(args.traces) if args.traces else None,
        files_sha256={str(f.relative_to(out)):filehash(f) for f in sorted(out.rglob('*')) if f.is_file()}))
    print(enc(audit))


if __name__=='__main__':main()
