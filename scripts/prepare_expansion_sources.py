"""Select source snapshots locally; never call a model or a provider API."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

import openpyxl
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.ipc as ipc

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router_policy_dataset import load_cases
from router_policy_dataset.grading import normalize_answer

SEED = 'source-expansion-v1'


def enc(v):
    return json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def sha(v):
    return hashlib.sha256(v.encode() if isinstance(v, str) else v).hexdigest()


def article_key(s):
    import unicodedata
    return ' '.join(unicodedata.normalize('NFKC', s).casefold().replace('_', ' ').split())


def batches(path):
    with pa.memory_map(str(path), 'r') as source:
        yield from ipc.open_stream(source)


def prepare_office(root):
    receipt = json.loads((root / 'receipt.json').read_text())
    assert receipt['revision'] == 'b978b808667c32b52ce19a67ce1def1de9ae02b7'
    expected = {r['path']: r['sha256'] for r in receipt['files']}
    parent, by_hash, canonical, row_keys = {}, {}, {}, defaultdict(set)
    def find(k):
        parent.setdefault(k, k)
        if parent[k] != k:
            parent[k] = find(parent[k])
        return parent[k]
    def join(a, b):
        parent[find(a)] = find(b)
    for folder in sorted((root / 'tasks').iterdir()):
        hs = []
        for path in sorted((folder / 'testbed').rglob('*')):
            if path.is_file():
                h = sha(path.read_bytes())
                assert expected[path.relative_to(root).as_posix()] == h
                by_hash.setdefault(h, path)
                find(h)
                hs.append(h)
        for h in hs[1:]:
            join(h, hs[0])
    excluded = []
    for h, path in sorted(by_hash.items()):
        if path.suffix != '.xlsx':
            continue
        try:
            book = openpyxl.load_workbook(path, data_only=False)
            sheets = []
            for sheet in book:
                if sheet.max_row > 200 or sheet.max_column > 30:
                    raise ValueError('oversized_sheet')
                rows = [[v.isoformat() if hasattr(v, 'isoformat') else v for v in row]
                        for row in sheet.iter_rows(values_only=True)]
                if any(isinstance(v, str) and v.startswith('=') for row in rows for v in row):
                    raise ValueError('formula_without_recalculation')
                if len(rows) < 4:
                    continue
                enc(rows)
                sheets.append(dict(sheet=sheet.title, rows=rows))
            if not sheets:
                raise ValueError('insufficient_records')
            key = sha(enc(sheets))
            if key in canonical:
                join(h, canonical[key]['raw_sha256'])
            canonical[key] = dict(raw_sha256=h, source_path=path.relative_to(root).as_posix(), sheets=sheets)
            for sheet in sheets:
                # Group partially edited/extended copies as well as exact copies.
                for row in sheet['rows'][1:]:
                    vals = [v for v in row if v is not None][:3]
                    if len(vals) >= 2:
                        row_keys[h].add(sha(enc(vals)))
        except (ValueError, TypeError) as exc:
            excluded.append(dict(source_path=path.relative_to(root).as_posix(), reason=str(exc)))
    hashes = sorted(row_keys)
    for i, a in enumerate(hashes):
        for b in hashes[i + 1:]:
            if len(row_keys[a] & row_keys[b]) >= 2:
                join(a, b)
    groups = defaultdict(list)
    for h in by_hash:
        groups[find(h)].append(h)
    legacy_hashes = {sha(p.read_bytes()) for p in (root / 'tasks/1-20/testbed').rglob('*') if p.is_file()}
    choices = defaultdict(list)
    for value in canonical.values():
        choices[find(value['raw_sha256'])].append(value)
    selected = []
    for key, values in sorted(choices.items()):
        value = max(values, key=lambda v: (sum(len(s['rows']) for s in v['sheets']), v['source_path']))
        selected.append(dict(value, asset_component_sha256=sha(enc(sorted(groups[key]))),
                             legacy_world_overlap=bool(set(groups[key]) & legacy_hashes),
                             connected_source_asset_sha256=sorted(groups[key])))
    return selected, excluded


def prepare_hotpot(cache, historical_ids, parent_rows):
    paths = sorted(cache.glob('*.arrow'))
    if not paths:
        raise ValueError('No native Arrow snapshots')
    blocked_titles, blocked_sentences = set(), set()
    legacy_seen = set()
    # Match archived questions to full original contexts before selecting new tasks.
    for path in paths:
        for batch in batches(path):
            mask = pc.is_in(batch.column('id'), value_set=pa.array(sorted(historical_ids)))
            for row in batch.filter(mask).to_pylist():
                legacy_seen.add(row['id'])
                blocked_titles.update(article_key(t) for t in row['context']['title'])
                blocked_sentences.update(sha(normalize_answer(s)) for ss in row['context']['sentences']
                                         for s in ss if len(s) >= 100)
    if legacy_seen != historical_ids:
        raise ValueError('Historical native question ID readback incomplete')
    # Also block exact long sentences in the public CoQA/Wikipedia contexts.
    for r in parent_rows:
        if r['source'] not in ('coqa', 'hotpotqa'):
            continue
        for msg in json.loads(r['router_input_json']).get('state', {}).get('messages', []):
            blocked_sentences.update(sha(normalize_answer(s)) for s in
                re.split(r'(?<=[.!?])\s+|\n+', msg.get('content', '')) if len(s) >= 100)
    selected, exclusions, found = [], Counter(), {}
    used_titles, used_sentences = set(blocked_titles), set(blocked_sentences)
    for split, target in [('validation', 300), ('train', 200)]:
        native_paths = [p for p in paths if split in p.name]
        ranks = []
        for path in native_paths:
            for batch in batches(path):
                ranks.extend((sha(SEED + '/' + qid), qid) for qid in batch.column('id').to_pylist()
                             if qid not in historical_ids)
        wanted = {qid for _, qid in sorted(ranks)[:8000]}
        pool = {}
        for path in native_paths:
            for batch in batches(path):
                mask = pc.is_in(batch.column('id'), value_set=pa.array(sorted(wanted)))
                for row in batch.filter(mask).to_pylist():
                    pool[row['id']] = row
        accepted = 0
        for _, qid in sorted(ranks):
            if qid not in pool:
                continue
            row = pool[qid]
            titles = row['context']['title']
            sentences = row['context']['sentences']
            facts = list(zip(row['supporting_facts']['title'], row['supporting_facts']['sent_id']))
            if len(titles) != len(set(titles)) or len({t for t, _ in facts}) < 2:
                exclusions['malformed_or_single_source_support'] += 1
                continue
            context = dict(zip(titles, sentences))
            if not all(t in context and 0 <= i < len(context[t]) and context[t][i].strip() for t, i in facts):
                exclusions['invalid_support_index'] += 1
                continue
            answer = normalize_answer(row['answer'])
            if not answer or (answer not in ('yes', 'no') and not any(answer in normalize_answer(' '.join(ss)) for ss in sentences)):
                exclusions['nonextractive_native_reference'] += 1
                continue
            ts = {article_key(t) for t in titles}
            ss = {sha(normalize_answer(s)) for sent in sentences for s in sent if len(s) >= 100}
            if ts & used_titles or ss & used_sentences:
                exclusions['shared_article_or_long_sentence'] += 1
                continue
            role = 'locked_test' if split == 'validation' else ('development' if accepted < 150 else 'probe_support')
            selected.append(dict(row, evaluation_split=role, native_source_split=split))
            used_titles.update(ts)
            used_sentences.update(ss)
            accepted += 1
            if accepted == target:
                break
        if accepted != target:
            raise ValueError(f'Insufficient disjoint {split} source questions: {accepted}/{target}')
        found[split] = accepted
    return selected, dict(native_split_cases=found, exclusions=dict(exclusions),
        historical_questions_blocked=len(legacy_seen), historical_articles_blocked=len(blocked_titles),
        article_disjoint_across_all_selected_questions=True,
        cache_files=[dict(file=p.name, sha256=sha(p.read_bytes())) for p in paths]), dict(
            article_sha256=sorted(sha(t) for t in blocked_titles),
            long_sentence_sha256=sorted(blocked_sentences))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument('--office-root', type=Path, required=True)
    p.add_argument('--crm-root', type=Path, required=True)
    p.add_argument('--hotpot-cache', type=Path, required=True)
    p.add_argument('--historical-items', type=Path, required=True)
    args = p.parse_args()
    out = args.repo / 'assets/source-expansion-v1'
    if (out / 'selection.json').exists():
        raise ValueError('Frozen source selection already exists')
    out.mkdir(parents=True, exist_ok=True)
    historical = set()
    for line in args.historical_items.open():
        r = json.loads(line)
        if r.get('source') == 'hotpotqa':
            historical.add(r['meta']['orig_id'])
    parent = [r for t in ('main', 'auxiliary') for r in load_cases(args.repo, '2026.11.28', t).to_pylist()]
    office, excluded = prepare_office(args.office_root)
    hotpot, evidence, blocklist = prepare_hotpot(args.hotpot_cache, historical, parent)
    (out / 'office-native.json').write_text(json.dumps(office, ensure_ascii=False, indent=2) + '\n')
    (out / 'hotpot-native.jsonl').write_text(''.join(enc(r) + '\n' for r in hotpot))
    shutil.copyfile(args.crm_root / 'src/crm_sandbox.py', out / 'crm_sandbox.py')
    assert sha((out / 'crm_sandbox.py').read_bytes()) == '0f4aab43b7f32b8be6db3339ef073525f6d63d5df9791c5b3716e3484f8c709a'
    (out / 'legacy-hotpot-blocklist.json').write_text(json.dumps(blocklist, indent=2) + '\n')
    selection = dict(version=SEED, office_native_groups=len(office), office_exclusions=excluded,
        office_revision='b978b808667c32b52ce19a67ce1def1de9ae02b7',
        crm_revision='5bf1dc5b07dd941e30bbbfdee2bf03b8c7bb93c3', hotpot=evidence,
        synthetic_crm_worlds_planned=300, synthetic_office_worlds_planned=300,
        original_archive_sha256=sha(args.historical_items.read_bytes()),
        preparation_script_sha256=sha(Path(__file__).read_bytes()),
        files_sha256={p.name: sha(p.read_bytes()) for p in sorted(out.iterdir()) if p.is_file()},
        model_calls=0, candidate_response_generation=False)
    (out / 'selection.json').write_text(json.dumps(selection, indent=2) + '\n')
    print(json.dumps(selection, indent=2))


if __name__ == '__main__':
    main()
