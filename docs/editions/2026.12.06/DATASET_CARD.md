---
license: other
license_name: mixed-source-licenses
license_link: DATASET_CARD.md#original-sources-and-licensing
language: [en]
pretty_name: Router Policy Dataset 2026.12.06
---

# Router Policy Dataset — 2026.12.06

A curated source-grounded dataset for offline model/effort routing and pre-call decision research. It reuses existing annotations with bounded source review, deterministic corrections and versioned input qualification. Current worker responses have not been generated as a model–effort evaluation matrix.

## Scope

| Population | Cases |
| --- | ---: |
| Primary task-quality track | 7,905 |
| Auxiliary native-metric track | 889 |
| Total disjoint cases | 8,794 |
| Matched annotated/eight-view cohort, included above | 8,794 |
| Retained older 2026.12.03 archive | 53,469 |

There are **54 source variants from 38 upstream lineages**: 37 external sources plus our original constructed collection. Coverage spans 17 families and six phases. Distinct native identities number 8,672, task-group aliases 7,521, and split components 7,431; these are grouping units, not counts of independent organizations or autonomous runs. See [exact source/upstream tables](docs/SOURCE_COUNTS.md).

The candidate pool contained 8,868 conditions. Its 74 exclusions comprise **24 annotation-review negatives, 11 intrinsic source/grade-contract restrictions, 31 financial/operational holds and eight redundant legacy HotpotQA samples**. Review negatives do not establish that the underlying tasks are bad or that a worker failed. Operational holds are not workload or model-performance labels. Native grounded HotpotQA retains 299 cases. [Exclusion metadata](data/releases/2026.12.06/exclusions.json) preserves these categories without private account/receipt details.

## Intended use and evidence

Routers receive only a chosen source-only task representation plus externally supplied model/effort candidates, profiles, rates and optional simulated cache conditions. The state/demand labels are precomputed teacher features. A deployed extractor must be evaluated and charged separately. Task-native responses and grading are required to learn which candidate actually succeeds; workload labels do not provide that answer.

The latest bounded annotation pass covered 202 candidates using GPT-6.2-Sol/medium authorship and a fresh critic: 102 calls in about 12 minutes, with 178 accepted and 24 held. This is annotation work, not worker-response latency/cost evidence. Historical records mix native AI review with assistant source-policy corrections. Same-provider fresh review is not cross-model or human verification. Canonical eight-view hashes and inverses are mechanically checked; the physical model-review scope is retained per provenance rather than claimed to cover all eight literal bodies freshly for every case. [Details](docs/ANNOTATIONS.md)

No end-to-end agent rollout or genuine autonomous trace corpus is claimed. Inputs may retain original dialogue or attributed reported work. Many recovery, planning and verification states are controlled constructions; supplied tables, notes and proposed plans are not automatically completed agent work. Phase labels describe the current delegated task or an output-stage convention, not a measured position in a real execution trajectory.

## Coverage and limits

| Family | Cases | Locked test |
| --- | ---: | ---: |
| classification_extraction | 738 | 27 |
| closed_book_qa | 235 | 9 |
| coding | 731 | 105 |
| documents_spreadsheets | 315 | 87 |
| domain_knowledge | 1,083 | 87 |
| enterprise_crm_analysis | 301 | 101 |
| enterprise_policy_approval | 19 | 2 |
| finance_analysis | 890 | 42 |
| grounded_qa_retrieval | 996 | 207 |
| math_logic | 586 | 29 |
| office_enterprise | 305 | 105 |
| planning_scheduling | 898 | 28 |
| sql_data_analysis | 415 | 32 |
| summarization_synthesis | 270 | 28 |
| terminal_operations | 2 | 2 |
| tools_workflows | 524 | 31 |
| writing_instructions | 486 | 18 |

| Current phase | Cases |
| --- | ---: |
| gather | 210 |
| plan | 714 |
| produce | 5,692 |
| verify | 1,045 |
| recover | 718 |
| compact | 415 |

