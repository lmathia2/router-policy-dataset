"""Reconstruct causal native-message checkpoints from every downloaded agent trace.

No worker/judge calls. Outcome fields are never read by conversion/selection.
All trajectories receive an inventory row and, where possible, an archived
pre-call prefix. The evaluation selection has at most three prefixes per native
task across all runs and known cross-source issue aliases.
"""
from pathlib import Path
from collections import Counter, defaultdict
from copy import deepcopy
import argparse
import gzip
import hashlib
import json
import re
import sqlite3
import time

import pyarrow as pa
import pyarrow.parquet as pq

HERE=Path(__file__).resolve().parent
WORK=ROOT=EXTERNAL=RAW=SWE_NATIVE=None


def configure_sources(*,external_root,raw_root,project_root,work_root=None):
    """Set explicit read-only input roots; IDs use project-relative locations.

    To reproduce the released native IDs, keep the raw sources at
    ``PROJECT/work/benchmark_v6/raw`` and pass PROJECT as project_root. The
    external_root can live anywhere: its source identities are relative to it.
    """
    global WORK,ROOT,EXTERNAL,RAW,SWE_NATIVE
    ROOT=Path(project_root).resolve()
    EXTERNAL=Path(external_root).resolve()
    RAW=Path(raw_root).resolve()
    WORK=Path(work_root).resolve() if work_root is not None else RAW.parent
    if not ROOT.is_dir() or not EXTERNAL.is_dir() or not RAW.is_dir():
        raise ValueError('Project, external and raw source roots must exist')
    if not RAW.is_relative_to(ROOT):
        raise ValueError('raw_root must be inside project_root for stable relative identities')
    SWE_NATIVE=RAW/'SWE-Gym__OpenHands-Sampled-Trajectories/data'


def source_relative_path(path):
    if ROOT is None:
        raise ValueError('Call configure_sources before accessing source containers')
    path=Path(path).resolve()
    return str(path.relative_to(EXTERNAL)) if path.is_relative_to(EXTERNAL) else str(path.relative_to(ROOT))


def enc(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)


def digest(value):
    return hashlib.sha256(value if isinstance(value,bytes) else enc(value).encode()).hexdigest()


def filehash(path):
    value=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):
            value.update(chunk)
    return value.hexdigest()


def unpack(value):
    return json.loads(value) if isinstance(value,str) else value


def text_content(message):
    value=message.get('content')
    if isinstance(value,str):return value
    if isinstance(value,list):return '\n'.join(str(p.get('text','')) for p in value if isinstance(p,dict))
    return ''


def name_of_call(call):
    if isinstance(call.get('function'),dict):return call['function'].get('name')
    return call.get('name')


def scan_prefixes(messages,*,already_pre_call=False):
    """Return safe prefix positions; retain earlier valid positions if later logs break."""
    if not isinstance(messages,list) or not messages:return [],'missing_or_empty_messages',{}
    pending={};seen=set();positions=[];tool_results=0;tool_calls=0;error=None
    for index,message in enumerate(messages):
        if not isinstance(message,dict) or message.get('role') not in ('system','developer','user','assistant','tool'):
            error='unsupported_message_role_or_type';break
        role=message['role']
        if pending and role!='tool':
            error='turn_before_all_tool_results';break
        if role=='assistant':
            if not pending and any(m.get('role')=='user' for m in messages[:index]):
                positions.append(index)
            calls=message.get('tool_calls') or []
            if not isinstance(calls,list):error='malformed_tool_calls';break
            if message.get('function_call') and not calls:
                error='legacy_function_call_without_native_link';break
            for call in calls:
                if not isinstance(call,dict):error='malformed_tool_call';break
                ident=call.get('id');name=name_of_call(call)
                if not isinstance(ident,str) or not ident or ident in seen or not isinstance(name,str) or not name:
                    error='missing_or_duplicate_tool_call_identity';break
                pending[ident]=name;seen.add(ident);tool_calls+=1
            if error:break
        elif role=='tool':
            ident=message.get('tool_call_id')
            if ident not in pending:
                error='unpaired_or_duplicate_tool_result';break
            if message.get('name') is not None and message.get('name')!=pending[ident]:
                error='tool_call_result_name_mismatch';break
            if not isinstance(message.get('content'),(str,list)):
                error='tool_result_content_missing';break
            pending.pop(ident);tool_results+=1
    else:
        if already_pre_call and not pending:
            positions.append(len(messages))
        if pending:error='dangling_tool_calls_at_trace_end'
    return sorted(set(p for p in positions if p>0)),error,dict(tool_calls=tool_calls,tool_results=tool_results,
                system_messages=sum(m.get('role')=='system' for m in messages if isinstance(m,dict)),
                user_messages=sum(m.get('role')=='user' for m in messages if isinstance(m,dict)))


