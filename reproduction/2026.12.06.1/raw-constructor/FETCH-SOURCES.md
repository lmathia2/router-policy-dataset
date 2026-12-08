# External upstream inputs for the original raw rebuild

This source bundle is intentionally **not self-contained**. Four original master/projection files are omitted from redistribution because they contain records outside the cleared benchmark subset. Their original paths and hashes remain in the unchanged authenticated manifest. The constructors and selected benchmark rows are unchanged. A missing file is not permission to skip verification or substitute normalized target rows.

Only retrieve these inputs where their upstream terms permit your use. Fetch/regenerate into an offline working copy **outside the publication checkout**; do not commit the restored master files. No model, account, private ledger or task-response generation is involved. The selected `.06.1` dataset and accepted-state replay are separate from this advanced raw reconstruction.

## The exact four omissions

|Original relative path|Expected SHA256|Reason for withholding whole file|
|---|---|---|
|`adapters/common-context/raw/coqa_dev.json`|`dfa367a9733ce53222918d0231d9b3bedc2b8ee831a2845f62dfc70701f2540a`|500 stories include100 each CNN/MCTest/RACE outside the cleared Gutenberg/Wikipedia subset.|
|`adapters/common-context/raw/556a4c1a66cdf504.jsonl.gz`|`929d80d3cf79f72dda06baac631289df7c31f954e2da22cea36ae756f7e4bc9e`|The same full500-story CoQA dataset in the original Arrow-field projection.|
|`adapters/common-context/raw/9eee894e05bfd283.jsonl.gz`|`d07ebbdc8b0ea17cc0d36742ef3383b2ee80786cf2cea4023bbf94c6d61ef0a2`|9,306 international-citizenship LegalBench records outside the three specifically cleared task configurations.|
|`adapters/qmsum/assets/authentic-meetings.jsonl.gz`|`85eabbd3c91e79162a1d75d13c9c4cd2c130a0d83339c5b24fe051308df9a7e6`|232 meetings include36 domain-unresolved/Committee records; benchmark334 cases use only167 cleared Product/Academic meetings.|

The compressed projections can be regenerated deterministically from the exact publisher inputs below. All three projection formulas were checked offline against the existing manifest and reproduced byte-identical gzip hashes. No transfer was re-issued during that check. If a URL becomes unavailable or a digest differs, stop; there is no fallback or claim of upstream availability forever.

## 1. Fetch the original publisher inputs

Use a fresh download directory and an offline bundle working copy. The LegalBench URL is derived from the recorded official Hugging Face repository ID, exact revision and listed sibling path in its pinned repository API metadata. The other URLs are the exact recorded publisher download URLs. Checksums, not URL assumptions, are authoritative.

```bash
set -euo pipefail
BUNDLE=/absolute/path/to/offline-raw-bundle-copy
DOWNLOADS=/absolute/path/to/new-empty-upstream-downloads
mkdir "$DOWNLOADS"

curl --fail --location --output "$DOWNLOADS/coqa-dev-v1.0.json" \
  https://downloads.cs.stanford.edu/nlp/data/coqa/coqa-dev-v1.0.json
curl --fail --location --output "$DOWNLOADS/legalbench-international-test.tsv" \
  https://huggingface.co/datasets/nguha/legalbench/resolve/daec8237410aa23e3faf4bc41ad8b3a7e1696826/data/international_citizenship_questions/test.tsv
curl --fail --location --output "$DOWNLOADS/train.jsonl" \
  https://raw.githubusercontent.com/Yale-LILY/QMSum/83d7768c1f2b4dfeb091385d3dc7e239b8e5bb7e/data/ALL/jsonl/train.jsonl
curl --fail --location --output "$DOWNLOADS/val.jsonl" \
  https://raw.githubusercontent.com/Yale-LILY/QMSum/83d7768c1f2b4dfeb091385d3dc7e239b8e5bb7e/data/ALL/jsonl/val.jsonl
curl --fail --location --output "$DOWNLOADS/test.jsonl" \
  https://raw.githubusercontent.com/Yale-LILY/QMSum/83d7768c1f2b4dfeb091385d3dc7e239b8e5bb7e/data/ALL/jsonl/test.jsonl
```

No fetched masters are part of the publication package. This download step is explicitly external and requires network access; the constructor/replay itself remains offline.

## 2. Verify and restore the four exact original files

Run with Python3.12. This uses the original canonical JSON/gzip projection and the three unchanged pure QMSum lineage functions already present in the authenticated bundle. Source inputs are checked before decoding. Every retained member is authenticated before importing/executing a constructor helper. The four output files must not exist and are written only after all generated hashes match.

