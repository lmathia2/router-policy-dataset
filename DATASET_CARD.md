---
license: other
license_name: mixed-source-licenses
license_link: DATASET_CARD.md#original-sources-and-licensing
language: [en]
pretty_name: Router Policy Dataset 2026.11.27
---

# Router Policy Dataset — 2026.11.27

A new, versioned publication edition for **offline model–reasoning-effort routing** and pre-call decision-model research. It is a publication projection of the newer normalized and annotated dataset, not an overwrite of earlier files or the separate `router-policy-bench` repository. Tag: **`v2026.11.27`**.

## Scope and numbers

| Scope | Cases |
| --- | --- |
| Public primary task-quality track | 45,909 |
| Public auxiliary native-metric track | 532 |
| Public total, disjoint tracks | 46,441 |
| Qualified matched-view subset, already included above | 902 |
| Complete internal source catalogue, not fully redistributed | 124,764 |
| Complete internal annotation panel, metadata coverage published | 1,803 |

The public edition contains **12 task families**, all six phases, **902 independently grouped qualified checkpoints**, and **20 upstream locations represented in its data files**. The matched track is an overlapping selection of primary cases with frozen views; do not add it to the primary/auxiliary total.

The internal panel resolved 1,711 strict-qualified, three accepted partial-unknown and 89 bounded-review exclusions, with zero pending. All original internal 1,803 rows / 1,800 worlds and 1,203 test IDs remain preserved locally. This publication does **not** claim all 1,711 are redistributed: licensing and portability select a smaller public cohort without using worker performance. No test IDs were replaced to improve public results.

`all-panel-dispositions.parquet` records all 1,803 dispositions. Sources whose content is not published have opaque case hashes and no original case text or original example ID in that table. It is metadata, not a way to obtain held source documents. All 180 separately transfer-held original rows remain excluded from the parent ready catalogue and are not distributed.

## Intended evaluation

A router receives a task's pre-call state/question plus caller-supplied eligible `(model version, reasoning effort)` candidates, evidence/cards, a rate card and optional simulated cache scenario. It ranks candidate IDs; it does not answer the worker task itself. Use the authoritative evaluation splits: fit/calibrate on development and designated support data, freeze the router and policy, then evaluate locked test. The original source split is preserved separately and does not replace the evaluation split. Later candidate responses must be graded against the task-specific native contract to establish model/effort quality. This release contains no new worker-response matrix, model ranking ground truth, measured router savings or end-to-end agent results.

The matched track contains all four source-qualified representations (`prompt_only`, `raw_history`, `typed_state`, `typed_state_judgments`) × phase off/on. Every exported view matches its original frozen view hash. View selection uses identical public case IDs. State/demand annotations comprise source-cited facts, eight operation tags and fifteen demand levels. They are precomputed teacher/oracle features; a deployed extractor must be evaluated and charged separately.

New annotation qualification used one source-grounded Codex author and a separate blind Codex nine-check critic. Historical Codex/Claude qualifications keep their actual method. Same-provider blind review is not independent-model verification. Valid negative reviews remained binding; at most two model annotation-correction rounds were used. Some explicit source-bound quote/locator or coverage-contract repairs are curator-authored, not native-exact model output. Raw provider receipts and their filesystem proofs are not publicly included.

## Published coverage

| Task family | Public cases | Qualified matched cases |
| --- | --- | --- |
| classification_extraction | 300 | 8 |
| closed_book_qa | 300 | 41 |
| coding | 587 | 117 |
| documents_spreadsheets | 789 | 117 |
| domain_knowledge | 1,758 | 3 |
| finance_analysis | 15,450 | 74 |
| grounded_qa_retrieval | 4,578 | 146 |
| math_logic | 717 | 4 |
| planning_scheduling | 10,800 | 190 |
| sql_data_analysis | 7,822 | 76 |
| tools_workflows | 2,808 | 126 |
| writing_instructions | 532 | 0 |

| Phase | Public cases | Qualified matched cases |
| --- | --- | --- |
| compact | 1,499 | 33 |
| gather | 1,499 | 31 |
| plan | 3,656 | 148 |
| produce | 30,248 | 456 |
| recover | 4,414 | 114 |
| verify | 5,125 | 120 |

| Matched split | Cases / source worlds |
| --- | --- |
| development | 132 |
| probe_support | 194 |
| locked_test | 576 |