The holdouts for policy approval (2), terminal operations (2), closed-book QA (9) and writing/instructions (18) are exploratory. All 54 variants have test cases, but this does not establish precise within-source generalization. Selection is conditional on existing annotations, review and available contracts. Reference weights cannot remove that selection bias.

## Worker input and native protocols

Each row stores typed source messages, its task contract, evaluator-only grading reference, source/license/split metadata, canonical annotations and eight views in 102 fields. For the actual outgoing worker request, use the qualified template in the existing execution-profile field through the public API:

| Qualified framing | Cases |
| --- | ---: |
| `legacy_wrapped_single_user_v1`: literal prepared-worker wrapper | 8,231 |
| `source_native_delegated_call_v1`: source-native delegated frame | 489 |
| `glaive_raw_first_call_native_delegated_v1`: raw first-call frame | 74 |

All 8,794 inputs were checked under both provider builders (17,588 template equalities). Source/native and literal legacy-wrapper framing are explicit alternatives; wrapping a prepared prompt does not become an original upstream conversation. The compiled profiles contain source-only messages/tools/instructions and bindings, no grader answers or annotations. Models and caps are supplied externally. A shipped 1,024-token transport default is not a benchmark workload limit or an estimate of response length; set and report an appropriate experimental budget.

The public loader and request builders are ready to construct these inputs locally. This qualification does not show provider acceptance, worker performance, live tool execution or model capability. The data-ready flags concern the release's available inputs; constructing a request is not executing it.

## Annotation representations

The canonical record retains eight operation tags and 15 demands, evidence and original history. Current reviewed scalar/contract derivations retain reversible provenance and do not invent native critic passes. The router-facing getter for `.06` removes administrative seven-slot coverage flags and constant `act`, preserving the fact slots, instructions and current blockers. Fifteen demands remain the default. An optional fixed global eight-axis projection uses positions 1–3,5,9–10,12,14: retrieval, grounding, integration, derivation, planning, state maintenance, executable-behavior reasoning and output-contract compliance. It must be identical across all sources/rows; original labels and raw views remain retained. Invocation tiers are not inferred from menu size. [Full feature contract](docs/ANNOTATIONS.md)

## Splits and historical exposure

Use `evaluation_split`:7,305 development, 549 probe-support, 940 locked-test. Source splits remain separate. Native identity, task-group and split-component aliases have no current cross-split membership. Source-native repetition is capped at three conditions per identity. SWE reconciliation moved 13 former test conditions to development and none in the opposite direction; its source/current-context grouping is version-specific.

These are retrospective public splits, not newly collected unseen tests. Earlier public releases, prior router fitting/retrieval indices and upstream model pretraining can expose cases. Refit/calibrate under this edition, preserve component grouping, and report historical exposure and sparse sources explicitly. [Protocol](docs/SPLITS.md)

## Grading and unfinished work

Evaluator-only references and qualified local grader specifications are included. Portable helpers cover their stated JSON/native-metric contracts. Full native grading can still require external databases, workbooks, assets, execution environments or response-bound semantic judges; consult [asset references](docs/ASSETS.json) and the upstream contract. An unavailable grader is not a failing model answer. Primary success and auxiliary metrics must remain separate.

No response matrix, measured routing savings or actual routing-cost ground truth is included. Candidate profiles, reasoning effort, rate cards and cache assumptions are external. Cache experiments are programmatic simulations until measured independently. No fresh raw LLM annotation sampling is reproduced by the publication integrator. [Reproduction boundaries](docs/REPRODUCING.md)

## Original sources and licensing

**Code/documentation MIT does not relicense dataset content.** This table uses the final 54 variant entries and their retained parent source rules; counts describe the current subset. Full conditions and evidence remain in [sources.json](data/releases/2026.12.06/sources.json), [license review](docs/license-review.json), [NOTICE](NOTICE.md) and [licenses](licenses/). A code license or a downloadable file is not a blanket redistribution grant.

