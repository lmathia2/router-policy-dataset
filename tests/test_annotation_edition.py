"""Public annotation overlay invariants, exact task preservation and safe inputs."""
from pathlib import Path
import hashlib,json,sys,unittest
import pyarrow.parquet as pq

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
from router_policy_dataset import load_cases,verify,routing_view,worker_request
from integrate_annotations import FIELDS,integrate

OLD=ROOT/'data/releases/2026.12.01'
NEW=ROOT/'data/releases/2026.12.03'
ASSETS=ROOT/'assets/annotation-expansion-v1'


class AnnotationEditionTests(unittest.TestCase):
    def test_new_counts_and_every_previous_release_remains_valid(self):
        manifest=verify(ROOT,'2026.12.03')
        self.assertEqual(manifest['parent_release'],'2026.12.01')
        for path in (ROOT/'data/releases').iterdir():
            if path.is_dir():verify(ROOT,path.name)
        summary=json.loads((NEW/'summary.json').read_text())
        self.assertEqual(summary['public_total_cases'],53469)
        self.assertEqual(summary['public_matched_cases'],3237)
        self.assertEqual(summary['new_strict_annotated_view_cases'],2184)
        self.assertEqual(summary['annotation_campaign_excluded_cases'],134)
        self.assertEqual(summary['public_native_execution_qualified'],0)
        self.assertFalse(summary['response_generation'])

    def test_every_input_grader_message_and_split_is_exact(self):
        campaign={r['example_id'] for r in pq.read_table(ASSETS/'dispositions.parquet').to_pylist()}
        count=0
        for track in ('main','auxiliary'):
            for path in sorted((OLD/track).glob('*.parquet')):
                old=pq.read_table(path).to_pylist();new=pq.read_table(NEW/track/path.name).to_pylist()
                self.assertEqual(len(old),len(new))
                for before,after in zip(old,new):
                    key=before['example_id'];self.assertEqual(key,after['example_id'])
                    allowed=set(FIELDS)|{'dataset_version'} if key in campaign else {'dataset_version'}
                    self.assertEqual(set(before),set(after))
                    for field in set(before)-allowed:
                        self.assertTrue(before[field]==after[field],(key,field))
                    self.assertEqual(after['dataset_version'],'2026.12.03')
                    count+=1
        self.assertEqual(count,53469)

    def test_all_new_views_exact_and_exclusions_are_outside_matched(self):
        expected={r['example_id']:r for r in pq.read_table(ASSETS/'annotations.parquet').to_pylist()}
        dispositions={r['example_id']:r['annotation_disposition'] for r in pq.read_table(ASSETS/'dispositions.parquet').to_pylist()}
        columns=['example_id',*FIELDS]
        old={r['example_id']:r for r in load_cases(ROOT,'2026.12.01','matched',columns=columns).to_pylist()}
        actual={r['example_id']:r for r in load_cases(ROOT,'2026.12.03','matched',columns=columns).to_pylist()}
        self.assertEqual(set(actual),set(old)|set(expected))
        self.assertFalse(set(old)&set(expected))
        for key,value in old.items():self.assertEqual(actual[key],value)
        for key,row in expected.items():
            for field in FIELDS:self.assertEqual(actual[key][field],row[field])
            for mode in ('prompt_only','raw_history','typed_state','typed_state_judgments'):
                for phase in (False,True):
                    view=routing_view(actual[key],mode,phase)
                    self.assertLessEqual(set(view),{'state','question','tool_registry','menu_status'})
        excluded={key for key,value in dispositions.items() if value!='qualified_for_strict_comparison'}
        self.assertEqual(len(excluded),134);self.assertFalse(excluded&set(actual))
        for key in excluded:
            with self.assertRaises(ValueError):routing_view(dict(annotation_disposition=dispositions[key]))

    def test_public_input_snapshot_has_no_collection_receipts(self):
        manifest=json.loads((ASSETS/'manifest.json').read_text())
        self.assertFalse(manifest['independent_provider_claim'])
        self.assertFalse(manifest['future_worker_responses_used'])
        self.assertFalse(manifest['model_effort_response_generation'])
        self.assertFalse(manifest['native_execution_qualification_promoted'])
        schema=pq.ParquetFile(ASSETS/'annotations.parquet').schema_arrow
        self.assertEqual(set(schema.names),set(FIELDS)|{'example_id','source','evaluation_split','worker_prompt_sha256','router_input_sha256','grader_spec_sha256'})
        for name,digest in manifest['files_sha256'].items():
            self.assertEqual(hashlib.sha256((ASSETS/name).read_bytes()).hexdigest(),digest)
        content=json.dumps(pq.read_table(ASSETS/'annotations.parquet').to_pylist())
        for marker in ('/Users/','work/benchmark_v6/','access_token','refresh_token','financial-profile.json'):
            self.assertNotIn(marker,content)

    def test_rebuild_refuses_to_overwrite_published_edition(self):
        before=hashlib.sha256((NEW/'manifest.json').read_bytes()).hexdigest()
        with self.assertRaisesRegex(ValueError,'Immutable edition'):integrate(ROOT)
        self.assertEqual(hashlib.sha256((NEW/'manifest.json').read_bytes()).hexdigest(),before)

    def test_license_inventory_counts_match_actual_sources(self):
        counts={r['source']:r['qualified_matched_cases'] for r in json.loads((NEW/'source-counts.json').read_text())}
        before={r['source']:r for r in json.loads((OLD/'sources.json').read_text())}
        for row in json.loads((NEW/'sources.json').read_text()):
            self.assertEqual(row['public_matched_cases'],counts.get(row['source'],0))
            self.assertEqual({k:v for k,v in row.items() if k!='public_matched_cases'},
                             {k:v for k,v in before[row['source']].items() if k!='public_matched_cases'})


if __name__=='__main__':unittest.main()