All public matched cases are distinct source worlds in this edition. The larger source catalogue has repeated phase checkpoints; native-task repetition is capped at three and source worlds stay in one split. Some phase labels describe observed trace prefixes; others are constructed checkpoint tasks or output-stage conventions. These distinctions are retained in `phase_provenance`.

## Annotation exclusions and unknowns

The 89 internal exclusions had at least one valid negative final annotation review after bounded correction. Overlapping distinct-case findings: unsupported/misleveled demands 39; operation tags 32; coverage claims 30; requirements 18; history/uncertainty 8; factual claims 7; unknown/assets 6; fabricated decisions 3; current-call versus full-task interpretation 2. These are annotation-quality exclusions, not measured worker failures. Their task data remain eligible for ordinary task evaluation where source permissions and grader scope allow, but they cannot enter the strict four-view cohort.

The three accepted unknowns all preserve `search=null` and `retrieve_evidence=unknown`: one undated TruthfulQA current-status question, one MMLU-Pro property-reference question and one MMLU-Pro missing-parameter question. The visible inputs did not establish whether retrieval was necessary. The uncertainty was not converted into false labels. Strict view access rejects partial-unknown and bounded-exhausted cases. These counts concern the internal 1,803 panel; public task-content availability is separately recorded per case.

## Schema, safety and grading scope

- Each case Parquet is a complete record containing its task input, original prepared worker prompt/hash, grading reference/contract, source, license, split and available annotations. No query/label-table join is required.
- `router_input_json`: task state and question, with its backend tool registry. Backend tool options are distinct from model/effort candidates.
- `prepared_worker_prompt`: authoritative worker input; its SHA256 is checked on export. Original task inputs are not rewritten to hide host paths: nonportable host-path tasks are withheld instead.
- `grader_spec_json`: evaluator-only native reference/checks. It is never exposed by safe router getters. Grader host/pipeline references are replaced by opaque `external-asset-reference` IDs; original spec hashes remain recorded. These IDs are not downloadable content hashes.
- `source_task_id` and minimal `source_provenance_json`: original source identity and retained revisions. Revision information missing from the parent is left missing. A normalized-parent hash is not a substitute for a missing upstream raw-source revision.
- `task_group_id` / `native_task_identity`: stable SHA256 aliases preserving original component/task equivalence and evaluation roles.
- `annotations_json`: annotation facts, tags, demands and source witnesses, without private collection proofs. `routing_views_json`: eight already-qualified safe views, present only in strict matched cases.
- `source_license`: per-source data declaration. Licenses are mixed, not uniformly MIT or CC-BY. Auxiliary conformance/EM/F1 metrics remain distinct from primary task success.

Original sources were normalized with native/source readback, task-repeat and split checks, original-label recovery, deterministic choice-order repairs and source-specific controls. This publication preserves original worker strings/hashes and qualified routing view contents. It deliberately omits account data, credentials, raw provider logs, cached worker answers, private financial ledgers and local filesystem proof bundles.

This repository supplies data, integrity checks and safe loading. It does not bundle every native grader/runtime. SQL execution needs upstream databases; spreadsheets need original workbooks and evaluator dependencies; semantic rubric scoring still needs the frozen response-bound judging method and candidate responses. Source contracts alone do not establish full semantic success. Spreadsheet scored-cell checks do not certify every formatting/formula detail; code tests are not a proof of universal correctness. See [asset locations](docs/ASSETS.json) and the original publisher runtimes. Do not interpret an unavailable grader as a failing model answer.

## Original sources and licensing

**This is a source-by-source publication inventory, not a blanket relicense.** All 66 normalized source labels from the internal ready catalogue are listed below; derived phase variants share upstream parents and are not independent new datasets. The machine-readable source table is [`sources.json`](data/releases/2026.11.27/sources.json).

Licenses were checked against publisher dataset metadata and, where identified, pinned publisher README declarations on 2026-11-27. Data and code scopes are separate. “Not declared” means no declaration was established by the checked evidence, not a claim that no license exists anywhere. An accessible download does not itself establish redistribution permission. Repository-only, custom, noncommercial, missing-scope and mixed-third-party sources are metadata-only in this edition unless explicitly cleared by its publication policy. These are publication holds, separate from the 89 annotation exclusions.

