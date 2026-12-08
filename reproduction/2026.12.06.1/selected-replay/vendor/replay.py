"""Offline public-normalized-parent -> current source/annotation snapshot replay."""
from pathlib import Path
import argparse,gzip,hashlib,io,json
from itertools import zip_longest
import pyarrow as pa,pyarrow.parquet as pq
from policy import PUBLIC_FIELDS,SOURCE_FIELDS,project,ENC,DIGEST
from conversion.adapters.messages import MESSAGE_TYPE,validate_messages
EXPECTED=53469
PARENT='e36394f801b2e9fa28c93523e5ad9761dee4347cb6affaa2dc8da37f2e5fa286'
CURRENT='a474e4e7d26426bc40a16001a2bb17638d0fbb2a9c40e3aa2535643df0cfaaf7'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def save(p,v):Path(p).write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def write_line(stream,row):stream.write(ENC(row)+'\n')
def lines(path):
 with gzip.open(path,'rt',encoding='utf-8') as stream:
  for line in stream:yield json.loads(line)
def parent_rows(root):
 root=Path(root);need(sha(root/'manifest.json')==PARENT,'Exact immutable public normalized parent required');m=json.loads((root/'manifest.json').read_text())
 for name,pin in sorted(m['files_sha256'].items()):
  if Path(name).parts[0] not in ('main','auxiliary') or not name.endswith('.parquet'):continue
  need(not Path(name).is_absolute() and '..' not in Path(name).parts and (root/name).resolve().is_relative_to(root.resolve()) and sha(root/name)==pin,'Changed/escaping public parent shard')
  for b in pq.ParquetFile(root/name).iter_batches(batch_size=32):yield from b.to_pylist()
def patch_for(parent,current,position):
 target=project(current);need(parent['example_id']==target['example_id'],'Stable parent case identity required');need(all(parent[k]==target[k] for k in ('source','task_group_id','native_task_identity','evaluation_split','split_component_id','source_license')),'Immutable source/license/group/split changed')
 source={k:v for k,v in target.items() if k in SOURCE_FIELDS and parent.get(k)!=v};meta={k:v for k,v in target.items() if k not in SOURCE_FIELDS}
 return dict(example_id=target['example_id'],position=position,parent_row_sha256=DIGEST(parent),source_patch=source,metadata=meta,target_public_row_sha256=DIGEST(target))
def apply_patch(parent,record):
 need(parent['example_id']==record['example_id'] and DIGEST(parent)==record['parent_row_sha256'],'Wrong original source/worker/target parent');need(set(record['source_patch'])<=set(SOURCE_FIELDS) and set(record['metadata'])==set(PUBLIC_FIELDS)-set(SOURCE_FIELDS),'Unknown/smuggled fields')
 row={k:parent.get(k) for k in PUBLIC_FIELDS};row.update(record['source_patch']);row.update(record['metadata']);need(DIGEST(row)==record['target_public_row_sha256'],'Source/annotation/view patch changed');validate_stored_messages(row)
 need(hashlib.sha256(row['prepared_worker_prompt'].encode()).hexdigest()==row['worker_prompt_sha256'] and DIGEST(row['messages'])==row['messages_sha256'],'Worker or typed messages changed');need(row['message_count']==len(row['messages']),'Message sequence count changed');return row

def validate_stored_messages(row):
 messages=row['messages'];need(isinstance(messages,list) and messages,'Nonempty source message storage required');need(pa.array([messages],type=MESSAGE_TYPE).to_pylist()[0]==messages,'Typed source message shape changed');need(all(m['role'] in {'system','developer','user','assistant','tool'} for m in messages),'Unknown message role');need(sum(len(m['tool_calls']) for m in messages)==row['tool_call_count'] and sum(m['role']=='tool' for m in messages)==row['tool_result_count'],'Stored tool counts changed')
 # Storage can contain explicitly declared harness observations, including tool
 # results without source call IDs. Never invent IDs/calls or turn them into an
 # active API conversation. The scoped canonical native compiler is separate.
 return messages

