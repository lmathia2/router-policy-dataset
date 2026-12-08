> Historical source-construction contract. Dates/counts below describe its original edition, not the current selected 2026.12.06.1 cohort. Use the current [dataset card](../DATASET_CARD.md), [source counts](SOURCE_COUNTS.md) and [release notes](RELEASE_NOTES.md) for delivered membership. This history is retained; it is not a new task-response or full-archive completion claim.

# Additive source expansion — 2026.11.28.1

This edition adds **2,318 cases** to the immutable 2026.11.28 parent. It preserves all 51,151 parent inputs, worker hashes, graders, labels, annotations, frozen views and split assignments. No Codex, Claude or other model calls occurred; no model-effort responses were generated.

## Coverage that can be claimed

| Source lineage | Native-backed test groups | Constructed test worlds | Total test cases |
| --- | ---: | ---: | ---: |
| CL-Bench | 1 | 100 | 356 |
| OfficeBench | 7 (one old mail group + six worksheet groups) | 100 | 324 |
| HotpotQA | 302 | 0 | 302 |

A native-backed group is still a checkpoint on benchmark material, not necessarily an original full-agent task. Procedural worlds are independently generated records/graphs with unique structural payloads, but they share generators and, for CRM, one simulator/schema. They are not new independent real organizations. World-level intervals for procedural data are conditional on the fixed generator. They do not establish generalization to new simulator schemas or office workflow families. Report native-backed and procedural subsets separately; do not use the combined count to imply hundreds of independent enterprise environments. Original archived CL-Bench fixture diversity remains limited.

## CL-Bench construction

The 1,200 archived conversations were previously shown to collapse to five UUID-normalized seed-state shapes. They are not relabeled as 1,200 independent worlds. We construct 300 fresh graphs with 2–8 clients, 3–12 opportunities and 2–6 quotes, varying relationships, stages, dates, amounts and probabilities. All 300 state signatures differ beyond IDs/names. Each world has three distinct proposed operations drawn from eight API operations; every case exposes the full unchanged pinned simulator and snapshot clock. The native in-memory API executes each proposed call on a fresh graph twice (1,800 oracle replays); only the Boolean acceptance label is retained in the evaluator contract. No native source expected-response fields are trusted or shown.

100 worlds/300 cases are test, 150/450 development, 50/150 support, assigned using a fixed world-key hash independently of outcomes. Each world stays in one split. Existing native fixture cases remain test-only. API source SHA256 is pinned; dates use 2026-11-28, not execution-host date.

## OfficeBench native evidence and constructed records

Native input files are read back against the pinned download receipt. Grouping joins identical bytes, identical worksheet values, native task asset co-occurrence and partial table copies sharing at least two record prefixes. After this conservative grouping, only six usable numeric/categorical worksheet groups remain in the selected corpus. Formula-only, un-recalculated and trivial sheets are excluded. Each selected group contributes one representative sheet and three extraction/aggregation/audit cases (18 cases, all test). No PDF, copyrighted paper, corporate press release, image or third-party manual is newly redistributed. Source values and coordinates are preserved; categorical IDs are counted/filtered rather than summed as if they were amounts. These are constructed worksheet checkpoints, not full native OfficeBench agent completions.

To add scale without counting copied files as independent evidence, a separate source label constructs 300 fresh office-record worlds across inventory, receivables, payroll, procurement, calendar conflicts and helpdesk workflows. Each world contains 8–24 records and three tasks: calculate a policy-bound result, verify a proposed result, and decide continue/finish/escalate from explicit harness prerequisites. The calculation rules, money units, date boundaries, tie breaks and output contracts are visible. Seeds vary real record values and constraints, not just names. Boolean verification labels and workflow actions vary within every family to avoid family-label shortcuts. These generated records are not real payroll, customer data or original upstream tasks. World splits are 100 test, 150 development and 50 support. The native and constructed subsets remain independently filterable by source label.

## HotpotQA native expansion and isolation

500 new native questions preserve the original distractor passages, short answers and supporting-fact sentence indices. All support titles/indices are checked against the exact original passages. Non-Boolean answers must occur in the visible source context after native answer normalization. Selected context article sets are disjoint across all 500 questions, even within a split. We also exclude all articles and exact long sentences from 300 historical archive questions (2,981 article titles), plus exact long sentences from public CoQA/HotpotQA inputs. The ten original published HotpotQA cases were independently read back: their 95 native context titles have zero cross-split article overlap. No earlier HotpotQA split is changed.