| Normalized source / upstream | Internal rows | Public rows | Data declaration | Code declaration | Publication |
| --- | --- | --- | --- | --- | --- |
| [ag_news](https://huggingface.co/datasets/fancyzhx/ag_news) | 300 | 0 | [unknown](https://huggingface.co/datasets/fancyzhx/ag_news) | not separately assessed | metadata_only |
| [aime2025](https://huggingface.co/datasets/math-ai/aime25) | 30 | 0 | [apache-2.0](https://huggingface.co/datasets/math-ai/aime25) | not separately assessed | metadata_only |
| [anli](https://huggingface.co/datasets/facebook/anli) | 300 | 0 | [cc-by-nc-4.0](https://huggingface.co/datasets/facebook/anli) | not separately assessed | metadata_only |
| [appworld_completion_readiness](https://github.com/StonyBrookNLP/appworld) | 9 | 0 | [custom split licensing / dataset conditions require review](https://github.com/StonyBrookNLP/appworld) | Apache-2.0 (public code) | metadata_only |
| [arc_challenge](https://huggingface.co/datasets/allenai/ai2_arc) | 261 | 261 | [cc-by-sa-4.0](https://huggingface.co/datasets/allenai/ai2_arc) | not separately assessed | included |
| [arc_crm_native_preflight](https://github.com/Arc-Computer/CL-Bench) | 56 | 0 | [not established for data](https://github.com/Arc-Computer/CL-Bench) | MIT | metadata_only |
| [arc_easy](https://huggingface.co/datasets/allenai/ai2_arc) | 300 | 300 | [cc-by-sa-4.0](https://huggingface.co/datasets/allenai/ai2_arc) | not separately assessed | included |
| [banking77](https://huggingface.co/datasets/legacy-datasets/banking77) | 300 | 300 | [cc-by-4.0](https://huggingface.co/datasets/legacy-datasets/banking77) | not separately assessed | included |
| [bbh](https://huggingface.co/datasets/lukaemon/bbh) | 149 | 0 | [not declared](https://huggingface.co/datasets/lukaemon/bbh) | not separately assessed | metadata_only |
| [bfcl](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) | 2635 | 2635 | [apache-2.0](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) | not separately assessed | included |
| [bigcodebench](https://huggingface.co/datasets/bigcode/bigcodebench) | 91 | 91 | [apache-2.0](https://huggingface.co/datasets/bigcode/bigcodebench) | not separately assessed | included |
| [commonsense_qa](https://huggingface.co/datasets/tau/commonsense_qa) | 299 | 299 | [mit](https://huggingface.co/datasets/tau/commonsense_qa) | not separately assessed | included |
| constructed_decision_checks_v1 | 108 | 0 | not assigned for public redistribution | original implementation | metadata_only |
| [coqa](https://huggingface.co/datasets/stanfordnlp/coqa) | 300 | 0 | [other](https://huggingface.co/datasets/stanfordnlp/coqa) | not separately assessed | metadata_only |
| [finqa_official](https://github.com/czyssrs/FinQA) | 1970 | 0 | [not established for data](https://github.com/czyssrs/FinQA) | MIT | metadata_only |
| [gdpval_financial_checkpoints](https://huggingface.co/datasets/openai/gdpval) | 1 | 0 | [not declared](https://huggingface.co/datasets/openai/gdpval) | not separately assessed | metadata_only |
| [gdpval_professional_checkpoints](https://huggingface.co/datasets/openai/gdpval) | 3 | 0 | [not declared](https://huggingface.co/datasets/openai/gdpval) | not separately assessed | metadata_only |
| [glaive_fc](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2) | 173 | 173 | [apache-2.0](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2) | not separately assessed | included |
| [gsm8k](https://huggingface.co/datasets/openai/gsm8k) | 296 | 296 | [mit](https://huggingface.co/datasets/openai/gsm8k) | not separately assessed | included |
| [gsm8k_arithmetic_recovery](https://huggingface.co/datasets/openai/gsm8k) | 125 | 125 | [mit](https://huggingface.co/datasets/openai/gsm8k) | not separately assessed | included |
| [gsm8k_bounded_plan](https://huggingface.co/datasets/openai/gsm8k) | 76 | 76 | [mit](https://huggingface.co/datasets/openai/gsm8k) | not separately assessed | included |
| [hellaswag](https://huggingface.co/datasets/Rowan/hellaswag) | 284 | 0 | [not declared](https://huggingface.co/datasets/Rowan/hellaswag) | not separately assessed | metadata_only |
| [hendrycks_math](https://huggingface.co/datasets/EleutherAI/hendrycks_math) | 220 | 220 | [mit](https://huggingface.co/datasets/EleutherAI/hendrycks_math) | not separately assessed | included |
| [hotpotqa](https://huggingface.co/datasets/hotpotqa/hotpot_qa) | 10 | 0 | [not declared](https://huggingface.co/datasets/hotpotqa/hotpot_qa) | not separately assessed | metadata_only |
| [humanevalplus](https://huggingface.co/datasets/evalplus/humanevalplus) | 163 | 163 | [apache-2.0](https://huggingface.co/datasets/evalplus/humanevalplus) | not separately assessed | included |
| [ifbench](https://huggingface.co/datasets/allenai/IFBench_test) | 261 | 0 | [not declared](https://huggingface.co/datasets/allenai/IFBench_test) | not separately assessed | metadata_only |
| [ifeval](https://huggingface.co/datasets/google/IFEval) | 532 | 532 | [apache-2.0](https://huggingface.co/datasets/google/IFEval) | not separately assessed | included |
| [imdb](https://huggingface.co/datasets/stanfordnlp/imdb) | 299 | 0 | [other](https://huggingface.co/datasets/stanfordnlp/imdb) | not separately assessed | metadata_only |
| [legalbench](https://huggingface.co/datasets/nguha/legalbench) | 225 | 0 | [cc-by-4.0](https://huggingface.co/datasets/nguha/legalbench) | not separately assessed | metadata_only |
| [llmrouterbench](https://huggingface.co/datasets/NPULH/LLMRouterBench) | 12436 | 0 | [not declared](https://huggingface.co/datasets/NPULH/LLMRouterBench) | not separately assessed | metadata_only |
| [mbpp](https://huggingface.co/datasets/google-research-datasets/mbpp) | 286 | 286 | [cc-by-4.0](https://huggingface.co/datasets/google-research-datasets/mbpp) | not separately assessed | included |
| [mbpp_coding_recovery](https://huggingface.co/datasets/google-research-datasets/mbpp) | 47 | 47 | [cc-by-4.0](https://huggingface.co/datasets/google-research-datasets/mbpp) | not separately assessed | included |
| [medmcqa](https://huggingface.co/datasets/openlifescienceai/medmcqa) | 300 | 300 | [apache-2.0](https://huggingface.co/datasets/openlifescienceai/medmcqa) | not separately assessed | included |
| [medqa](https://huggingface.co/datasets/openlifescienceai/medqa) | 300 | 0 | [not declared](https://huggingface.co/datasets/openlifescienceai/medqa) | not separately assessed | metadata_only |
| [mmlu_pro](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) | 298 | 298 | [mit](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) | Apache-2.0 | included |
| [naturalplan_calendar](https://github.com/google-deepmind/natural-plan) | 3000 | 3000 | [cc-by-4.0](https://github.com/google-deepmind/natural-plan/blob/ca76db336072ff8931db43bc1ca8d381038cf073/README.md) | Apache-2.0 | included |
| [naturalplan_meeting](https://github.com/google-deepmind/natural-plan) | 3000 | 3000 | [cc-by-4.0](https://github.com/google-deepmind/natural-plan/blob/ca76db336072ff8931db43bc1ca8d381038cf073/README.md) | Apache-2.0 | included |
| [naturalplan_trip](https://github.com/google-deepmind/natural-plan) | 4800 | 4800 | [cc-by-4.0](https://github.com/google-deepmind/natural-plan/blob/ca76db336072ff8931db43bc1ca8d381038cf073/README.md) | Apache-2.0 | included |
| [office_mail_evidence](https://github.com/zlwang-cs/OfficeBench) | 6 | 0 | [not established for data](https://github.com/zlwang-cs/OfficeBench) | Apache-2.0 | metadata_only |
| [paws](https://huggingface.co/datasets/google-research-datasets/paws) | 300 | 0 | [other](https://huggingface.co/datasets/google-research-datasets/paws) | not separately assessed | metadata_only |
| [public_terminal_recovery_slice](https://github.com/harbor-framework/terminal-bench-2) | 5 | 0 | [not established for data](https://github.com/harbor-framework/terminal-bench-2) | not assessed | metadata_only |
| [pubmedqa](https://huggingface.co/datasets/qiaojin/PubMedQA) | 300 | 300 | [mit](https://huggingface.co/datasets/qiaojin/PubMedQA) | not separately assessed | included |
| [qasper_research_phase_extension](https://huggingface.co/datasets/allenai/qasper) | 2998 | 2998 | [cc-by-4.0](https://huggingface.co/datasets/allenai/qasper) | not separately assessed | included |
| [qasper_research_planning](https://huggingface.co/datasets/allenai/qasper) | 1580 | 1580 | [cc-by-4.0](https://huggingface.co/datasets/allenai/qasper) | not separately assessed | included |
| [qmsum_compaction](https://github.com/Yale-LILY/QMSum) | 394 | 0 | [not established for data](https://github.com/Yale-LILY/QMSum) | MIT (repository) | metadata_only |
| [routerbench_items](https://huggingface.co/datasets/withmartian/routerbench) | 34128 | 0 | [not declared](https://huggingface.co/datasets/withmartian/routerbench) | not separately assessed | metadata_only |
| [searchqa](https://github.com/mrqa/MRQA-Shared-Task-2019) | 16973 | 0 | [not established for data](https://github.com/mrqa/MRQA-Shared-Task-2019) | not assessed | metadata_only |
| [spider](https://huggingface.co/datasets/xlangai/spider) | 7705 | 7705 | [cc-by-sa-4.0](https://huggingface.co/datasets/xlangai/spider) | not separately assessed | included |
| [spider_recovery](https://huggingface.co/datasets/xlangai/spider) | 117 | 117 | [cc-by-sa-4.0](https://huggingface.co/datasets/xlangai/spider) | not separately assessed | included |
| [spreadsheetbench_verified](https://github.com/RUCKBReasoning/SpreadsheetBench) | 789 | 789 | [cc-by-sa-4.0](https://github.com/RUCKBReasoning/SpreadsheetBench/blob/49b73a94775fb489063f60ca1865e3a650079a79/README.md) | CC-BY-SA-4.0 (project declaration) | included |
| [sst2](https://huggingface.co/datasets/stanfordnlp/sst2) | 300 | 0 | [unknown](https://huggingface.co/datasets/stanfordnlp/sst2) | not separately assessed | metadata_only |
| [swe_verified_coding_gather](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | 64 | 0 | [not declared](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | not separately assessed | metadata_only |
| [swe_verified_coding_planning](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | 150 | 0 | [not declared](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | not separately assessed | metadata_only |
| [swegym_openhands_handoff](https://huggingface.co/datasets/SWE-Gym/OpenHands-Sampled-Trajectories) | 3 | 0 | [not declared](https://huggingface.co/datasets/SWE-Gym/OpenHands-Sampled-Trajectories) | not separately assessed | metadata_only |
| synthetic | 6 | 0 | not assigned for public redistribution | original implementation | metadata_only |
| [tatqa_checkpoint_proposal](https://github.com/NExTplusplus/TAT-QA) | 2596 | 2596 | [cc-by-4.0](https://github.com/NExTplusplus/TAT-QA/blob/870accc41953dcde885aabeb963d94aabdc0fbc3/README.md) | MIT | included |
| [tatqa_native](https://github.com/NExTplusplus/TAT-QA) | 12854 | 12854 | [cc-by-4.0](https://github.com/NExTplusplus/TAT-QA/blob/870accc41953dcde885aabeb963d94aabdc0fbc3/README.md) | MIT | included |
| [tau2_cancellation_checkpoint](https://github.com/sierra-research/tau2-bench) | 24 | 0 | [not established for data](https://github.com/sierra-research/tau2-bench) | MIT | metadata_only |
| [tau2_multi_operation_checkpoint](https://github.com/sierra-research/tau2-bench) | 42 | 0 | [not established for data](https://github.com/sierra-research/tau2-bench) | MIT | metadata_only |
| [terminal_bench_calendar_checkpoints](https://github.com/harbor-framework/terminal-bench-2) | 3 | 0 | [not established for data](https://github.com/harbor-framework/terminal-bench-2) | not assessed | metadata_only |
| [terminal_bench_regex_checkpoints](https://github.com/harbor-framework/terminal-bench-2) | 2 | 0 | [not established for data](https://github.com/harbor-framework/terminal-bench-2) | not assessed | metadata_only |
| [theagentcompany](https://github.com/TheAgentCompany/TheAgentCompany) | 9 | 0 | [not established for data](https://github.com/TheAgentCompany/TheAgentCompany) | MIT | metadata_only |
| [trivia_qa](https://huggingface.co/datasets/mandarjoshi/trivia_qa) | 159 | 0 | [not declared](https://huggingface.co/datasets/mandarjoshi/trivia_qa) | not separately assessed | metadata_only |
| [truthful_qa](https://huggingface.co/datasets/truthfulqa/truthful_qa) | 300 | 300 | [apache-2.0](https://huggingface.co/datasets/truthfulqa/truthful_qa) | not separately assessed | included |
| [winogrande](https://huggingface.co/datasets/allenai/winogrande) | 285 | 0 | [not declared](https://huggingface.co/datasets/allenai/winogrande) | not separately assessed | metadata_only |
| [xroutebench](https://huggingface.co/datasets/ulab-ai/xRouteBench) | 8429 | 0 | [not declared](https://huggingface.co/datasets/ulab-ai/xRouteBench) | not separately assessed | metadata_only |

Important scope distinctions:

- **NaturalPlan:** data/materials CC-BY-4.0; software Apache-2.0, explicitly separated by the pinned README.
- **TAT-QA:** dataset CC-BY-4.0; repository code MIT. Its data must not be relabeled MIT just because `LICENSE` covers software.
- **SpreadsheetBench:** the pinned project README declares CC-BY-SA-4.0; retain attribution, share-alike obligations and the upstream workbook/evaluator provenance.
- **MMLU-Pro:** HF data card declares MIT; GitHub code LICENSE is Apache-2.0. Both statements/notices are retained with their scopes.
- **FinQA, CL-Bench, Tau2 and TheAgentCompany:** repository MIT declarations are recorded, while data/material scope remains under review for this publication. OfficeBench code Apache-2.0 does not establish redistribution rights for underlying mail. AppWorld has split/custom dataset licensing, separate from its public code license.
- **QMSum:** the repository has an MIT notice; underlying meeting-material conditions remain under review here. RouterBench, LLMRouterBench and xRouteBench aggregate other benchmarks; no single wrapper/evaluator license is assumed to clear all embedded questions. LegalBench has source-specific task materials. AIME mirror tags do not establish original competition-problem rights.
- **Missing/custom/research-limited sources:** metadata only. Their absence from data shards is not a statement that they are permanently undistributable. A future license-cleared edition can add them without changing this version.

Retain original source attribution and applicable notices when reusing rows, including restrictions or share-alike requirements. Link to the upstream source and its license; indicate our normalization, phase construction, input-order repairs, annotation additions and publication projection as modifications. New loader/export code and new documentation are MIT; source-derived text and annotations retain the applicable upstream terms. Copies of standard licenses and available upstream notices are in [`licenses/`](licenses/). See [publisher metadata](docs/publisher-license-metadata.json) and [pinned data/code declarations](docs/pinned-data-license-evidence.json). This inventory does not grant rights that an upstream publisher did not possess.

## Limitations and versioning

This is an offline checkpoint dataset. Sparse/absent public office, CRM, terminal and some perception/enterprise families do not support domain-wide claims. Most rows are produce-stage tasks. The public cohort is conditional on annotation quality, licensing and portability, not an unbiased reproduction of the internal 1,803 panel. Public benchmark origins do not establish freedom from pretraining contamination.

Full-visible-context annotations do not establish hidden/unseen-context generalization. Model context/modality/tool eligibility is candidate-specific. No actual provider cache hits, TTLs, billed prices, online extractor quality, router latency, task completion cost or powered noninferiority result is established by these files. Rate cards and programmatically generated cache scenarios are external inputs. Missing/disputed worker grades remain unknown.

This edition lives in `data/releases/2026.11.27/` and is pinned by its file manifest and Git tag. Future corrections get a new version and new data paths; published editions and older repositories are not overwritten. See [version policy](docs/VERSIONING.md). `scripts/export_public.py` reproduces the publication projection from the hash-bound normalized parent and qualified views; it is not a complete raw-source downloader or a replacement for the original native qualification environment. Readers need only the public files and the loader.

## Citation

Please cite the original datasets and papers linked in the source inventory, in addition to this collection. This collection does not replace credit owed to original creators.

```bibtex
@misc{router_policy_dataset_2026_11_27,
  author = {lmathia2},
  title = {Router Policy Dataset: Version 2026.11.27},
  year = {2026},
  howpublished = {\url{https://github.com/lmathia2/router-policy-dataset}},
  note = {Version 2026.11.27; per-source licenses and publication subset documented in the dataset card}
}
```