def snapshot(parent,current,out):
 parent,current,out=Path(parent),Path(current),Path(out);need(not out.exists(),'Create-only public snapshot');need(sha(current)==CURRENT,'Exact reviewed current reference required');old={r['example_id']:r for r in parent_rows(parent)};need(len(old)==EXPECTED,'Full unique public population required');schema=pq.read_schema(current);schema=pa.schema([schema.field(k) for k in PUBLIC_FIELDS]);out.mkdir();seen=set();logical=hashlib.sha256();changed=0
 with (out/'accepted-state-and-source-patches.jsonl.gz').open('wb') as raw, gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as compressed, io.TextIOWrapper(compressed,encoding='utf-8',newline='\n') as stream:
  for batch in pq.ParquetFile(current).iter_batches(batch_size=32):
   for row in batch.to_pylist():
    key=row['example_id'];need(key in old and key not in seen,'Unknown/duplicate current ID');seen.add(key);record=patch_for(old[key],row,len(seen)-1);replayed=apply_patch(old[key],record);need(replayed==project(row),'Current public projection differs');logical.update(bytes.fromhex(DIGEST(replayed)));changed+=row['worker_prompt_sha256']!=old[key]['worker_prompt_sha256'];write_line(stream,record)
 need(seen==set(old) and changed==364,'Closed source scope/364 worker changes required');(out/'schema.arrow').write_bytes(schema.serialize().to_pybytes());save(out/'manifest.json',dict(profile='deterministic_public_parent_snapshot_replay_v1',cases=EXPECTED,parent_manifest_sha256=PARENT,current_reference_cases_sha256=CURRENT,worker_input_changes=changed,public_projected_rows_logical_sha256=logical.hexdigest(),files_sha256={n:sha(out/n) for n in ('accepted-state-and-source-patches.jsonl.gz','schema.arrow')},raw_base_reconstruction_claimed=False,physical_annotation_sampling_reproduced=False,current_annotations_incomplete=True,provider_calls=0))

def replay(parent,snapshot_dir,snapshot_manifest_sha256,out):
 parent,snapshot_dir,out=Path(parent),Path(snapshot_dir),Path(out);need(not out.exists(),'Create-only canonical public table');need(sha(snapshot_dir/'manifest.json')==snapshot_manifest_sha256,'Trusted published snapshot manifest hash required');m=json.loads((snapshot_dir/'manifest.json').read_text());need(set(m['files_sha256'])=={'accepted-state-and-source-patches.jsonl.gz','schema.arrow'},'Closed snapshot members required');need(m['current_reference_cases_sha256']==CURRENT,'Unexpected current source reference');need(m['profile']=='deterministic_public_parent_snapshot_replay_v1' and m['parent_manifest_sha256']==PARENT and m['cases']==EXPECTED,'Exact public snapshot contract required')
 for n,pin in m['files_sha256'].items():need(not Path(n).is_absolute() and '..' not in Path(n).parts and (snapshot_dir/n).resolve().is_relative_to(snapshot_dir.resolve()) and sha(snapshot_dir/n)==pin,'Snapshot member changed/escaped')
 old={r['example_id']:r for r in parent_rows(parent)};schema=pa.ipc.read_schema(pa.BufferReader((snapshot_dir/'schema.arrow').read_bytes()));need(schema.names==list(PUBLIC_FIELDS),'Closed public schema required');out.mkdir();seen=set();logical=hashlib.sha256();splits={};chunk=[]
 with pq.ParquetWriter(out/'cases.parquet',schema,compression='zstd') as writer:
  for record in lines(snapshot_dir/'accepted-state-and-source-patches.jsonl.gz'):
   key=record['example_id'];need(key in old and key not in seen and record['position']==len(seen),'Unknown/duplicate/reordered source');seen.add(key);row=apply_patch(old[key],record)
   for field in ('task_group_id','native_task_identity','split_component_id'):
    k=(field,row[field]);need(splits.setdefault(k,row['evaluation_split'])==row['evaluation_split'],'Split leakage')
   chunk.append(row)
   if len(chunk)==32:
    stored=pa.Table.from_pylist(chunk,schema=schema);need(stored.to_pylist()==chunk,'Stored Arrow projection differs');writer.write_table(stored)
    for r in chunk:logical.update(bytes.fromhex(DIGEST(r)))
    chunk=[]
  if chunk:
   stored=pa.Table.from_pylist(chunk,schema=schema);need(stored.to_pylist()==chunk,'Stored Arrow projection differs');writer.write_table(stored)
   for r in chunk:logical.update(bytes.fromhex(DIGEST(r)))
 need(seen==set(old) and len(seen)==EXPECTED and logical.hexdigest()==m['public_projected_rows_logical_sha256'],'Full current snapshot replay differs');save(out/'manifest.json',dict(profile=m['profile'],cases=len(seen),files_sha256={'cases.parquet':sha(out/'cases.parquet')},public_snapshot_manifest_sha256=sha(snapshot_dir/'manifest.json'),one_authoritative_case_file='cases.parquet',current_source_annotations_views_replayed=True,raw_base_reconstruction_claimed=False,private_physical_review_records_required=False,annotation_sampling_reproduced=False,provider_calls=0))
if __name__=='__main__':
 p=argparse.ArgumentParser();s=p.add_subparsers(dest='command',required=True);a=s.add_parser('prepare-snapshot');a.add_argument('--parent',type=Path,required=True);a.add_argument('--current',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a=s.add_parser('replay');a.add_argument('--parent',type=Path,required=True);a.add_argument('--snapshot-dir',type=Path,required=True);a.add_argument('--snapshot-manifest-sha256',required=True);a.add_argument('--out',type=Path,required=True);args=vars(p.parse_args());command=args.pop('command');globals()['snapshot' if command=='prepare-snapshot' else 'replay'](**args)
