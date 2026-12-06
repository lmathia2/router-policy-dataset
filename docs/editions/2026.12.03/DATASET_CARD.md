---
license: other
license_name: mixed-source-licenses
license_link: DATASET_CARD.md#original-sources-and-licensing
language: [en]
pretty_name: Router Policy Dataset 2026.12.03
---

# Router Policy Dataset — 2026.12.03

A new, versioned publication edition for **offline model–reasoning-effort routing** and pre-call decision-model research. It is a publication projection of the newer normalized and annotated dataset, not an overwrite of earlier files or the separate `router-policy-bench` repository. Tag: **`v2026.12.03`**.

## Scope and numbers

| Scope | Cases |
| --- | ---: |
| Public primary task-quality track | 52,070 |
| Public auxiliary native-metric track | 1,399 |
| Total disjoint published task cases | 53,469 |
| Legacy-protocol-qualified matched checkpoints (subset, not additive) | 3,237 |
| Qualified matched source worlds | 2,151 |

The release covers **17 task families**, all six phases, **56 normalized source labels**, and **38 upstream entries including our original constructed collection**. Main and auxiliary tracks are disjoint; matched is a subset. The historical 1,803-case panel dispositions remain inventoried, alongside 2,318 new campaign dispositions. The latter provide 2,184 qualified annotations and 134 explicit exclusions. Publication/licensing holds are separate.

## Published instances by original dataset source

Lineage rows include native-backed and explicitly constructed derivatives; task/world counts are not counts of original upstream tasks or real organizations. Counts below are from the actual files in this edition, not the larger local catalogue or upstream download sizes. A case is a checkpoint; distinct tasks and source worlds use the preserved identity/group aliases. Qualified matched cases have source-grounded annotations and all eight frozen views. They are already included in the case count.