def selected_positions(positions):
    return [positions[i] for i in sorted({0,len(positions)//2,len(positions)-1})] if positions else []


def issue_id(value):
    value=str(value or '')
    match=re.search(r'([A-Za-z0-9_.-]+)__([A-Za-z0-9_.-]+)-(\d+)',value)
    return match.group(0).casefold() if match else None


def task_identity(source,row,path):
    """Native namespaces prevent numeric task IDs colliding across domains."""
    task=str(row.get('instance_id') or row.get('task_id') or row.get('id') or '')
    benchmark=str(row.get('benchmark') or '')
    domain=str(row.get('domain') or '')
    issue=issue_id(task)
    anchors=[]
    if issue:
        group='swe-issue/'+issue;anchors.append(group)
    elif source=='replay_gap':
        group='swe-issue/'+task.casefold();anchors.append(group)
    elif source=='finding_the_right_fit':
        group='finding/'+benchmark.casefold()+'/'+task
        anchors.append(group)
        if 'terminal' in benchmark.casefold():anchors.append('terminal-task/'+task)
    elif source=='twinrouterbench':
        group='twin/'+benchmark.casefold()+'/'+task;anchors.append(group)
    elif source=='swegym_openhands':
        group='swe-issue/'+task.casefold();anchors.append(group)
    else:
        group=source+'/'+domain+'/'+task;anchors.append(group)
        if source=='cmu_terminalbench':anchors.append('terminal-task/'+task)
        if source=='cmu_tau2bench':anchors.append('tau2-task/'+domain+'/'+task)
        if source=='cmu_mathhay':anchors.append('mathhay-task/'+task)
    return task,group,sorted(set(anchors))


def source_files():
    if EXTERNAL is None:
        raise ValueError('Call configure_sources before reading raw sources')
    files=[]
    for path in sorted((EXTERNAL/'agent_trajectories').glob('*.jsonl')):
        files.append(('cmu_'+path.stem,path,'jsonl'))
    for path in sorted(SWE_NATIVE.glob('*.parquet')):files.append(('swegym_openhands',path,'parquet'))
    path=EXTERNAL/'twinrouterbench/data/train.parquet'
    if path.exists():files.append(('twinrouterbench',path,'parquet'))
    for path in sorted((EXTERNAL/'replay_gap').glob('*.jsonl.gz')):
        if path.name!='rollouts_index.jsonl.gz':files.append(('replay_gap',path,'gzip'))
    for path in sorted((EXTERNAL/'finding_the_right_fit/viewer').rglob('*.parquet')):
        files.append(('finding_the_right_fit',path,'parquet'))
    return files


def raw_inventory(handled):
    """Inventory downloaded source containers; task specs are not agent traces."""
    records=[]
    handled={p.resolve() for _,p,_ in handled}
    for base in (RAW,EXTERNAL):
        for path in sorted(base.rglob('*')):
            if not path.is_file() or path.suffix not in ('.parquet','.jsonl','.gz'):continue
            if path.resolve() in handled:kind='handled_native_trace_or_pre_call_context'
            elif path.parent.name=='agent_trajectories' and path.suffix=='.parquet':kind='duplicate_parquet_of_handled_jsonl'
            elif path.suffix=='.parquet':
                try:
                    names=pq.read_schema(path).names
                    kind='additional_messages_container_review_required' if 'messages' in names else 'non_trace_dataset_no_messages_column'
                except Exception:kind='unreadable_container'
            else:kind='task_documents_or_benchmark_data_not_assumed_agent_traces'
            records.append(dict(path=str(path),bytes=path.stat().st_size,classification=kind))
    return records


def rows(source,path,kind):
    if kind in ('jsonl','gzip'):
        opener=gzip.open if kind=='gzip' else open
        with opener(path,'rt',encoding='utf8') as stream:
            for index,line in enumerate(stream):
                if line.strip():yield index,json.loads(line)
        return
    names=pq.read_schema(path).names
    # Intentionally do not read final scores, patches, tier labels or rewards.
    wanted={'messages','tools','functions','instance_id','task_id','id','benchmark','domain','run_id',
            'source_model','pass','harness','model_id','trajectory_available','step_index','total_steps'}
    index=0
    for batch in pq.ParquetFile(path).iter_batches(columns=[n for n in names if n in wanted],batch_size=16):
        for row in batch.to_pylist():yield index,row;index+=1


def menus(source,row):
    if source=='swegym_openhands':return row.get('tools'),'publisher_record_registry_dynamic_availability_unverified'
    if source=='twinrouterbench':
        value=unpack(row.get('functions'))
        return value,'provided_unverified' if value else 'missing'
    value=row.get('tool_registry')
    return value,'reconstructed_unverified' if value else 'missing'


def metadata_references():
    values={}
    for name,path in [('swegym',WORK/'public-swegym-traces-v1/source-receipt.json'),
                      ('external_trace_processing',EXTERNAL/'agent_trajectories/README.md'),
                      ('replay_gap',EXTERNAL/'replay_gap/README.md'),
                      ('finding_the_right_fit',EXTERNAL/'finding_the_right_fit/README.md'),
                      ('twinrouterbench',EXTERNAL/'twinrouterbench/manifest.json')]:
        if path.exists():values[name]=dict(path=str(path),sha256=filehash(path))
    return values


ARCHIVE_SCHEMA=pa.schema([(name,pa.string()) for name in (
    'trajectory_id','source','source_task_id','native_task_identity','task_group_id',
    'lineage_anchors_json','source_messages_json','source_tools_json','menu_status',
    'source_prefix_sha256','source_provenance_json')]+[('source_prefix_end_exclusive',pa.int64())])


def build(out):
    out=Path(out)
    if out.exists():raise ValueError('Output exists; use a new directory to preserve reconstruction artifacts')
    out.mkdir(parents=True)
    started=time.time();files=source_files();catalog=raw_inventory(files)
    (out/'raw-container-inventory.json').write_text(json.dumps(catalog,indent=2)+'\n')
    unhandled=[r for r in catalog if r['classification']=='additional_messages_container_review_required']
    if unhandled:raise ValueError('Additional messages sources must be classified before conversion: '+str(unhandled[:5]))
    db=sqlite3.connect(out/'selection.sqlite')
    db.execute('CREATE TABLE selected(task TEXT PRIMARY KEY,selection_key TEXT,row_json TEXT)')
    inventory=[];archive_buffer=[];stats=defaultdict(Counter);failure=Counter();source_digests={}
    archive=pq.ParquetWriter(out/'all-trajectory-prefixes.parquet',ARCHIVE_SCHEMA,compression='zstd')
    try:
        for source,path,kind in files:
            file_sha=filehash(path);source_digests[str(path)]=file_sha
            for number,row in rows(source,path,kind):
                stats[source]['raw_records']+=1
                task,group,anchors=task_identity(source,row,path)
                source_id=str(row.get('id') or row.get('run_id') or row.get('model_id') or '')
                relative_path=source_relative_path(path)
                identity=dict(source=source,source_task=task,domain=row.get('domain'),run_id=row.get('run_id'),
                              source_id=source_id,source_model=row.get('source_model'),pass_index=row.get('pass'),
                              harness=row.get('harness'),source_file=relative_path,source_row=number)
                trajectory='trajectory/'+digest(identity)
                messages=unpack(row.get('messages'));tools,menu=menus(source,row)
                provenance=dict(source_file=path.name,source_relative_path=source_relative_path(path),
                    source_row=number,source_file_sha256=file_sha,trajectory_identity_sha256=digest(identity),
                    source_record_id=source_id,selection_uses_outcomes=False,source_original_tool_menu_verified=source=='swegym_openhands',
                    original_tool_menu_scope=menu,source_message_origin='downloaded_native_message_list')
                if source=='cmu_mathhay':
                    trace=row.get('trace_meta',{}).get('trace',{})
                    steps=trace.get('steps',[]) if isinstance(trace,dict) else []
                    native_steps=Counter(s.get('message_type') for s in steps if isinstance(s,dict))
                    top_calls=sum(len(m.get('tool_calls') or []) for m in messages or [] if isinstance(m,dict))
                    provenance['mathhay_native_step_counts']=dict(native_steps)
                    provenance['mathhay_top_level_tool_calls']=top_calls
                    provenance['mathhay_top_level_covers_recorded_tool_calls']=top_calls==native_steps['tool_call']
                    stats[source]['records_with_step_message_tool_call_count_agreement']+=top_calls==native_steps['tool_call']
                    if top_calls!=native_steps['tool_call']:
                        stats[source]['step_message_disagreement_quarantined']+=1
                        positions=[];error='mathhay_tool_steps_missing_from_native_messages';details={}
                    else:positions,error,details=scan_prefixes(messages)
                else:positions,error,details=scan_prefixes(messages,already_pre_call=source=='twinrouterbench')
                available=row.get('trajectory_available') is not False
                if not available:positions=[];error='source_trajectory_unavailable'
                if error:failure[source+':'+error]+=1
                valid=bool(positions)
                stats[source]['records_with_safe_prefix']+=valid
                stats[source]['records_with_tool_results']+=bool(details.get('tool_results'))
                stats[source]['native_pre_call_boundaries']+=len(positions)
                initial_user=next((text_content(m) for m in messages or [] if isinstance(m,dict) and m.get('role')=='user'),'')
                provenance['initial_user_text_sha256']=hashlib.sha256(initial_user.encode()).hexdigest() if initial_user else None
                anchors=sorted(set(anchors+(['initial-user-sha256/'+provenance['initial_user_text_sha256']] if len(initial_user.strip())>=160 else [])))
                rec=dict(trajectory_id=trajectory,source=source,source_task_id=task,native_task_identity=group,
                    task_group_id='trace-task/'+digest(group),lineage_anchors=anchors,source_messages=messages,
                    source_tools=tools,menu_status=menu,source_provenance=provenance,
                    positions=positions,parser_stop=error,source_origin='observed_trace')
                inventory.append(dict(trajectory_id=trajectory,source=source,source_task_id=task,
                    native_task_identity=group,task_group_id=rec['task_group_id'],source_file=path.name,
                    source_relative_path=provenance['source_relative_path'],source_row=number,
                    source_file_sha256=file_sha,message_count=len(messages) if isinstance(messages,list) else 0,
                    tool_call_count=details.get('tool_calls',0),tool_result_count=details.get('tool_results',0),
                    valid_prefix_count=len(positions),parser_stop=error,selected_trajectory=False,
                    messages_sha256=digest(messages),initial_user_text_sha256=provenance['initial_user_text_sha256']))
                if valid:
                    end=positions[-1];prefix=messages[:end]
                    archive_buffer.append(dict(trajectory_id=trajectory,source=source,source_task_id=task,
                        native_task_identity=group,task_group_id=rec['task_group_id'],lineage_anchors_json=enc(anchors),
                        source_messages_json=enc(prefix),source_tools_json=enc(tools),menu_status=menu,
                        source_prefix_sha256=digest(prefix),source_provenance_json=enc(provenance),source_prefix_end_exclusive=end))
                    if len(archive_buffer)>=32:
                        archive.write_table(pa.Table.from_pylist(archive_buffer,schema=ARCHIVE_SCHEMA));archive_buffer=[]
                # Choose a run before considering whether its history has a usable checkpoint.
                # Native source task IDs and stable run metadata select; no message/answer hashes rank runs.
                if not available:
                    continue
                priority={'swegym_openhands':0,'replay_gap':1,'twinrouterbench':2}.get(source,3)
                selection_key=str(priority)+'/'+digest(identity)
                current=db.execute('SELECT selection_key FROM selected WHERE task=?',(group,)).fetchone()
                if current is None or selection_key<current[0]:
                    db.execute('INSERT OR REPLACE INTO selected VALUES(?,?,?)',(group,selection_key,enc(rec)))
            db.commit()
            print(enc(dict(event='source_file_complete',source=source,file=path.name,statistics=dict(stats[source]))),flush=True)
        if archive_buffer:archive.write_table(pa.Table.from_pylist(archive_buffer,schema=ARCHIVE_SCHEMA))
    finally:archive.close()
    selected_ids=set();selected_stats=defaultdict(Counter);case_count=0;group_count=0
    with (out/'checkpoints.jsonl').open('w') as stream:
        for group,record_json in db.execute('SELECT task,row_json FROM selected ORDER BY task'):
            raw=json.loads(record_json);selected_ids.add(raw['trajectory_id']);group_count+=1
            positions=selected_positions(raw['positions'])
            selected_stats[raw['source']]['selected_native_tasks']+=1
            selected_stats[raw['source']]['selected_native_tasks_without_safe_prefix']+=not bool(positions)
            for band,end in enumerate(positions):
                messages=raw['source_messages'][:end]
                assert scan_prefixes(messages,already_pre_call=True)[0] and end<=len(raw['source_messages'])
                selected_stats[raw['source']]['selected_checkpoints']+=1;case_count+=1
                prefix_sha=digest(messages)
                record={k:raw[k] for k in ('source','source_task_id','native_task_identity','task_group_id',
                    'lineage_anchors','source_tools','menu_status','source_origin')}
                record.update(example_id='native-trace/'+digest(dict(task=group,trajectory=raw['trajectory_id'],prefix=end))[:32],
                    trajectory_id=raw['trajectory_id'],source_messages=messages,
                    source_prefix_end_exclusive=end,source_prefix_sha256=prefix_sha,
                    source_provenance=dict(raw['source_provenance'],
                        source_message_indices=list(range(end)),next_assistant_response_excluded=True,
                        future_outcomes_and_evaluator_metadata_excluded=True,
                        selected_run_policy='native task/source priority then immutable run metadata hash; no outcomes or assistant content used to rank runs',
                        checkpoint_sampling='first/middle/last structurally valid pre-assistant boundary',
                        progress_band=('early','middle','late')[band] if len(positions)==3 else 'unspecified',
                        source_trace_parser_stop_after_prefix=raw['parser_stop']),
                    phase='unknown',phase_provenance='original_caller_phase_unrecorded; chronology bands are not phase labels',
                    grader_status='unqualified_raw_trace',worker_request=None,model_response_generation=False)
                assert set(record).isdisjoint({'reward','eval_details','ground_truth','next_assistant','target_tier'})
                stream.write(enc(record)+'\n')
    db.close()
    for record in inventory:record['selected_trajectory']=record['trajectory_id'] in selected_ids
    pq.write_table(pa.Table.from_pylist(inventory),out/'trajectory-inventory.parquet',compression='zstd')
    identity_counts=Counter()
    with (out/'checkpoints.jsonl').open() as stream:
        for line in stream:
            identity_counts[json.loads(line)['native_task_identity']]+=1
    assert not identity_counts or max(identity_counts.values())<=3
    summary=dict(status='source_prefixes_reconstructed_not_graded_or_published',
        raw_records=len(inventory),raw_records_with_safe_prefix=sum(r['valid_prefix_count']>0 for r in inventory),
        selected_checkpoints=case_count,selected_native_task_groups=group_count,
        selected_native_tasks_with_checkpoints=len(identity_counts),maximum_cases_per_native_task=max(identity_counts.values(),default=0),
        by_source={k:dict(v,**selected_stats[k]) for k,v in stats.items()},parser_stop_counts=dict(failure),
        additional_messages_sources_unhandled=len(unhandled),raw_container_classifications=dict(Counter(v['classification'] for v in catalog)),
        source_file_sha256=source_digests,source_metadata_references=metadata_references(),
        source_code_sha256=filehash(__file__),runtime_seconds=time.time()-started,
        provider_calls=0,response_generation=False,source_original_system_prompts_preserved=True,
        source_tool_results_and_call_ids_preserved=True,grading_observed_next_action_as_ground_truth=False,
        original_caller_phases_not_inferred_from_outcomes=True,
        full_archive_scope='Latest valid pre-call prefix for every available trajectory; complete source files remain pinned separately',
        local_only_redistribution_review_required=True,
        split_assignment_scope='Deferred to parent-component union in integration; no source-derived split guessed here',
        files_sha256={p.name:filehash(p) for p in out.iterdir() if p.is_file() and p.name!='selection.sqlite'})
    (out/'audit.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(enc(summary),flush=True)
    return summary


def self_test():
    base=[dict(role='system',content='policy'),dict(role='user',content='goal'),
          dict(role='assistant',tool_calls=[dict(id='a',function=dict(name='shell',arguments='{"x":1}')),
                                           dict(id='b',name='read',arguments='{}')]),
          dict(role='tool',tool_call_id='a',name='shell',content='A'),
          dict(role='tool',tool_call_id='b',name='read',content='B'),
          dict(role='assistant',content='FUTURE ANSWER')]
    positions,error,stats=scan_prefixes(base)
    assert positions==[2,5] and error is None and stats['tool_results']==2
    assert 'FUTURE ANSWER' not in enc(base[:positions[-1]])
    bad=deepcopy(base);bad[4]['tool_call_id']='a'
    assert scan_prefixes(bad)[1]=='unpaired_or_duplicate_tool_result'
    bad=deepcopy(base);bad.insert(4,dict(role='assistant',content='premature'))
    assert scan_prefixes(bad)[1]=='turn_before_all_tool_results'
    assert scan_prefixes(base[:2],already_pre_call=True)[0]==[2]
    assert scan_prefixes(base[:4])[1]=='dangling_tool_calls_at_trace_end'
    a=task_identity('cmu_swebench',dict(task_id='django__django-11163'),Path('a'))
    b=task_identity('swegym_openhands',dict(instance_id='django__django-11163'),Path('b'))
    assert a[1]==b[1]
    a=task_identity('cmu_tau2bench',dict(task_id='0',domain='airline'),Path('a'))
    b=task_identity('cmu_tau2bench',dict(task_id='0',domain='retail'),Path('b'))
    assert a[1]!=b[1]
    assert selected_positions(list(range(30)))==[0,15,29]
    print('PASS: native event identity, parallel tool closure, causal boundary, no future answer, cross-source native task namespaces')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--external-root',type=Path,required=True,
                        help='Directory containing agent_trajectories, replay_gap, twinrouterbench and finding_the_right_fit')
    parser.add_argument('--raw-root',type=Path,required=True,
                        help='Downloaded work sources, including SWE-Gym__OpenHands-Sampled-Trajectories')
    parser.add_argument('--project-root',type=Path,required=True,
                        help='Parent project directory used for stable raw-root relative source identities')
    parser.add_argument('--work-root',type=Path,
                        help='Optional directory containing public-swegym-traces-v1/source-receipt.json; defaults to raw-root parent')
    parser.add_argument('--self-test',action='store_true')
    args=parser.parse_args()
    configure_sources(external_root=args.external_root,raw_root=args.raw_root,
                      project_root=args.project_root,work_root=args.work_root)
    if args.self_test:self_test()
    else:build(args.out)
