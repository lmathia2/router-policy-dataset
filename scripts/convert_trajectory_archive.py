"""Stream safe raw-trajectory prefixes into the common typed message format.

This archive is source material, not the selected evaluation subset. It never
generates responses, creates graders, or qualifies native execution semantics.
"""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import hashlib
import json
import sys
import time

import pyarrow as pa
import pyarrow.parquet as pq

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from router_policy_dataset import messages as message_adapter
from router_policy_dataset.messages import (MESSAGE_TYPE, MESSAGE_PROJECTION_VERSION,
    normalize_messages, native_messages, validate_messages, worker_request)
from reconstruct_raw_traces import ARCHIVE_SCHEMA


def enc(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)


def sha(value):
    return hashlib.sha256(value if isinstance(value,bytes) else value.encode()).hexdigest()


def filehash(path):
    value=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):
            value.update(chunk)
    return value.hexdigest()


FIELDS=[
    ('example_id',pa.string()),('dataset_version',pa.string()),('messages',MESSAGE_TYPE),
    ('message_mode',pa.string()),('message_projection_version',pa.string()),
    ('messages_available',pa.bool_()),('tool_registry',pa.string()),
    ('tool_registry_status',pa.string()),('tool_registry_verified',pa.bool_()),
    ('request_eligible',pa.bool_()),('native_execution_eligible',pa.bool_()),
    ('native_execution_reason',pa.string()),('execution_qualification',pa.string()),
    ('grader_ready',pa.bool_()),('evaluation_eligible',pa.bool_()),
    ('eligible_for_scored_evaluation',pa.bool_()),('evaluation_split',pa.string()),
    ('split_component_id',pa.string()),('split_assignment_basis',pa.string()),
    ('canonical_messages_sha256',pa.string()),
]
SCHEMA=pa.schema(list(ARCHIVE_SCHEMA)+[pa.field(k,v) for k,v in FIELDS])
ROLES={'development','probe_support','locked_test'}
SPLIT_SEED='native-conversation-archive-task-fallback-v1'
ADAPTER_PATH=Path(message_adapter.__file__).resolve()
ADAPTER_SHA256_AT_IMPORT=filehash(ADAPTER_PATH)


def assignment(row,mapping=None):
    identity=row['native_task_identity']
    if not isinstance(identity,str) or not identity:
        raise ValueError('Archive rows require a native task identity')
    aliases=[identity]+json.loads(row.get('lineage_anchors_json') or '[]')
    matched=[key for key in aliases if mapping is not None and key in mapping]
    if matched:
        values=[mapping[key] for key in matched]
        choices={(value.get('evaluation_split'),value.get('split_component_id')) for value in values}
        if len(choices)!=1:
            raise ValueError('Related archive aliases map to conflicting active split components: '+identity)
        value=values[0]
        if value.get('evaluation_split') not in ROLES or not value.get('split_component_id'):
            raise ValueError('Invalid active/archive split mapping for '+identity)
        return dict(evaluation_split=value['evaluation_split'],
                    split_component_id=value['split_component_id'],
                    split_assignment_basis='mapped_active_union_component')
    # The native identity already groups source-qualified task/run aliases.
    bucket=int(sha(SPLIT_SEED+'\n'+identity)[:16],16)%10
    role='development' if bucket<6 else 'probe_support' if bucket<8 else 'locked_test'
    return dict(evaluation_split=role,split_component_id='component/'+sha('archive-task/'+identity),
                split_assignment_basis='deterministic_unmapped_native_task_fallback')


def convert_row(row,mapping=None,version='native-conversations-archive-v1'):
    source=json.loads(row['source_messages_json'])
    if sha(enc(source))!=row['source_prefix_sha256']:
        raise ValueError('Source prefix identity changed: '+row['trajectory_id'])
    value=dict(row,example_id='trajectory-archive/'+sha(row['trajectory_id']),
        dataset_version=version,message_mode='observed_trace_only',
        message_projection_version=MESSAGE_PROJECTION_VERSION,
        tool_registry=row['source_tools_json'],tool_registry_status=row['menu_status'],
        tool_registry_verified=False,execution_qualification='unqualified_observed_trace_archive',
        grader_ready=False,evaluation_eligible=False,eligible_for_scored_evaluation=False,
        **assignment(row,mapping))
    try:
        messages=normalize_messages(source)
        # Native export is stricter than storage. Unsupported blocks remain typed
        # and retain their source_json; only execution eligibility is withheld.
        value.update(messages=messages,messages_available=True)
        validate_messages(messages,require_closed=True)
        native_messages(messages)
        request=worker_request(value)
        value.update(request_eligible=request['request_eligible'],
                     native_execution_eligible=request['native_execution_eligible'],
                     native_execution_reason=request['native_execution_reason'])
    except (ValueError,KeyError,TypeError) as error:
        value.setdefault('messages',[])
        value.setdefault('messages_available',False)
        value.update(request_eligible=False,native_execution_eligible=False,
                     native_execution_reason=type(error).__name__+': '+str(error))
    value['canonical_messages_sha256']=sha(enc(value['messages']))
    assert not value['grader_ready'] and not value['evaluation_eligible']
    return value