| Source | Cases | Qualified matched | Development | Probe support | Locked test |
| --- | ---: | ---: | ---: | ---: | ---: |
| [https://github.com/Arc-Computer/CL-Bench](https://github.com/Arc-Computer/CL-Bench) | 956 | 847 | 450 | 150 | 356 |
| [https://github.com/NExTplusplus/TAT-QA](https://github.com/NExTplusplus/TAT-QA) | 15,450 | 74 | 4,383 | 3,058 | 8,009 |
| [https://github.com/RUCKBReasoning/SpreadsheetBench](https://github.com/RUCKBReasoning/SpreadsheetBench) | 789 | 117 | 396 | 155 | 238 |
| [https://github.com/TheAgentCompany/TheAgentCompany](https://github.com/TheAgentCompany/TheAgentCompany) | 9 | 3 | 0 | 0 | 9 |
| [https://github.com/Yale-LILY/QMSum](https://github.com/Yale-LILY/QMSum) | 334 | 62 | 220 | 48 | 66 |
| [https://github.com/czyssrs/FinQA](https://github.com/czyssrs/FinQA) | 1,970 | 10 | 1,575 | 0 | 395 |
| [https://github.com/google-deepmind/natural-plan](https://github.com/google-deepmind/natural-plan) | 10,800 | 190 | 6,435 | 2,148 | 2,217 |
| [https://github.com/harbor-framework/terminal-bench-2](https://github.com/harbor-framework/terminal-bench-2) | 10 | 3 | 1 | 0 | 9 |
| [https://github.com/sierra-research/tau2-bench](https://github.com/sierra-research/tau2-bench) | 66 | 11 | 51 | 0 | 15 |
| [https://github.com/zlwang-cs/OfficeBench](https://github.com/zlwang-cs/OfficeBench) | 924 | 845 | 450 | 150 | 324 |
| [https://huggingface.co/datasets/EleutherAI/hendrycks_math](https://huggingface.co/datasets/EleutherAI/hendrycks_math) | 220 | 0 | 164 | 20 | 36 |
| [https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) | 298 | 0 | 244 | 27 | 27 |
| [https://huggingface.co/datasets/allenai/IFBench_test](https://huggingface.co/datasets/allenai/IFBench_test) | 261 | 0 | 172 | 30 | 59 |
| [https://huggingface.co/datasets/allenai/ai2_arc](https://huggingface.co/datasets/allenai/ai2_arc) | 561 | 1 | 443 | 46 | 72 |
| [https://huggingface.co/datasets/allenai/qasper](https://huggingface.co/datasets/allenai/qasper) | 4,578 | 146 | 2,611 | 816 | 1,151 |
| [https://huggingface.co/datasets/allenai/winogrande](https://huggingface.co/datasets/allenai/winogrande) | 285 | 1 | 206 | 22 | 57 |
| [https://huggingface.co/datasets/bigcode/bigcodebench](https://huggingface.co/datasets/bigcode/bigcodebench) | 91 | 20 | 64 | 10 | 17 |
| [https://huggingface.co/datasets/evalplus/humanevalplus](https://huggingface.co/datasets/evalplus/humanevalplus) | 163 | 35 | 119 | 11 | 33 |
| [https://huggingface.co/datasets/facebook/anli](https://huggingface.co/datasets/facebook/anli) | 300 | 9 | 213 | 33 | 54 |
| [https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2) | 173 | 1 | 135 | 11 | 27 |
| [https://huggingface.co/datasets/google-research-datasets/mbpp](https://huggingface.co/datasets/google-research-datasets/mbpp) | 333 | 62 | 226 | 44 | 63 |
| [https://huggingface.co/datasets/google-research-datasets/paws](https://huggingface.co/datasets/google-research-datasets/paws) | 300 | 8 | 212 | 30 | 58 |
| [https://huggingface.co/datasets/google/IFEval](https://huggingface.co/datasets/google/IFEval) | 532 | 0 | 360 | 69 | 103 |
| [https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) | 2,635 | 125 | 1,837 | 279 | 519 |
| [https://huggingface.co/datasets/hotpotqa/hotpot_qa](https://huggingface.co/datasets/hotpotqa/hotpot_qa) | 510 | 494 | 157 | 51 | 302 |
| [https://huggingface.co/datasets/legacy-datasets/banking77](https://huggingface.co/datasets/legacy-datasets/banking77) | 300 | 8 | 217 | 31 | 52 |
| [https://huggingface.co/datasets/lukaemon/bbh](https://huggingface.co/datasets/lukaemon/bbh) | 149 | 0 | 107 | 13 | 29 |
| [https://huggingface.co/datasets/nguha/legalbench](https://huggingface.co/datasets/nguha/legalbench) | 225 | 1 | 163 | 24 | 38 |
| [https://huggingface.co/datasets/openai/gsm8k](https://huggingface.co/datasets/openai/gsm8k) | 497 | 4 | 349 | 29 | 119 |
| [https://huggingface.co/datasets/openlifescienceai/medmcqa](https://huggingface.co/datasets/openlifescienceai/medmcqa) | 300 | 1 | 213 | 27 | 60 |
| [https://huggingface.co/datasets/openlifescienceai/medqa](https://huggingface.co/datasets/openlifescienceai/medqa) | 300 | 1 | 220 | 20 | 60 |
| [https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | 209 | 32 | 171 | 0 | 38 |
| [https://huggingface.co/datasets/qiaojin/PubMedQA](https://huggingface.co/datasets/qiaojin/PubMedQA) | 300 | 1 | 216 | 27 | 57 |
| [https://huggingface.co/datasets/stanfordnlp/coqa](https://huggingface.co/datasets/stanfordnlp/coqa) | 106 | 0 | 98 | 4 | 4 |
| [https://huggingface.co/datasets/tau/commonsense_qa](https://huggingface.co/datasets/tau/commonsense_qa) | 299 | 0 | 204 | 23 | 72 |
| [https://huggingface.co/datasets/truthfulqa/truthful_qa](https://huggingface.co/datasets/truthfulqa/truthful_qa) | 300 | 41 | 204 | 41 | 55 |
| [https://huggingface.co/datasets/xlangai/spider](https://huggingface.co/datasets/xlangai/spider) | 7,822 | 76 | 4,731 | 1,259 | 1,832 |
| original constructed checkpoint collection | 114 | 8 | 0 | 38 | 76 |

See [the complete source coverage report](docs/SOURCE_COUNTS.md) for every normalized variant, distinct task/world definitions and split counts. Download [source-level CSV](data/releases/2026.12.03/source-counts.csv) or [upstream-level CSV](data/releases/2026.12.03/upstream-counts.csv). Split columns partition cases; distinct identities/worlds are not necessarily additive across variants. Every published source now has locked-test cases under the [new grouped split protocol](docs/SPLITS.md). Original single-world CL-Bench/OfficeBench subsets remain test-only; their procedural expansions have independent constructed worlds in development, support and test. Previously exposed parent training cases require a fresh fit before evaluating this split.

## Intended evaluation

A router receives a task's pre-call state/question plus caller-supplied eligible `(model version, reasoning effort)` candidates, evidence/cards, a rate card and optional simulated cache scenario. It ranks candidate IDs; it does not answer the worker task itself. Use the authoritative evaluation splits: fit/calibrate on development and designated support data, freeze the router and policy, then evaluate locked test. The original source split is preserved separately and does not replace the evaluation split. Later candidate responses must be graded against the task-specific native contract to establish model/effort quality. This release contains no new worker-response matrix, model ranking ground truth, measured router savings or end-to-end agent results.

The matched track retains all four legacy-protocol source-qualified representations (`prompt_only`, `raw_history`, `typed_state`, `typed_state_judgments`) × phase off/on. Every exported view matches its original frozen view hash. View selection uses identical public case IDs. State/demand annotations comprise source-cited facts, eight operation tags and fifteen demand levels. They are precomputed teacher/oracle features; a deployed extractor must be evaluated and charged separately.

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
- `task_group_id` / `native_task_identity`: stable SHA256 aliases preserving original source-world equivalence. Spider native task aliases now include original source_split to prevent integer-index collisions. `split_component_id` records the stricter related-input union used for the new evaluation roles.
- `annotations_json`: annotation facts, tags, demands and source witnesses, without private collection proofs. `routing_views_json`: eight already-qualified safe views, present only in strict matched cases.
- `source_license`: per-source data declaration. Licenses are mixed, not uniformly MIT or CC-BY. Auxiliary conformance/EM/F1 metrics remain distinct from primary task success.

Original sources were normalized with native/source readback, task-repeat and split checks, original-label recovery, deterministic choice-order repairs and source-specific controls. This publication preserves original worker strings/hashes and qualified routing view contents. The parent 2026.11.28 protocol moved 599 cases and corrected Spider aliases. The preceding 2026.11.28.1 edition added 2,318 cases. This native-message edition preserves all 53,469 public case IDs, splits and legacy worker/grader/view payloads while adding typed messages and protocol-specific eligibility fields. See [expansion scope and provenance](docs/EXPANSION.md). See the full split protocol and its historical-exposure limitation before evaluation. It deliberately omits account data, credentials, raw provider logs, cached worker answers, private financial ledgers and local filesystem proof bundles.

This repository supplies data, integrity checks and safe loading. It does not bundle every native grader/runtime. SQL execution needs upstream databases; spreadsheets need original workbooks and evaluator dependencies; semantic rubric scoring still needs the frozen response-bound judging method and candidate responses. Source contracts alone do not establish full semantic success. Spreadsheet scored-cell checks do not certify every formatting/formula detail; code tests are not a proof of universal correctness. See [asset locations](docs/ASSETS.json) and the original publisher runtimes. Do not interpret an unavailable grader as a failing model answer.

## Expansion and evidence tiers

This edition adds 900 constructed CL-Bench-derived preflight cases, 900 constructed office cases, 18 native-workbook-derived cases and 500 original HotpotQA grounded questions. Synthetic graphs/records are **explicitly constructed**, not additional original organizations or upstream agent tasks. The HotpotQA additions use native annotation matching in the auxiliary track; they do not establish exhaustive semantic correctness. New worker labels/graders are source- or program-verified; independent state/demand annotations and the eight-view qualification panel remain unchanged at 1,053 cases. Report native-backed and procedural performance separately. See [the exact expansion report and commands](docs/EXPANSION.md).

## Original sources and licensing

This is a mixed-license collection, not a blanket relicense. Source content included in this public edition is counted above. The inventory below includes every local prepared source, including held sources whose task content is absent from this release. **Frozen parent catalogue cases** is the prior prepared local catalogue count; new additive sources have no rows in that frozen parent. **Included cases** is the actual count in this edition. Zero means the source task content is excluded, not merely unannotated.

The completed review searched original publisher cards, repository notices, data-specific declarations, per-task licenses and author clarifications. A completed search does not imply permission was found. Exact decisions and evidence are in [the license review](docs/license-review.json); the edition-bound inventory is [sources.json](data/releases/2026.12.03/sources.json). Original notices and applicable license texts are in [licenses](licenses/).

**Usage restrictions:** ANLI is CC-BY-NC-4.0 (noncommercial only). IFBench retains ODC-BY-1.0 and its publisher's stated research/education context and Responsible Use Guidelines. Embedded SWE repository excerpts retain their original licenses, including Pylint GPL terms; they are not all MIT. Filter by source and consult [SWE source notices](licenses/swe-source-notices.json) and [NOTICE](NOTICE.md) before reuse.

Tau2 is MIT; Terminal-Bench is Apache-2.0. Both are included where their source inputs pass portability checks. FinQA, MedQA, BIG-Bench-Hard, WinoGrande, OfficeBench's selected authored example mail, TheAgentCompany and selected LegalBench/CoQA/QMSum material are now included with the recorded notices. CL-Bench's pinned README explicitly declares MIT but its referenced license file is absent; the evidence limitation remains documented.

Only CoQA's literature/Wikipedia domains and QMSum's exact transcript-matched Academic/ICSI and Product/AMI records are cleared here. Other domains remain held. LegalBench's selected abercrombie/hearsay/diversity_1 rows each have explicit CC-BY-4.0 task declarations. These decisions do not license the entirety of those upstream collections.

AppWorld's bundle-derived plaintext is excluded because the publisher requires encrypted redistribution. LLMRouterBench's author allows noncommercial academic use but did not establish a public-mirroring grant in the checked evidence. Other unresolved collection, embedded-text and original-problem rights are recorded individually; access to a download or MIT evaluator code is not treated as a data redistribution grant.

| Source / upstream | Frozen parent catalogue cases | Included cases | Qualified matched | Data declaration | Review disposition |
| --- | ---: | ---: | ---: | --- | --- |
| [ag_news](https://huggingface.co/datasets/fancyzhx/ag_news) | 300 | 0 | 0 | [unknown](https://groups.di.unipi.it/~gulli/AG_corpus_of_news_articles.html) | unresolved_custom_corpus_terms |
| [aime2025](https://huggingface.co/datasets/math-ai/aime25) | 30 | 0 | 0 | [apache-2.0](https://huggingface.co/datasets/math-ai/aime25) | unresolved_original_problem_rights |
| [anli](https://huggingface.co/datasets/facebook/anli) | 300 | 300 | 9 | [cc-by-nc-4.0](https://github.com/facebookresearch/anli/blob/main/README.md) | cleared_with_conditions |
| [appworld_completion_readiness](https://github.com/StonyBrookNLP/appworld) | 9 | 0 | 0 | [custom split licensing / dataset conditions require review](https://github.com/StonyBrookNLP/appworld#license) | known_encrypted_redistribution_requirement |
| [arc_challenge](https://huggingface.co/datasets/allenai/ai2_arc) | 261 | 261 | 1 | [cc-by-sa-4.0](https://huggingface.co/datasets/allenai/ai2_arc) | publisher_declaration_retained |
| [arc_crm_native_preflight](https://github.com/Arc-Computer/CL-Bench) | 56 | 56 | 1 | [mit](https://github.com/Arc-Computer/CL-Bench/blob/5bf1dc5b07dd941e30bbbfdee2bf03b8c7bb93c3/README.md) | cleared_with_conditions |
| [arc_easy](https://huggingface.co/datasets/allenai/ai2_arc) | 300 | 300 | 0 | [cc-by-sa-4.0](https://huggingface.co/datasets/allenai/ai2_arc) | publisher_declaration_retained |
| [banking77](https://huggingface.co/datasets/legacy-datasets/banking77) | 300 | 300 | 8 | [cc-by-4.0](https://huggingface.co/datasets/legacy-datasets/banking77) | publisher_declaration_retained |
| [bbh](https://huggingface.co/datasets/lukaemon/bbh) | 149 | 149 | 0 | [mit](https://github.com/suzgunmirac/BIG-Bench-Hard/blob/main/LICENSE) | cleared_with_conditions |
| [bfcl](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) | 2635 | 2635 | 125 | [apache-2.0](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) | publisher_declaration_retained |
| [bigcodebench](https://huggingface.co/datasets/bigcode/bigcodebench) | 91 | 91 | 20 | [apache-2.0](https://huggingface.co/datasets/bigcode/bigcodebench) | publisher_declaration_retained |
| [commonsense_qa](https://huggingface.co/datasets/tau/commonsense_qa) | 299 | 299 | 0 | [mit](https://huggingface.co/datasets/tau/commonsense_qa) | publisher_declaration_retained |
| constructed_decision_checks_v1 | 108 | 108 | 8 | [cc-by-4.0](https://github.com/lmathia2/router-policy-dataset/blob/main/NOTICE.md) | original_collection_license_assigned |
| [coqa](https://huggingface.co/datasets/stanfordnlp/coqa) | 300 | 106 | 0 | [cc-by-sa-4.0](https://github.com/stanfordnlp/coqa/blob/master/README.md) | cleared_with_conditions |
| [finqa_official](https://github.com/czyssrs/FinQA) | 1970 | 1970 | 10 | [mit](https://github.com/czyssrs/FinQA/blob/0f16e2867befa6840783e58be38c9efb9229d742/LICENSE) | cleared_with_conditions |
| [gdpval_financial_checkpoints](https://huggingface.co/datasets/openai/gdpval) | 1 | 0 | 0 | [not declared](https://huggingface.co/datasets/openai/gdpval) | unresolved_data_rights |
| [gdpval_professional_checkpoints](https://huggingface.co/datasets/openai/gdpval) | 3 | 0 | 0 | [not declared](https://huggingface.co/datasets/openai/gdpval) | unresolved_data_rights |
| [glaive_fc](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2) | 173 | 173 | 1 | [apache-2.0](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2) | publisher_declaration_retained |
| [gsm8k](https://huggingface.co/datasets/openai/gsm8k) | 296 | 296 | 2 | [mit](https://huggingface.co/datasets/openai/gsm8k) | publisher_declaration_retained |
| [gsm8k_arithmetic_recovery](https://huggingface.co/datasets/openai/gsm8k) | 125 | 125 | 1 | [mit](https://huggingface.co/datasets/openai/gsm8k) | publisher_declaration_retained |
| [gsm8k_bounded_plan](https://huggingface.co/datasets/openai/gsm8k) | 76 | 76 | 1 | [mit](https://huggingface.co/datasets/openai/gsm8k) | publisher_declaration_retained |
| [hellaswag](https://huggingface.co/datasets/Rowan/hellaswag) | 284 | 0 | 0 | [not declared](https://huggingface.co/datasets/Rowan/hellaswag) | unresolved_data_rights |
| [hendrycks_math](https://huggingface.co/datasets/EleutherAI/hendrycks_math) | 220 | 220 | 0 | [mit](https://huggingface.co/datasets/EleutherAI/hendrycks_math) | publisher_declaration_retained |
| [hotpotqa](https://huggingface.co/datasets/hotpotqa/hotpot_qa) | 10 | 10 | 0 | [cc-by-sa-4.0](https://github.com/hotpotqa/hotpot/blob/master/README.md) | cleared_with_conditions |
| [humanevalplus](https://huggingface.co/datasets/evalplus/humanevalplus) | 163 | 163 | 35 | [apache-2.0](https://huggingface.co/datasets/evalplus/humanevalplus) | publisher_declaration_retained |
| [ifbench](https://huggingface.co/datasets/allenai/IFBench_test) | 261 | 261 | 0 | [odc-by-1.0](https://github.com/allenai/IFBench/blob/main/README.md) | cleared_with_conditions |
| [ifeval](https://huggingface.co/datasets/google/IFEval) | 532 | 532 | 0 | [apache-2.0](https://huggingface.co/datasets/google/IFEval) | publisher_declaration_retained |
| [imdb](https://huggingface.co/datasets/stanfordnlp/imdb) | 299 | 0 | 0 | [other](https://ai.stanford.edu/~amaas/data/sentiment/) | unresolved_review_text_rights |
| [legalbench](https://huggingface.co/datasets/nguha/legalbench) | 225 | 225 | 1 | [cc-by-4.0](https://github.com/HazyResearch/legalbench/blob/main/tasks/hearsay/README.md) | cleared_with_conditions |
| [llmrouterbench](https://huggingface.co/datasets/NPULH/LLMRouterBench) | 12436 | 0 | 0 | [not declared](https://github.com/ynulihao/LLMRouterBench/issues/5#issuecomment-5424501508) | known_use_restriction_no_mirroring_grant |
| [mbpp](https://huggingface.co/datasets/google-research-datasets/mbpp) | 286 | 286 | 39 | [cc-by-4.0](https://huggingface.co/datasets/google-research-datasets/mbpp) | publisher_declaration_retained |
| [mbpp_coding_recovery](https://huggingface.co/datasets/google-research-datasets/mbpp) | 47 | 47 | 23 | [cc-by-4.0](https://huggingface.co/datasets/google-research-datasets/mbpp) | publisher_declaration_retained |
| [medmcqa](https://huggingface.co/datasets/openlifescienceai/medmcqa) | 300 | 300 | 1 | [apache-2.0](https://huggingface.co/datasets/openlifescienceai/medmcqa) | publisher_declaration_retained |
| [medqa](https://huggingface.co/datasets/openlifescienceai/medqa) | 300 | 300 | 1 | [mit](https://github.com/jind11/MedQA/blob/master/LICENSE) | cleared_with_conditions |
| [mmlu_pro](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) | 298 | 298 | 0 | [mit](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) | publisher_declaration_retained |
| [naturalplan_calendar](https://github.com/google-deepmind/natural-plan) | 3000 | 3000 | 23 | [cc-by-4.0](https://github.com/google-deepmind/natural-plan/blob/ca76db336072ff8931db43bc1ca8d381038cf073/README.md) | publisher_declaration_retained |
| [naturalplan_meeting](https://github.com/google-deepmind/natural-plan) | 3000 | 3000 | 128 | [cc-by-4.0](https://github.com/google-deepmind/natural-plan/blob/ca76db336072ff8931db43bc1ca8d381038cf073/README.md) | publisher_declaration_retained |
| [naturalplan_trip](https://github.com/google-deepmind/natural-plan) | 4800 | 4800 | 39 | [cc-by-4.0](https://github.com/google-deepmind/natural-plan/blob/ca76db336072ff8931db43bc1ca8d381038cf073/README.md) | publisher_declaration_retained |
| [office_mail_evidence](https://github.com/zlwang-cs/OfficeBench) | 6 | 6 | 1 | [apache-2.0](https://github.com/zlwang-cs/OfficeBench/blob/b978b808667c32b52ce19a67ce1def1de9ae02b7/LICENSE) | cleared_with_conditions |
| [paws](https://huggingface.co/datasets/google-research-datasets/paws) | 300 | 300 | 8 | [LicenseRef-Google-PAWS](https://github.com/google-research-datasets/paws/blob/master/LICENSE) | cleared_with_conditions |
| [public_terminal_recovery_slice](https://github.com/harbor-framework/terminal-bench-2) | 5 | 5 | 1 | [apache-2.0](https://github.com/harbor-framework/terminal-bench-2/blob/2fd12b88aafdd04a52c298e3940bcb189f9766d6/LICENSE) | cleared_with_conditions |
| [pubmedqa](https://huggingface.co/datasets/qiaojin/PubMedQA) | 300 | 300 | 1 | [mit](https://huggingface.co/datasets/qiaojin/PubMedQA) | publisher_declaration_retained |
| [qasper_research_phase_extension](https://huggingface.co/datasets/allenai/qasper) | 2998 | 2998 | 64 | [cc-by-4.0](https://huggingface.co/datasets/allenai/qasper) | publisher_declaration_retained |
| [qasper_research_planning](https://huggingface.co/datasets/allenai/qasper) | 1580 | 1580 | 82 | [cc-by-4.0](https://huggingface.co/datasets/allenai/qasper) | publisher_declaration_retained |
| [qmsum_compaction](https://github.com/Yale-LILY/QMSum) | 394 | 334 | 62 | [MIT AND CC-BY-4.0](https://github.com/Yale-LILY/QMSum/blob/83d7768c1f2b4dfeb091385d3dc7e239b8e5bb7e/LICENSE) | cleared_selected_native_subsets |
| [routerbench_items](https://huggingface.co/datasets/withmartian/routerbench) | 34128 | 0 | 0 | [not declared](https://huggingface.co/datasets/withmartian/routerbench) | unresolved_collection_data_rights |
| [searchqa](https://github.com/mrqa/MRQA-Shared-Task-2019) | 16973 | 0 | 0 | [not established for data](https://github.com/mrqa/MRQA-Shared-Task-2019) | unresolved_embedded_source_rights |
| [spider](https://huggingface.co/datasets/xlangai/spider) | 7705 | 7705 | 60 | [cc-by-sa-4.0](https://huggingface.co/datasets/xlangai/spider) | publisher_declaration_retained |
| [spider_recovery](https://huggingface.co/datasets/xlangai/spider) | 117 | 117 | 16 | [cc-by-sa-4.0](https://huggingface.co/datasets/xlangai/spider) | publisher_declaration_retained |
| [spreadsheetbench_verified](https://github.com/RUCKBReasoning/SpreadsheetBench) | 789 | 789 | 117 | [cc-by-sa-4.0](https://github.com/RUCKBReasoning/SpreadsheetBench/blob/49b73a94775fb489063f60ca1865e3a650079a79/README.md) | publisher_declaration_retained |
| [sst2](https://huggingface.co/datasets/stanfordnlp/sst2) | 300 | 0 | 0 | [unknown](https://nlp.stanford.edu/sentiment/) | unresolved_review_text_rights |
| [swe_verified_coding_gather](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | 64 | 64 | 16 | [MIT AND LicenseRef-SWE-Upstream-Source-Notices](https://github.com/SWE-bench/SWE-bench/blob/main/LICENSE) | cleared_with_conditions |
| [swe_verified_coding_planning](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | 150 | 145 | 16 | [MIT AND LicenseRef-SWE-Upstream-Source-Notices](https://github.com/SWE-bench/SWE-bench/blob/main/LICENSE) | cleared_with_conditions |
| [swegym_openhands_handoff](https://huggingface.co/datasets/SWE-Gym/OpenHands-Sampled-Trajectories) | 3 | 0 | 0 | [not declared](https://huggingface.co/datasets/SWE-Gym/OpenHands-Sampled-Trajectories) | unresolved_external_trajectory_license |
| synthetic | 6 | 6 | 0 | [cc-by-4.0](https://github.com/lmathia2/router-policy-dataset/blob/main/NOTICE.md) | original_collection_license_assigned |
| [tatqa_checkpoint_proposal](https://github.com/NExTplusplus/TAT-QA) | 2596 | 2596 | 34 | [cc-by-4.0](https://github.com/NExTplusplus/TAT-QA/blob/870accc41953dcde885aabeb963d94aabdc0fbc3/README.md) | publisher_declaration_retained |
| [tatqa_native](https://github.com/NExTplusplus/TAT-QA) | 12854 | 12854 | 40 | [cc-by-4.0](https://github.com/NExTplusplus/TAT-QA/blob/870accc41953dcde885aabeb963d94aabdc0fbc3/README.md) | publisher_declaration_retained |
| [tau2_cancellation_checkpoint](https://github.com/sierra-research/tau2-bench) | 24 | 24 | 3 | [mit](https://github.com/sierra-research/tau2-bench/blob/c06b07dd7c4d4ec61ba6ff9bcdf0b15dd7ef36d4/LICENSE) | cleared_with_conditions |
| [tau2_multi_operation_checkpoint](https://github.com/sierra-research/tau2-bench) | 42 | 42 | 8 | [mit](https://github.com/sierra-research/tau2-bench/blob/c06b07dd7c4d4ec61ba6ff9bcdf0b15dd7ef36d4/LICENSE) | cleared_with_conditions |
| [terminal_bench_calendar_checkpoints](https://github.com/harbor-framework/terminal-bench-2) | 3 | 3 | 1 | [apache-2.0](https://github.com/harbor-framework/terminal-bench-2/blob/2fd12b88aafdd04a52c298e3940bcb189f9766d6/LICENSE) | cleared_with_conditions |
| [terminal_bench_regex_checkpoints](https://github.com/harbor-framework/terminal-bench-2) | 2 | 2 | 1 | [apache-2.0](https://github.com/harbor-framework/terminal-bench-2/blob/2fd12b88aafdd04a52c298e3940bcb189f9766d6/LICENSE) | cleared_with_conditions |
| [theagentcompany](https://github.com/TheAgentCompany/TheAgentCompany) | 9 | 9 | 3 | [mit](https://github.com/TheAgentCompany/TheAgentCompany/blob/main/LICENSE) | cleared_with_conditions |
| [trivia_qa](https://huggingface.co/datasets/mandarjoshi/trivia_qa) | 159 | 0 | 0 | [not declared](https://nlp.cs.washington.edu/triviaqa/) | known_third_party_rights_not_granted |
| [truthful_qa](https://huggingface.co/datasets/truthfulqa/truthful_qa) | 300 | 300 | 41 | [apache-2.0](https://huggingface.co/datasets/truthfulqa/truthful_qa) | publisher_declaration_retained |
| [winogrande](https://huggingface.co/datasets/allenai/winogrande) | 285 | 285 | 1 | [apache-2.0](https://github.com/allenai/winogrande/blob/master/LICENSE) | cleared_with_conditions |
| [xroutebench](https://huggingface.co/datasets/ulab-ai/xRouteBench) | 8429 | 0 | 0 | [not declared](https://huggingface.co/datasets/ulab-ai/xRouteBench/blob/main/README.md) | unresolved_collection_data_rights |
| [clbench_constructed_worlds_v1](https://github.com/Arc-Computer/CL-Bench) | — (new additive source) | 900 | 846 | [MIT AND CC-BY-4.0](https://github.com/lmathia2/router-policy-dataset/blob/main/NOTICE.md) | source_verified_additive_expansion |
| [officebench_constructed_worlds_v1](https://github.com/zlwang-cs/OfficeBench) | — (new additive source) | 900 | 826 | [cc-by-4.0](https://github.com/lmathia2/router-policy-dataset/blob/main/NOTICE.md) | source_verified_additive_expansion |
| [officebench_native_documents_v1](https://github.com/zlwang-cs/OfficeBench) | — (new additive source) | 18 | 18 | [apache-2.0](https://github.com/zlwang-cs/OfficeBench/blob/b978b808667c32b52ce19a67ce1def1de9ae02b7/LICENSE) | source_verified_additive_expansion |
| [hotpotqa_grounded_native_v1](https://huggingface.co/datasets/hotpotqa/hotpot_qa) | — (new additive source) | 500 | 494 | [cc-by-sa-4.0](https://github.com/hotpotqa/hotpot/blob/master/README.md) | source_verified_additive_expansion |

Retain source attribution, original copyright/permission notices, share-alike/noncommercial conditions where applicable, and identify normalization, constructed phases and annotations as modifications. New loader/export code and documentation are MIT. Original constructed/synthetic content is assigned CC-BY-4.0 in NOTICE.md; this does not relicense third-party source text.

## Limitations and versioning

This is an offline checkpoint dataset. Procedural CRM/office cases share generators; native document and terminal samples remain sparse, and absent perception coverage prevents domain-wide claims. Most rows are produce-stage tasks. The public cohort is conditional on annotation quality, licensing and portability, not an unbiased sample of all tasks or either annotation campaign. Public benchmark origins do not establish freedom from pretraining contamination.

Full-visible-context annotations do not establish hidden/unseen-context generalization. Model context/modality/tool eligibility is candidate-specific. No actual provider cache hits, TTLs, billed prices, online extractor quality, router latency, task completion cost or powered noninferiority result is established by these files. Rate cards and programmatically generated cache scenarios are external inputs. Missing/disputed worker grades remain unknown.

This edition lives in `data/releases/2026.12.03/` and is pinned by its file manifest and Git tag. Future corrections get a new version and new data paths; published editions and older repositories are not overwritten. See [version policy](docs/VERSIONING.md). `scripts/export_public.py` documents the original publication projection; `scripts/build_native_conversations.py` builds the preceding message-format edition and `scripts/integrate_annotations.py` applies this edition’s reviewed annotation overlay, with raw-trace and archive conversion scripts documented in CONVERSATIONS.md. These are not substitutes for missing source access rights or native-protocol grader qualification. Readers need only the public files and the loader.

## Citation

Please cite the original datasets and papers linked in the source inventory, in addition to this collection. This collection does not replace credit owed to original creators.

```bibtex
@misc{router_policy_dataset_2026_11_27,
  author = {lmathia2},
  title = {Router Policy Dataset: Version 2026.12.03},
  year = {2026},
  howpublished = {\url{https://github.com/lmathia2/router-policy-dataset}},
  note = {Version 2026.12.03; per-source licenses and publication subset documented in the dataset card}
}
```

## Native-message edition

Every published case now contains a typed `messages` sequence. Single-prompt
cases use the same schema, with one user message. Source roles, message order,
linked tool calls/results, content parts and provenance remain queryable; no
missing history is invented. The old text worker inputs, grader references and
qualified views are preserved under their original protocol. Native request
construction is structurally tested but is not itself semantic grader or
router-quality qualification. See [conversation conversion and loading](docs/CONVERSATIONS.md).

The local extended catalogue contains 63,865 cases, including 10,396 ungraded
trace checkpoints. The local archive retains 22,637 recoverable source prefixes;
those archive rows are not extra independent evaluation cases. Raw trajectory
publication holds remain explicit. No model-effort response generation occurred.

The benchmark inventory still has gaps in ordinary enterprise chat, true ticket
team/priority triage, sustained memory, and guardrail classification.
[Source augmentation priorities](docs/SOURCE_AUGMENTATION.md) distinguish
already-downloaded FinanceBench from proposed OfficeQA, ParseBench, BEAM,
customer-support and safety sources. Proposed sources are not counted as included.

## Reviewed expansion annotations

This edition adds **annotations to existing rows**, with **zero new task cases**. The 53,469-case full release includes the original 1,053 matched checkpoints plus 2,184 newly accepted checkpoints, for **3,237 matched cases** and **25,896 frozen routing-view instances**. The full dataset is not universally annotated: use `track='matched'` for controlled comparisons across all four routing representations and phase on/off.

The new campaign covered 900 CL-Bench-derived constructed cases, 900 procedural OfficeBench cases, 18 native-workbook-derived checkpoints and 500 grounded HotpotQA cases. A source-only Codex author and a separate fresh Codex reviewer used GPT-6.2-Sol with medium reasoning. This is separate same-provider review, not cross-provider or human verification. Nine source-grounded review checks and bounded repairs were required; the caller phase and future worker responses were excluded from extraction/review.

Of 2,318 cases, **2,184 passed**, **91 failed bounded semantic review**, **42 exhausted structural/source-witness validation**, and **one interrupted review remained unverified**. All 134 retain explicit dispositions and are excluded from the matched score. Source inputs and source graders remain in the full task tracks. An annotation exclusion is not a failed task answer or model-performance label.

Native messages, legacy worker inputs, graders, eligibility flags, source licenses, split assignments and all inherited annotations/views are unchanged. These new view annotations do not qualify native-message worker execution or establish measured router quality, cache performance, latency or savings. Model-effort response generation remains deferred. See [annotation protocol, limitations and reproduction](docs/ANNOTATIONS.md).

| Task Family | All cases | Qualified matched | Newly qualified | Campaign exclusions |
| --- | ---: | ---: | ---: | ---: |
| classification_extraction | 906 | 25 | 0 | 0 |
| closed_book_qa | 310 | 41 | 0 | 0 |
| coding | 800 | 149 | 0 | 0 |
| documents_spreadsheets | 807 | 135 | 18 | 0 |
| domain_knowledge | 2,717 | 6 | 0 | 0 |
| enterprise_crm_analysis | 956 | 847 | 846 | 54 |
| enterprise_policy_approval | 22 | 11 | 0 | 0 |
| finance_analysis | 17,420 | 84 | 0 | 0 |
| grounded_qa_retrieval | 5,184 | 640 | 494 | 6 |
| math_logic | 717 | 4 | 0 | 0 |
| office_enterprise | 918 | 831 | 826 | 74 |
| planning_scheduling | 10,800 | 190 | 0 | 0 |
| sql_data_analysis | 7,822 | 76 | 0 | 0 |
| summarization_synthesis | 334 | 62 | 0 | 0 |
| terminal_operations | 3 | 2 | 0 | 0 |
| tools_workflows | 2,960 | 134 | 0 | 0 |
| writing_instructions | 793 | 0 | 0 | 0 |

| Phase | All cases | Qualified matched | Newly qualified | Campaign exclusions |
| --- | ---: | ---: | ---: | ---: |
| compact | 1,833 | 95 | 0 | 0 |
| gather | 1,574 | 53 | 6 | 0 |
| plan | 3,801 | 164 | 0 | 0 |
| produce | 35,052 | 1,280 | 790 | 10 |
| recover | 4,442 | 118 | 0 | 0 |
| verify | 6,767 | 1,527 | 1,388 | 124 |

| Evaluation Split | All cases | Qualified matched | Newly qualified | Campaign exclusions |
| --- | ---: | ---: | ---: | ---: |
| development | 28,017 | 1,169 | 997 | 53 |
| locked_test | 16,708 | 1,511 | 866 | 52 |
| probe_support | 8,744 | 557 | 321 | 29 |
