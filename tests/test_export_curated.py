from pathlib import Path
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch
import importlib.util,json,random,shutil,tempfile,unittest
import pyarrow as pa
import pyarrow.parquet as pq
REPO=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('new_public_repo_exporter',REPO/'scripts/export_curated.py');e=importlib.util.module_from_spec(spec);spec.loader.exec_module(e)
class PublicExport(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  files=sorted((REPO/'data/releases/2026.12.06/matched').glob('*.parquet'))
  if not files:raise unittest.SkipTest('Create the reviewed local2026.12.06 edition before repository readback tests')
  chosen={}
  for p in files:
   pf=pq.ParquetFile(p)
   for batch in pf.iter_batches(batch_size=32):
    for row in batch.to_pylist():chosen.setdefault(row['case_track'],row)
    if len(chosen)==2:break
   if len(chosen)==2:break
  cls.schema=pf.schema_arrow;cls.rows=list(chosen.values())
  for row in cls.rows:e.validate_row(row,'2026.12.06')
 def fixture(self,root,rows=None):
  repo=root/'repo';scripts=repo/'scripts';scripts.mkdir(parents=True)
  for name in e.HELPERS:shutil.copyfile(REPO/'scripts'/name,scripts/name)
  parent=repo/'data/releases/2026.12.03';parent.mkdir(parents=True);sources={r['source']for r in self.rows};rules=[r for r in json.loads((REPO/'data/releases/2026.12.03/sources.json').read_text())if r['source']in sources];(parent/'sources.json').write_text(json.dumps(rules));(parent/'manifest.json').write_text(json.dumps({'dataset_version':'2026.12.03','files_sha256':{'sources.json':e.S(parent/'sources.json')}}));(parent/'summary.json').write_text('{"public_total_cases":53469}');inputp=root/'fixture.parquet';pq.write_table(pa.Table.from_pylist(rows or self.rows,schema=self.schema),inputp);ex=root/'exclusions.json';ex.write_text(json.dumps({'included_count':2,'candidate_pool':3,'records':[{'example_id':'fixture-not-selected','category':'annotation_review_negative'}],'counts':{'annotation_review_negative':1}}));return SimpleNamespace(repo=repo,input=inputp,sha256=e.S(inputp),version='2026.12.06',exclusions=ex,exclusions_sha256=e.S(ex)),parent
 def test_new_edition_all_fields_unchanged_and_parent_immutable(self):
  with tempfile.TemporaryDirectory()as d:
   args,parent=self.fixture(Path(d));before={p.name:e.S(p)for p in parent.iterdir()};report=e.run(args);out=args.repo/'data/releases/2026.12.06';actual={r['example_id']:r for p in(out/'matched').glob('*.parquet')for r in pq.read_table(p).to_pylist()};self.assertEqual(actual,{r['example_id']:r for r in self.rows});self.assertEqual(report['public_total_cases'],2);self.assertEqual(report['public_matched_cases'],2);self.assertEqual(before,{p.name:e.S(p)for p in parent.iterdir()});self.assertEqual(len(json.loads((out/'sources.json').read_text())),len({r['source']for r in self.rows}));self.assertTrue(all(p.stat().st_size<=48_000_000 for p in out.rglob('*.parquet')))
   reference=json.loads((out/'plan-weights.json').read_text());self.assertEqual(set(reference),{'main','auxiliary','matched'})
   for track,by_split in reference.items():
    for split,weights in by_split.items():
     self.assertAlmostEqual(sum(weights.values()),1);self.assertEqual(set(weights),{r['example_id']for r in self.rows if(track=='matched'or r['case_track']==track)and r['evaluation_split']==split})
   with self.assertRaises(ValueError):e.run(args)
 def test_bad_input_native_view_hold_and_privacy_reject_before_repo_write(self):
  for field,value in [('worker_prompt_sha256','0'*64),('effective_native_request_openai_sha256','0'*64),('release_unknown_request_hold',True),('release_native_verified',False),('source_provenance_json','{"private":"/Users/test/secret"}'),('routing_views_json','{}')]:
   with tempfile.TemporaryDirectory()as d:
    rows=deepcopy(self.rows);rows[0][field]=value;args,_=self.fixture(Path(d),rows)
    with self.assertRaises((ValueError,KeyError)):e.run(args)
    self.assertFalse((args.repo/'data/releases/2026.12.06').exists())
 def test_shard_size_split_and_exact_qualified_checker_reuse(self):
  with tempfile.TemporaryDirectory()as d:
   args,_=self.fixture(Path(d));writer,_=e.helpers(args.repo);rows=[dict(example_id=str(i),source='fixture',blob=random.Random(i).randbytes(10000).hex())for i in range(8)];schema=pa.schema([('example_id',pa.string()),('source',pa.string()),('blob',pa.string())]);out=Path(d)/'shards';out.mkdir()
   with patch.object(e,'MAX_SHARD_BYTES',30000):e.shards(out,'main',rows,schema,writer)
   files=list((out/'main').glob('*.parquet'));self.assertGreater(len(files),1);self.assertTrue(all(p.stat().st_size<=30000 for p in files));self.assertEqual({r['example_id']for p in files for r in pq.read_table(p).to_pylist()},set(map(str,range(8))))
if __name__=='__main__':unittest.main()