300 new native validation questions are locked test. New native training questions supply 150 development and 50 support cases. Historical ID/content blocking precedes selection. Snapshot Arrow hashes, original question IDs, original source split, type/level and the hashed legacy-article/sentence blocklist are retained for reproducibility; private cache paths are not published.

The portable grader returns native normalized answer EM/F1 and supporting-fact/joint metrics. These are **auxiliary native metrics**, not a guarantee of exhaustive semantic answer/proof correctness. Alternative valid answers/citations can differ from the single native annotation. Do not silently merge these metrics into the binary primary score without declaring a quality policy.

## Checks and remaining boundary

All new rows pass positive, wrong-answer, malformed-JSON and missing-response controls (9,272 controls). CRM truth is independently reexecuted from fresh graphs in the tests. Office arithmetic has hand-computed controls. Hotpot facts are source-index-verified and article/sentence isolation is tested against the published hash blocklist. Tests compare all parent row fields and roles byte-for-byte apart from the dataset version. Known world, corrected native-task, exact worker-input, nontrivial exact-state and split-component invariants remain satisfied across the complete new edition.

The existing **1,053 independently qualified annotation/view cases (645 test)** remain unchanged. New rows are ready for task-level response/grade collection with their explicit harness state, but are not admitted to the independently reviewed state/demand or eight-view comparison. They carry `not_in_annotation_panel`; no automatic judgment is represented as an independent annotation review. Candidate response generation remains deferred. Semantic near-duplicates, unknown provenance and public/pretraining exposure cannot be ruled out by exact/group checks. Prior parent training-exposure limits still apply to that inherited subset.

## Exact reproduction and grading

Install the optional build/test dependencies:

```bash
python -m pip install '.[expansion]'
python -m unittest discover -s tests -v
```

The small frozen source snapshots are bundled in `assets/source-expansion-v1/`. To reproduce the additive edition without changing a published directory:

```bash
router_rebuild_dir=$(mktemp -d)
mkdir -p "$router_rebuild_dir/data/releases"
cp -R data/releases/2026.11.28 "$router_rebuild_dir/data/releases/"
python scripts/expand_sources.py --repo "$router_rebuild_dir"
```

Output: `$router_rebuild_dir/data/releases/2026.11.28.1`. The builder validates every row, refuses an existing destination and uses the bundled source snapshots. The same Python/PyArrow versions should be used for byte-level Parquet reproduction; source payloads and logical assignments are deterministic.

To regenerate the source snapshots from the existing downloaded inputs, use a fresh checkout/output location without an existing `assets/source-expansion-v1/selection.json`:

```bash
python scripts/prepare_expansion_sources.py \
  --repo /path/to/fresh-parent-checkout \
  --office-root /path/to/downloaded/OfficeBench \
  --crm-root /path/to/pinned/CL-Bench \
  --hotpot-cache /path/to/huggingface/hotpotqa/distractor/arrow-cache \
  --historical-items /path/to/original/full.jsonl
```

Office revision: `b978b808667c32b52ce19a67ce1def1de9ae02b7`. CL-Bench revision: `5bf1dc5b07dd941e30bbbfdee2bf03b8c7bb93c3`. Exact cached Hotpot Arrow file hashes and historical archive hash are in selection.json. The public builder does not require private historical files because selected snapshots and the hashed blocklist are already bundled.

The new portable grading helper applies only to these four expansion source labels:

```python
from router_policy_dataset import load_cases, task_input
from router_policy_dataset.grading import grade

rows = load_cases('.', track='main').to_pylist()
case = next(r for r in rows if r['source'] == 'clbench_constructed_worlds_v1')
router_visible_input = task_input(case)  # never send the full row/GT to a router
# Later, after separately authorized candidate generation:
result = grade(case, candidate_response_text)
```

Other source grader kinds keep their existing native adapters; this helper raises on unsupported kinds. Candidate model/effort rosters, rate cards and simulated cache scenarios remain separate inputs. Synthetic control answers are grader tests, not observed model outcomes. No end-to-end agent runs or actual provider cache behavior are claimed.
