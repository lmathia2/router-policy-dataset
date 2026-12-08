"""Original raw rebuild -> saved annotation/policy-state patch -> exact selected public102."""
from pathlib import Path
import argparse,gzip,hashlib,importlib.util,io,json,sqlite3,sys,tempfile
import pyarrow as pa,pyarrow.parquet as pq
H=Path(__file__).resolve().parent
VENDOR_PINS={'policy.py': '0761186981d8b7d27ee35f388ef402e04f8ffab8ebcb1960e7e0d120d64a1567', 'replay.py': 'ae84d12576fc6c2ded705f989080f33ee9647a13dfdf765cb9c77ea3cb13ea3d', 'conversion/adapters/messages.py': 'a02c06dd483e81144bb7dcec50a93154e15f6fa89ff92c105013830dbf91b1c1'}
S=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest();E=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False);D=lambda v:hashlib.sha256(E(v).encode()).hexdigest();J=lambda p:json.loads(Path(p).read_text())
# These source inputs must come from the original raw converters, never saved target rows.
IMMUTABLE_INPUTS=('example_id','source','source_task_id','phase','phase_provenance','task_family','grader_spec_original_sha256','grader_spec_json','source_license','task_group_id','native_task_identity','worker_protocol','router_input_json','prepared_worker_prompt','worker_prompt_sha256','messages','messages_sha256')
def need(v,m):
 if not v:raise ValueError(m)