ANLI remains CC-BY-NC-4.0 (noncommercial only). SWE benchmark metadata and embedded repository code have distinct terms; retain the pinned upstream notices, including GPL-covered excerpts, in [SWE notices](licenses/swe-source-notices.json). PAWS here is PAWS-Wiki labeled_final under the Google notice and attribution, not PAWS-QQP. IFBench retains ODC-BY and its publisher's research/education/Responsible Use conditions. CoQA includes only cleared literature/Wikipedia domains; QMSum uses the selected exact-matched Academic/ICSI and Product/AMI material with its transcript terms. The selected LegalBench tasks are abercrombie, hearsay and diversity_1; this does not clear every LegalBench task.

| Source variant / original upstream | Current cases | Retained data declaration |
| --- | ---: | --- |
| [anli](https://huggingface.co/datasets/facebook/anli) | 254 | [cc-by-nc-4.0](https://github.com/facebookresearch/anli/blob/main/README.md) |
| [arc_challenge](https://huggingface.co/datasets/allenai/ai2_arc) | 108 | [cc-by-sa-4.0](https://huggingface.co/datasets/allenai/ai2_arc) |
| [arc_crm_native_preflight](https://github.com/Arc-Computer/CL-Bench) | 1 | [mit](https://github.com/Arc-Computer/CL-Bench/blob/5bf1dc5b07dd941e30bbbfdee2bf03b8c7bb93c3/README.md) |
| [arc_easy](https://huggingface.co/datasets/allenai/ai2_arc) | 110 | [cc-by-sa-4.0](https://huggingface.co/datasets/allenai/ai2_arc) |
| [banking77](https://huggingface.co/datasets/legacy-datasets/banking77) | 257 | [cc-by-4.0](https://huggingface.co/datasets/legacy-datasets/banking77) |
| [bbh](https://huggingface.co/datasets/lukaemon/bbh) | 107 | [mit](https://github.com/suzgunmirac/BIG-Bench-Hard/blob/main/LICENSE) |
| [bfcl](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) | 300 | [apache-2.0](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) |
| [bigcodebench](https://huggingface.co/datasets/bigcode/bigcodebench) | 91 | [apache-2.0](https://huggingface.co/datasets/bigcode/bigcodebench) |
| [clbench_constructed_worlds_v1](https://github.com/Arc-Computer/CL-Bench) | 300 | [MIT AND CC-BY-4.0](https://github.com/lmathia2/router-policy-dataset/blob/main/NOTICE.md) |
| [commonsense_qa](https://huggingface.co/datasets/tau/commonsense_qa) | 108 | [mit](https://huggingface.co/datasets/tau/commonsense_qa) |
| constructed_decision_checks_v1 | 45 | [cc-by-4.0](https://github.com/lmathia2/router-policy-dataset/blob/main/NOTICE.md) |
| [coqa](https://huggingface.co/datasets/stanfordnlp/coqa) | 104 | [cc-by-sa-4.0](https://github.com/stanfordnlp/coqa/blob/master/README.md) |
| [finqa_official](https://github.com/czyssrs/FinQA) | 299 | [mit](https://github.com/czyssrs/FinQA/blob/0f16e2867befa6840783e58be38c9efb9229d742/LICENSE) |
| [glaive_fc](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2) | 145 | [apache-2.0](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2) |
| [gsm8k](https://huggingface.co/datasets/openai/gsm8k) | 226 | [mit](https://huggingface.co/datasets/openai/gsm8k) |
| [gsm8k_arithmetic_recovery](https://huggingface.co/datasets/openai/gsm8k) | 101 | [mit](https://huggingface.co/datasets/openai/gsm8k) |
| [gsm8k_bounded_plan](https://huggingface.co/datasets/openai/gsm8k) | 70 | [mit](https://huggingface.co/datasets/openai/gsm8k) |
| [hendrycks_math](https://huggingface.co/datasets/EleutherAI/hendrycks_math) | 189 | [mit](https://huggingface.co/datasets/EleutherAI/hendrycks_math) |
| [hotpotqa_grounded_native_v1](https://huggingface.co/datasets/hotpotqa/hotpot_qa) | 299 | [cc-by-sa-4.0](https://github.com/hotpotqa/hotpot/blob/master/README.md) |
| [humanevalplus](https://huggingface.co/datasets/evalplus/humanevalplus) | 161 | [apache-2.0](https://huggingface.co/datasets/evalplus/humanevalplus) |
| [ifbench](https://huggingface.co/datasets/allenai/IFBench_test) | 177 | [odc-by-1.0](https://github.com/allenai/IFBench/blob/main/README.md) |
| [ifeval](https://huggingface.co/datasets/google/IFEval) | 309 | [apache-2.0](https://huggingface.co/datasets/google/IFEval) |
| [legalbench](https://huggingface.co/datasets/nguha/legalbench) | 110 | [cc-by-4.0](https://github.com/HazyResearch/legalbench/blob/main/tasks/hearsay/README.md) |
| [mbpp](https://huggingface.co/datasets/google-research-datasets/mbpp) | 246 | [cc-by-4.0](https://huggingface.co/datasets/google-research-datasets/mbpp) |
| [mbpp_coding_recovery](https://huggingface.co/datasets/google-research-datasets/mbpp) | 37 | [cc-by-4.0](https://huggingface.co/datasets/google-research-datasets/mbpp) |
| [medmcqa](https://huggingface.co/datasets/openlifescienceai/medmcqa) | 109 | [apache-2.0](https://huggingface.co/datasets/openlifescienceai/medmcqa) |
| [medqa](https://huggingface.co/datasets/openlifescienceai/medqa) | 108 | [mit](https://github.com/jind11/MedQA/blob/master/LICENSE) |
| [mmlu_pro](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) | 110 | [mit](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) |
| [naturalplan_calendar](https://github.com/google-deepmind/natural-plan) | 300 | [cc-by-4.0](https://github.com/google-deepmind/natural-plan/blob/ca76db336072ff8931db43bc1ca8d381038cf073/README.md) |
| [naturalplan_meeting](https://github.com/google-deepmind/natural-plan) | 298 | [cc-by-4.0](https://github.com/google-deepmind/natural-plan/blob/ca76db336072ff8931db43bc1ca8d381038cf073/README.md) |
| [naturalplan_trip](https://github.com/google-deepmind/natural-plan) | 300 | [cc-by-4.0](https://github.com/google-deepmind/natural-plan/blob/ca76db336072ff8931db43bc1ca8d381038cf073/README.md) |
| [office_mail_evidence](https://github.com/zlwang-cs/OfficeBench) | 1 | [apache-2.0](https://github.com/zlwang-cs/OfficeBench/blob/b978b808667c32b52ce19a67ce1def1de9ae02b7/LICENSE) |
| [officebench_constructed_worlds_v1](https://github.com/zlwang-cs/OfficeBench) | 300 | [cc-by-4.0](https://github.com/lmathia2/router-policy-dataset/blob/main/NOTICE.md) |
| [officebench_native_documents_v1](https://github.com/zlwang-cs/OfficeBench) | 18 | [apache-2.0](https://github.com/zlwang-cs/OfficeBench/blob/b978b808667c32b52ce19a67ce1def1de9ae02b7/LICENSE) |
| [paws](https://huggingface.co/datasets/google-research-datasets/paws) | 227 | [LicenseRef-Google-PAWS](https://github.com/google-research-datasets/paws/blob/master/LICENSE) |
| [public_terminal_recovery_slice](https://github.com/harbor-framework/terminal-bench-2) | 2 | [apache-2.0](https://github.com/harbor-framework/terminal-bench-2/blob/2fd12b88aafdd04a52c298e3940bcb189f9766d6/LICENSE) |
| [pubmedqa](https://huggingface.co/datasets/qiaojin/PubMedQA) | 105 | [mit](https://huggingface.co/datasets/qiaojin/PubMedQA) |
| [qasper_research_phase_extension](https://huggingface.co/datasets/allenai/qasper) | 296 | [cc-by-4.0](https://huggingface.co/datasets/allenai/qasper) |
| [qasper_research_planning](https://huggingface.co/datasets/allenai/qasper) | 297 | [cc-by-4.0](https://huggingface.co/datasets/allenai/qasper) |
| [qmsum_compaction](https://github.com/Yale-LILY/QMSum) | 270 | [MIT AND CC-BY-4.0](https://github.com/Yale-LILY/QMSum/blob/83d7768c1f2b4dfeb091385d3dc7e239b8e5bb7e/LICENSE) |
| [spider](https://huggingface.co/datasets/xlangai/spider) | 300 | [cc-by-sa-4.0](https://huggingface.co/datasets/xlangai/spider) |
| [spider_recovery](https://huggingface.co/datasets/xlangai/spider) | 115 | [cc-by-sa-4.0](https://huggingface.co/datasets/xlangai/spider) |
| [spreadsheetbench_verified](https://github.com/RUCKBReasoning/SpreadsheetBench) | 297 | [cc-by-sa-4.0](https://github.com/RUCKBReasoning/SpreadsheetBench/blob/49b73a94775fb489063f60ca1865e3a650079a79/README.md) |
| [swe_verified_coding_gather](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | 53 | [MIT AND LicenseRef-SWE-Upstream-Source-Notices](https://github.com/SWE-bench/SWE-bench/blob/main/LICENSE) |
| [swe_verified_coding_planning](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | 142 | [MIT AND LicenseRef-SWE-Upstream-Source-Notices](https://github.com/SWE-bench/SWE-bench/blob/main/LICENSE) |
| [tatqa_checkpoint_proposal](https://github.com/NExTplusplus/TAT-QA) | 294 | [cc-by-4.0](https://github.com/NExTplusplus/TAT-QA/blob/870accc41953dcde885aabeb963d94aabdc0fbc3/README.md) |
| [tatqa_native](https://github.com/NExTplusplus/TAT-QA) | 297 | [cc-by-4.0](https://github.com/NExTplusplus/TAT-QA/blob/870accc41953dcde885aabeb963d94aabdc0fbc3/README.md) |
| [tau2_cancellation_checkpoint](https://github.com/sierra-research/tau2-bench) | 19 | [mit](https://github.com/sierra-research/tau2-bench/blob/c06b07dd7c4d4ec61ba6ff9bcdf0b15dd7ef36d4/LICENSE) |
| [tau2_multi_operation_checkpoint](https://github.com/sierra-research/tau2-bench) | 34 | [mit](https://github.com/sierra-research/tau2-bench/blob/c06b07dd7c4d4ec61ba6ff9bcdf0b15dd7ef36d4/LICENSE) |
| [terminal_bench_calendar_checkpoints](https://github.com/harbor-framework/terminal-bench-2) | 1 | [apache-2.0](https://github.com/harbor-framework/terminal-bench-2/blob/2fd12b88aafdd04a52c298e3940bcb189f9766d6/LICENSE) |
| [terminal_bench_regex_checkpoints](https://github.com/harbor-framework/terminal-bench-2) | 1 | [apache-2.0](https://github.com/harbor-framework/terminal-bench-2/blob/2fd12b88aafdd04a52c298e3940bcb189f9766d6/LICENSE) |
| [theagentcompany](https://github.com/TheAgentCompany/TheAgentCompany) | 3 | [mit](https://github.com/TheAgentCompany/TheAgentCompany/blob/main/LICENSE) |
| [truthful_qa](https://huggingface.co/datasets/truthfulqa/truthful_qa) | 235 | [apache-2.0](https://huggingface.co/datasets/truthfulqa/truthful_qa) |
| [winogrande](https://huggingface.co/datasets/allenai/winogrande) | 108 | [apache-2.0](https://github.com/allenai/winogrande/blob/master/LICENSE) |

Keep attribution, copyright notices, share-alike/noncommercial/custom conditions and identify normalization/constructed-state/annotation modifications. Source fields carry their own terms. Earlier held material and the larger source inventory are not silently added. Earlier data remain unchanged in their versioned directories; the [archived root documents](docs/editions/README.md) retain their historical scope.