```bash
python3.12 -I -B - "$BUNDLE" "$DOWNLOADS" <<'PY'
from pathlib import Path
import ast,csv,gzip,hashlib,json,re,shutil,sys,tempfile
root=Path(sys.argv[1]).resolve();downloads=Path(sys.argv[2]).resolve()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
enc=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
digest=lambda v:hashlib.sha256(enc(v).encode()).hexdigest()
assert sha(root/'manifest.json')=='af1140ea2f985719e0cf78663c174cb3cae8d313f0bc27bd62ef7e3b919a3e90'
manifest=json.loads((root/'manifest.json').read_text())
omitted={
 'adapters/common-context/raw/coqa_dev.json',
 'adapters/common-context/raw/556a4c1a66cdf504.jsonl.gz',
 'adapters/common-context/raw/9eee894e05bfd283.jsonl.gz',
 'adapters/qmsum/assets/authentic-meetings.jsonl.gz',
}
for name,pin in manifest['files_sha256'].items():
    path=(root/name).resolve()
    assert not Path(name).is_absolute() and '..' not in Path(name).parts and path.is_relative_to(root)
    if name in omitted:assert not path.exists(), 'Do not overwrite existing master: '+name
    else:assert path.is_file() and sha(path)==pin, 'Retained source member changed: '+name
expected={
 'coqa-dev-v1.0.json':'dfa367a9733ce53222918d0231d9b3bedc2b8ee831a2845f62dfc70701f2540a',
 'legalbench-international-test.tsv':'2aea86c9b0948cb919823aaa13d8e66f8da2cf9a185f56374944b67085104390',
 'train.jsonl':'55964a968e4b4c1c9da2434678f213f3b70c0c3d3cf609f5cd4ecd44cc8d2427',
 'val.jsonl':'fc7444e241bdbe6997c01720d07f1a58b7357284acb73f909766e5a4700db49f',
 'test.jsonl':'6bcd428211260ad2efae3af76cbaf6a7f5ae4bb5e1e59c45a4b8e89539cb9208',
}
for name,pin in expected.items():assert sha(downloads/name)==pin, 'Upstream download differs: '+name
with tempfile.TemporaryDirectory(prefix='raw-input-projection-',dir=downloads) as scratch:
    pending={};scratch=Path(scratch)
    def gzip_rows(relative,rows):
        path=scratch/Path(relative).name
        with path.open('wb') as raw,gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as z:
            for row in rows:z.write((enc(row)+'\n').encode())
        assert sha(path)==manifest['files_sha256'][relative], 'Projection mismatch: '+relative
        pending[relative]=path
    coqa=json.loads((downloads/'coqa-dev-v1.0.json').read_text())
    coqa_rows=[dict(source=x['source'],story=x['story'],questions=[q['input_text']for q in x['questions']],answers=dict(input_text=[a['input_text']for a in x['answers']],answer_start=[a['span_start']for a in x['answers']],answer_end=[a['span_end']for a in x['answers']]))for x in coqa['data']]
    gzip_rows('adapters/common-context/raw/556a4c1a66cdf504.jsonl.gz',coqa_rows)
    pending['adapters/common-context/raw/coqa_dev.json']=downloads/'coqa-dev-v1.0.json'
    with (downloads/'legalbench-international-test.tsv').open(newline='') as f:
        legal=[dict(index=int(x['index']),question=x['question'],answer=x['answer'])for x in csv.DictReader(f,delimiter='\t')]
    gzip_rows('adapters/common-context/raw/9eee894e05bfd283.jsonl.gz',legal)
    lineage=root/'adapters/qmsum/constructors/lineage.py'
    scope=dict(re=re)
    nodes=[n for n in ast.parse(lineage.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in('document_key','lineage_text','render')]
    assert len(nodes)==3
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(lineage),'exec'),scope)
    meetings=[]
    for split,name in [('train','train.jsonl'),('validation','val.jsonl'),('test','test.jsonl')]:
        origin=sha(downloads/name)
        for index,line in enumerate((downloads/name).open()):
            native=json.loads(line)
            projection={k:native[k]for k in('meeting_transcripts','general_query_list','specific_query_list')}
            meetings.append(dict(native_split=split,raw_file=name,raw_file_sha256=origin,raw_record_index=index,raw_record_canonical_sha256=digest(native),parent_meeting_id='qmsum-meeting/'+hashlib.sha256(scope['render'](native['meeting_transcripts']).encode()).hexdigest(),raw_projection=projection,projection_canonical_sha256=digest(projection)))
    gzip_rows('adapters/qmsum/assets/authentic-meetings.jsonl.gz',meetings)
    assert set(pending)==omitted
    for relative,source in pending.items():
        assert sha(source)==manifest['files_sha256'][relative]
    for relative,source in pending.items():
        target=root/relative
        with source.open('rb')as src,target.open('xb')as dst:shutil.copyfileobj(src,dst)
for name,pin in manifest['files_sha256'].items():assert sha(root/name)==pin, 'Restored bundle mismatch: '+name
print('All 4052 original members authenticated; four external inputs restored without code/manifest changes.')
PY
```

The original `manifest.json` remains unchanged. Now follow `RUNTIME-QUALIFICATION.md` and run the existing `rebuild.py --manifest-sha256 af1140… --out NEW_OUTPUT` command with the full64-hex SHA above. Exact Docker/shared-path/image prerequisites still apply; no automatic image pull or source-fixture fallback is introduced. Restoring these upstream inputs does not qualify new annotations or authorize model calls.

## Publication hygiene

Do not include the four restored files or downloaded originals in a Git commit/release package. A publication checkout may additionally carry the four exact paths in `.gitignore`; the offline working copy is where end users restore them. The manifest intentionally records absent-file hashes so original verification fails closed until retrieval succeeds. All other authenticated members, per-source notices and dependency licenses remain unchanged. Extra qualification/runtime/FETCH notes should have a separate packaging manifest; do not alter the sealed raw manifest to pretend the omissions were never required.