def helpers():
 for n,pin in VENDOR_PINS.items():need(S(H/'vendor'/n)==pin,'Qualified pure replay helper changed')
 sys.path.insert(0,str(H/'vendor'));s=importlib.util.spec_from_file_location('selected_original_replay',H/'vendor/replay.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def patch_for(parent,current,position,policy,helper):
 need(tuple(current)==helper.PUBLIC_FIELDS and current['dataset_version']=='2026.12.06.1','Actual qualified new-version public102 snapshot required')
 need(all(parent[k]==current[k]for k in IMMUTABLE_INPUTS),'Original raw/source/native input changed')
 old=(parent['evaluation_split'],parent['split_component_id']);new=(current['evaluation_split'],current['split_component_id'])
 if old!=new:
  rule=policy['mapping'].get(current['example_id']);need(rule and old==(rule['evaluation_split'],rule['split_component_id'])and new==(rule['proposed_evaluation_split'],rule['proposed_split_component_id']),'Only exact admitted SWE metadata projection may change original roles/components')
 source={k:v for k,v in current.items()if k in helper.SOURCE_FIELDS and parent.get(k)!=v};meta={k:v for k,v in current.items()if k not in helper.SOURCE_FIELDS}
 record=dict(example_id=current['example_id'],position=position,parent_row_sha256=D(parent),source_patch=source,metadata=meta,target_public_row_sha256=D(current))
 need(helper.apply_patch(parent,record)==current,'Unchanged original patch validator did not reproduce actual selected row');return record

def index_base(path,db):
 db.execute('CREATE TABLE base (id TEXT PRIMARY KEY, body TEXT NOT NULL)');digest=hashlib.sha256();n=0
 for batch in pq.ParquetFile(path).iter_batches(batch_size=16):
  for row in batch.to_pylist():db.execute('INSERT INTO base VALUES (?,?)',(row['example_id'],E(row)));digest.update(bytes.fromhex(D(row)));n+=1
 db.commit();need(n==53469,'Full original raw rebuild population required');return digest.hexdigest()
def saved_policy(admission,mapping):
 a=J(admission);need(a.get('approved')is True and a.get('final_immutable_release_metadata_policy_authorized')is True and a.get('mapping_sha256')==S(mapping),'Actual admitted SWE metadata policy required')
 keys=('example_id','source','evaluation_split','split_component_id','task_group_id','native_task_identity','proposed_evaluation_split','proposed_split_component_id');rows=pq.read_table(mapping,columns=list(keys)).to_pylist();need(len({r['example_id']for r in rows})==len(rows)==209,'Exact SWE209 mapping');return dict(root_policy_admission_sha256=S(admission),original_mapping_sha256=S(mapping),mapping={r['example_id']:r for r in rows},historical_role_exposure_retained=True,fresh_test_claim=False)
def prepare(args):
 need(not args.out.exists()and S(args.raw_base)==args.raw_base_sha256 and S(args.selected)==args.selected_sha256,'Pinned raw rebuild/actual selected public input/create-only output');need(S(args.swe_admission)==args.swe_admission_sha256 and S(args.swe_mapping)==args.swe_mapping_sha256,'Exact admitted SWE policy inputs');helper=helpers();policy=saved_policy(args.swe_admission,args.swe_mapping);schema=pq.read_schema(args.selected);need(schema.names==list(helper.PUBLIC_FIELDS),'Public102 exact schema');args.out.mkdir()
 ids=[];seen_ids=set();logical=hashlib.sha256()
 with tempfile.TemporaryDirectory(prefix='selected-raw-replay-')as t:
  db=sqlite3.connect(str(Path(t)/'base.sqlite'));base_logical=index_base(args.raw_base,db)
  with(args.out/'saved-state-patches.jsonl.gz').open('wb')as raw,gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0)as compressed,io.TextIOWrapper(compressed,encoding='utf-8',newline='\n')as stream:
   for batch in pq.ParquetFile(args.selected).iter_batches(batch_size=16):
    for row in batch.to_pylist():
     key=row['example_id'];need(key not in seen_ids,'Duplicate selected ID');found=db.execute('SELECT body FROM base WHERE id=?',(key,)).fetchone();need(found is not None,'Selected source outside original raw population');parent=json.loads(found[0]);record=patch_for(parent,row,len(ids),policy,helper);stream.write(E(record)+'\n');ids.append(key);seen_ids.add(key);logical.update(bytes.fromhex(D(row)))
  db.close()
 (args.out/'selection.json').write_text(E(ids)+'\n');(args.out/'SWE-metadata-policy.json').write_text(E(policy)+'\n');(args.out/'schema.arrow').write_bytes(schema.serialize().to_pybytes());manifest=dict(profile='raw_base_plus_saved_annotation_policy_state_selected_replay_v1',dataset_version='2026.12.06.1',original_population=53469,selected_cases=len(ids),raw_base_parquet_sha256=S(args.raw_base),raw_base_logical_rows_sha256=base_logical,actual_selected_reference_sha256=S(args.selected),selected_logical_rows_sha256=logical.hexdigest(),annotation_and_qualification_sampling_reexecuted=False,raw_source_rebuild_is_required=True,saved_inputs='Accepted annotations, source-policy/view/qualification state and exact admitted metadata projection; these are not original raw source records.',native_API_newly_qualified=False,worker_responses_generated=False,provider_calls=0,code_sha256=S(__file__),vendor_sha256=VENDOR_PINS,files_sha256={p.name:S(p)for p in args.out.iterdir()});(args.out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n');print(json.dumps(dict(selected=len(ids),manifest_sha256=S(args.out/'manifest.json')),sort_keys=True))
def replay(args):
 need(not args.out.exists()and S(args.raw_base)==args.raw_base_sha256 and S(args.bundle/'manifest.json')==args.bundle_manifest_sha256,'Pinned raw rebuild/saved-state bundle/create-only output');m=J(args.bundle/'manifest.json');need(m['code_sha256']==S(__file__)and m['vendor_sha256']==VENDOR_PINS,'Exact selected replay code');
 for n,pin in m['files_sha256'].items():need(Path(n).name==n and S(args.bundle/n)==pin,'Saved-state file changed')
 helper=helpers();policy=J(args.bundle/'SWE-metadata-policy.json');ids=J(args.bundle/'selection.json');need(len(ids)==len(set(ids))==m['selected_cases'],'Exact selected membership');schema=pa.ipc.read_schema(pa.BufferReader((args.bundle/'schema.arrow').read_bytes()));args.out.mkdir();digest=hashlib.sha256();seen=[];chunk=[]
 with tempfile.TemporaryDirectory(prefix='selected-raw-replay-')as t:
  db=sqlite3.connect(str(Path(t)/'base.sqlite'));need(index_base(args.raw_base,db)==m['raw_base_logical_rows_sha256'],'Original raw rebuilt source/state differs')
  with pq.ParquetWriter(args.out/'cases.parquet',schema,compression='zstd')as writer,gzip.open(args.bundle/'saved-state-patches.jsonl.gz','rt',encoding='utf-8')as stream:
   for line in stream:
    record=json.loads(line);key=record['example_id'];need(record['position']==len(seen)and len(seen)<len(ids)and key==ids[len(seen)],'Patch order/duplicate/selection changed');found=db.execute('SELECT body FROM base WHERE id=?',(key,)).fetchone();need(found is not None,'Missing original raw source');parent=json.loads(found[0]);row=helper.apply_patch(parent,record);need(patch_for(parent,row,len(seen),policy,helper)==record,'Source/SWE policy differs');chunk.append(row);digest.update(bytes.fromhex(D(row)));seen.append(key)
    if len(chunk)==16:writer.write_table(pa.Table.from_pylist(chunk,schema=schema));chunk=[]
   if chunk:writer.write_table(pa.Table.from_pylist(chunk,schema=schema))
  db.close()
 need(seen==ids and digest.hexdigest()==m['selected_logical_rows_sha256'],'Selected current snapshot differs');readback=hashlib.sha256()
 for batch in pq.ParquetFile(args.out/'cases.parquet').iter_batches(batch_size=16):
  for row in batch.to_pylist():readback.update(bytes.fromhex(D(row)))
 need(readback.hexdigest()==digest.hexdigest(),'Actual Arrow selected readback differs');(args.out/'report.json').write_text(json.dumps(dict(cases=len(ids),actual_Arrow_readback=True,logical_rows_sha256=digest.hexdigest(),bundle_manifest_sha256=args.bundle_manifest_sha256,raw_base_sha256=args.raw_base_sha256,saved_state_replayed=True,raw_source_rebuild_required=True,annotation_sampling_reexecuted=False,native_API_newly_qualified=False,publication_authorized=False,provider_calls=0),indent=2,sort_keys=True)+'\n');print(json.dumps(dict(cases=len(ids),cases_sha256=S(args.out/'cases.parquet'),logical_rows_sha256=digest.hexdigest()),sort_keys=True))
if __name__=='__main__':
 p=argparse.ArgumentParser();sub=p.add_subparsers(dest='command',required=True)
 for mode in('prepare','replay'):
  a=sub.add_parser(mode);a.add_argument('--raw-base',type=Path,required=True);a.add_argument('--raw-base-sha256',required=True);a.add_argument('--out',type=Path,required=True)
  if mode=='prepare':
   for n in('selected','swe_admission','swe_mapping'):a.add_argument('--'+n.replace('_','-'),type=Path,required=True);a.add_argument('--'+n.replace('_','-')+'-sha256',required=True)
  else:a.add_argument('--bundle',type=Path,required=True);a.add_argument('--bundle-manifest-sha256',required=True)
 args=p.parse_args();globals()[args.command](args)