def verify_split_map(input_path,mapping):
    """Check the small lineage columns before materializing large message shards."""
    seen={};alias_assignments={};counts=Counter()
    for batch in pq.ParquetFile(input_path).iter_batches(
            columns=['native_task_identity','lineage_anchors_json'],batch_size=256):
        for row in batch.to_pylist():
            chosen=assignment(row,mapping)
            identity=row['native_task_identity']
            pair=(chosen['evaluation_split'],chosen['split_component_id'])
            if identity in seen and seen[identity]!=pair:
                raise ValueError('One native archive task maps to different active components: '+identity)
            seen[identity]=pair
            for alias in [identity]+json.loads(row['lineage_anchors_json']):
                if alias in alias_assignments and alias_assignments[alias]!=pair:
                    raise ValueError('An archived lineage bridge spans active split components: '+alias)
                alias_assignments[alias]=pair
            counts[chosen['split_assignment_basis']]+=1
    return dict(rows=sum(counts.values()),native_tasks=len(seen),assignment_bases=dict(counts),
                conflicting_native_tasks=0,conflicting_mapped_alias_rows=0,
                conflicting_archived_lineage_aliases=0)


def convert(input_path,output,mapping=None,version='native-conversations-archive-v1',
            max_rows=1000,target_bytes=16*1024*1024):
    input_path=Path(input_path);output=Path(output)
    if output.exists():
        raise ValueError('Output exists; use a new directory instead of overwriting an archive')
    if max_rows<1 or target_bytes<1:
        raise ValueError('Positive shard bounds required')
    actual=pq.read_schema(input_path)
    if actual!=ARCHIVE_SCHEMA:
        raise ValueError('Unexpected source archive schema; review the new input contract')
    split_preflight=verify_split_map(input_path,mapping)
    started=time.monotonic();output.mkdir(parents=True)
    stats=defaultdict(Counter);splits=Counter();failures=Counter();assignments={};shards=[]
    rows=[];size=0;total=0;role_counts=Counter();mapped=0;unmapped=0

    def flush():
        nonlocal rows,size
        if not rows:
            return
        path=output/f'trajectory-archive-{len(shards):05d}.parquet'
        pq.write_table(pa.Table.from_pylist(rows,schema=SCHEMA),path,compression='zstd')
        shards.append(dict(file=path.name,rows=len(rows),bytes=path.stat().st_size,sha256=filehash(path)))
        rows=[];size=0

    for batch in pq.ParquetFile(input_path).iter_batches(batch_size=16):
        for original in batch.to_pylist():
            row=convert_row(original,mapping,version)
            identity=row['native_task_identity']
            chosen=(row['evaluation_split'],row['split_component_id'])
            if identity in assignments and assignments[identity]!=chosen:
                raise AssertionError('One native task received multiple archive splits')
            assignments[identity]=chosen
            if row['split_assignment_basis']=='mapped_active_union_component':
                matched=[key for key in [identity]+json.loads(row['lineage_anchors_json']) if key in mapping]
                assert matched
                assert all(chosen==(mapping[key]['evaluation_split'],mapping[key]['split_component_id']) for key in matched)
                mapped+=1
            else:
                unmapped+=1
            source=row['source'];stats[source]['rows']+=1
            stats[source]['typed_messages_available']+=row['messages_available']
            stats[source]['request_structurally_buildable']+=row['request_eligible']
            stats[source]['tool_result_messages']+=sum(m['role']=='tool' for m in row['messages'])
            role_counts.update(m['role'] for m in row['messages'])
            splits[row['evaluation_split']]+=1
            if not row['request_eligible']:
                failures[row['native_execution_reason']]+=1
            # Bound working memory by estimated uncompressed source/canonical size,
            # not compressed file size. A single very large history stays intact.
            row_size=len(row['source_messages_json'].encode())+len(enc(row['messages']).encode())+len(row['source_tools_json'].encode())
            if rows and (len(rows)>=max_rows or size+row_size>target_bytes):
                flush()
            rows.append(row);size+=row_size;total+=1
            if len(rows)>=max_rows or size>=target_bytes:
                flush()
    flush()
    if total!=pq.ParquetFile(input_path).metadata.num_rows:
        raise AssertionError('Archive row conservation failed')
    if filehash(ADAPTER_PATH)!=ADAPTER_SHA256_AT_IMPORT:
        raise ValueError('Message adapter changed during archive conversion; rerun with the finalized adapter')
    report=dict(status='typed_source_archive_not_an_evaluation_cohort',dataset_version=version,
        input_file=input_path.name,input_sha256=filehash(input_path),rows=total,
        native_tasks=len(assignments),by_source={k:dict(v) for k,v in sorted(stats.items())},
        roles=dict(role_counts),evaluation_splits=dict(splits),mapped_rows=mapped,
        fallback_rows=unmapped,split_mapping_sha256=sha(enc(mapping)) if mapping is not None else None,
        split_preflight=split_preflight,source_execution_holds=dict(failures),
        all_rows_grader_ready=False,all_rows_evaluation_eligible=False,
        native_protocol_qualified_rows=0,model_calls=0,response_generation=False,
        maximum_rows_per_shard=max_rows,target_uncompressed_bytes_per_shard=target_bytes,
        oversized_single_histories_not_truncated=True,
        split_scope='Exact native-task purity; mapped rows inherit active union assignments. Unmapped fallback groups need parent lineage union before evaluation.',
        message_projection_version=MESSAGE_PROJECTION_VERSION,
        script_sha256=filehash(__file__),message_adapter_sha256=ADAPTER_SHA256_AT_IMPORT,
        schema=str(SCHEMA),files=shards,elapsed_seconds=round(time.monotonic()-started,3))
    (output/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--split-map',type=Path)
    parser.add_argument('--dataset-version',default='native-conversations-archive-v1')
    args=parser.parse_args()
    mapping=json.loads(args.split_map.read_text()) if args.split_map else None
    result=convert(args.input,args.output,mapping,args.dataset_version)
    print(json.dumps({k:v for k,v in result.items() if k not in ('schema','files','source_execution_holds')},indent=2))
