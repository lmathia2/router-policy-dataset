---
license: other
license_name: mixed-source-licenses
license_link: DATASET_CARD.md#original-sources-and-licensing
language: [en]
pretty_name: Router Policy Dataset 2026.12.06.1
---

# Router Policy Dataset — 2026.12.06.1


This edition selects 42,408 source-bound cases from the preserved 53,469-case archive; 11,061 remain outside the selected release for their recorded reasons. Collection ended before full-archive annotation completion. This is broad single-call and phase-decision routing coverage across 17 families and 6 phases, not an authentic end-to-end agent benchmark.

The actual selected native contexts contain 276 assistant-bearing inputs and 0 linked tool histories. System/user framing, constructed checkpoints and data-only harness observations are not observed tool execution. Source histories are not new worker responses; no candidate response matrix is included, and response generation remains deferred.

Sparse families (fewer than100 cases): {"enterprise_policy_approval": 19, "terminal_operations": 2}. Source, phase, split and track counts are in the accompanying actual-row reports. Primary main-track results and auxiliary diagnostics must remain separate. Historical split exposure is retained; context separation is limited to the checked delivered-context anchors.

Data retain per-source licenses and restrictions; MIT applies to code only. The selected set must pass row-level license/source/native/grader/financial/context gates. Raw-to-source conversion is deterministic where documented; saved annotations/policy patches are reproducibility inputs, not bit-reproducible model inference. The full archive preserves negatives, operational holds, diagnostics and unfinished cases separately.

## Actual selected population

| Track / population | Cases |
| --- | --- |
| Main | 41,220 |
| Auxiliary | 1,188 |
| Total disjoint selected | 42,408 |
| Matched subset, included above | 42,408 |
| Original full population | 53,469 |
| Outside selected edition | 11,061 |

## Family and phase coverage

| Family | Selected cases |
| --- | --- |
| classification_extraction | 893 |
| closed_book_qa | 246 |
| coding | 792 |
| documents_spreadsheets | 736 |
| domain_knowledge | 2629 |
| enterprise_crm_analysis | 394 |
| enterprise_policy_approval | 19 |
| finance_analysis | 9492 |
| grounded_qa_retrieval | 4287 |
| math_logic | 709 |
| office_enterprise | 293 |
| planning_scheduling | 10540 |
| sql_data_analysis | 7529 |
| summarization_synthesis | 313 |
| terminal_operations | 2 |
| tools_workflows | 2757 |
| writing_instructions | 777 |

| Phase | Selected cases |
| --- | --- |
| compact | 1640 |
| gather | 1468 |
| plan | 3341 |
| produce | 27263 |
| recover | 3660 |
| verify | 5036 |

Sparse families below 100 selected cases: {"enterprise_policy_approval": 19, "terminal_operations": 2}. No claim is made that every family/source has an adequate locked holdout.

## Qualification and use limits

The qualified current worker contexts contain 276 assistant-bearing inputs and 0 linked assistant/tool histories. These are attributed source records, not a model-response matrix or proof of autonomous agent execution. Authentic agent/tool trajectories newly executed by this release: **zero**. No end-to-end agent benchmark is claimed. Phase labels may be constructed task/checkpoint conventions; they do not establish observed execution history.

Task-response generation remains deferred. There is no measured model–effort quality matrix, routing-cost result or empirical cache-saving claim. Candidate models/effort, rate cards, output budgets and optional cache simulations are external. Existing grader contracts/helpers retain their declared scope and external assets/runtime prerequisites. Annotation review negatives and operational exclusions do **not** mean the underlying task is invalid or a worker failed.

Collection ended before full-archive annotation coverage. Current annotations remain incomplete across the full original 53,469 population; the selected public cohort and clean exclusion metadata are distinct from the retained full assessment archive. Source-policy and mechanical inverse checks do not imply fresh all-eight-body native review or human expert review for every case. Main and auxiliary results must be reported separately. Sparse strata and conditional annotation availability limit generalization; reference weights do not remove selection bias.

The actual public cohort passed current source/annotation/native/provider/grader-implementation/financial/license/context/inverse checks before selection. This is local software/data readiness, not provider acceptance, live-tool capability or permission to execute models. The unchanged canonical source and evaluator references remain separated from router-visible inputs. `.06.1` uses stored canonical eight views; historical `.06` projections remain version-scoped.

## Exclusions

| Recorded category | Cases |
| --- | --- |
| annotation_review_negative | 97 |
| context_split_conflict | 10 |
| financial | 166 |
| intrinsic_source | 28 |
| native_or_grader_not_qualified | 27 |
| operational_error_exclusion | 778 |
| redundant_legacy_sampling | 7 |
| user_stopped_pending_annotation_or_qualification | 9948 |

Pending annotation/qualification, operational interruptions, account/financial restrictions, intrinsic source contracts, licensing and context conflicts retain their separate meanings; none is reclassified as a measured task-model failure. See [metadata-only exclusions](data/releases/2026.12.06.1/exclusions.json).

## Original sources and licensing

**MIT applies to code, not all dataset content.** Counts below are the actual selected source variants. Upstream terms, attribution and restrictions remain; this edition is not a blanket data relicense. Read [sources.json](data/releases/2026.12.06.1/sources.json), [NOTICE](NOTICE.md) and [licenses](licenses/).

ANLI remains CC-BY-NC-4.0 (noncommercial only). SWE benchmark metadata and embedded repository code have distinct terms; retain the pinned upstream notices, including GPL-covered excerpts, in [SWE notices](licenses/swe-source-notices.json). PAWS here is PAWS-Wiki labeled_final under the Google notice and attribution, not PAWS-QQP. IFBench retains ODC-BY and its publisher's research/education/Responsible Use conditions. CoQA includes only cleared literature/Wikipedia domains; QMSum uses the selected exact-matched Academic/ICSI and Product/AMI material with its transcript terms. The selected LegalBench tasks are abercrombie, hearsay and diversity_1; this does not clear every LegalBench task.


| Source variant / upstream | Selected cases | Retained data declaration |
| --- | --- | --- |
| [anli](https://huggingface.co/datasets/facebook/anli) | 288 | [cc-by-nc-4.0](https://github.com/facebookresearch/anli/blob/main/README.md) |
| [arc_challenge](https://huggingface.co/datasets/allenai/ai2_arc) | 259 | [cc-by-sa-4.0](https://huggingface.co/datasets/allenai/ai2_arc) |
| [arc_crm_native_preflight](https://github.com/Arc-Computer/CL-Bench) | 56 | [mit](https://github.com/Arc-Computer/CL-Bench/blob/5bf1dc5b07dd941e30bbbfdee2bf03b8c7bb93c3/README.md) |
| [arc_easy](https://huggingface.co/datasets/allenai/ai2_arc) | 300 | [cc-by-sa-4.0](https://huggingface.co/datasets/allenai/ai2_arc) |
| [banking77](https://huggingface.co/datasets/legacy-datasets/banking77) | 299 | [cc-by-4.0](https://huggingface.co/datasets/legacy-datasets/banking77) |
| [bbh](https://huggingface.co/datasets/lukaemon/bbh) | 145 | [mit](https://github.com/suzgunmirac/BIG-Bench-Hard/blob/main/LICENSE) |
| [bfcl](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) | 2,456 | [apache-2.0](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) |
| [bigcodebench](https://huggingface.co/datasets/bigcode/bigcodebench) | 91 | [apache-2.0](https://huggingface.co/datasets/bigcode/bigcodebench) |
| [clbench_constructed_worlds_v1](https://github.com/Arc-Computer/CL-Bench) | 338 | [MIT AND CC-BY-4.0](https://github.com/lmathia2/router-policy-dataset/blob/main/NOTICE.md) |
| [commonsense_qa](https://huggingface.co/datasets/tau/commonsense_qa) | 292 | [mit](https://huggingface.co/datasets/tau/commonsense_qa) |
| constructed_decision_checks_v1 | 105 | [cc-by-4.0](https://github.com/lmathia2/router-policy-dataset/blob/main/NOTICE.md) |
| [coqa](https://huggingface.co/datasets/stanfordnlp/coqa) | 106 | [cc-by-sa-4.0](https://github.com/stanfordnlp/coqa/blob/master/README.md) |
| [finqa_official](https://github.com/czyssrs/FinQA) | 1,932 | [mit](https://github.com/czyssrs/FinQA/blob/0f16e2867befa6840783e58be38c9efb9229d742/LICENSE) |
| [glaive_fc](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2) | 162 | [apache-2.0](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2) |
| [gsm8k](https://huggingface.co/datasets/openai/gsm8k) | 294 | [mit](https://huggingface.co/datasets/openai/gsm8k) |
| [gsm8k_arithmetic_recovery](https://huggingface.co/datasets/openai/gsm8k) | 125 | [mit](https://huggingface.co/datasets/openai/gsm8k) |
| [gsm8k_bounded_plan](https://huggingface.co/datasets/openai/gsm8k) | 75 | [mit](https://huggingface.co/datasets/openai/gsm8k) |
| [hendrycks_math](https://huggingface.co/datasets/EleutherAI/hendrycks_math) | 215 | [mit](https://huggingface.co/datasets/EleutherAI/hendrycks_math) |
| [hotpotqa_grounded_native_v1](https://huggingface.co/datasets/hotpotqa/hotpot_qa) | 305 | [cc-by-sa-4.0](https://github.com/hotpotqa/hotpot/blob/master/README.md) |
| [humanevalplus](https://huggingface.co/datasets/evalplus/humanevalplus) | 162 | [apache-2.0](https://huggingface.co/datasets/evalplus/humanevalplus) |
| [ifbench](https://huggingface.co/datasets/allenai/IFBench_test) | 252 | [odc-by-1.0](https://github.com/allenai/IFBench/blob/main/README.md) |
| [ifeval](https://huggingface.co/datasets/google/IFEval) | 525 | [apache-2.0](https://huggingface.co/datasets/google/IFEval) |
| [legalbench](https://huggingface.co/datasets/nguha/legalbench) | 219 | [cc-by-4.0](https://github.com/HazyResearch/legalbench/blob/main/tasks/hearsay/README.md) |
| [mbpp](https://huggingface.co/datasets/google-research-datasets/mbpp) | 286 | [cc-by-4.0](https://huggingface.co/datasets/google-research-datasets/mbpp) |
| [mbpp_coding_recovery](https://huggingface.co/datasets/google-research-datasets/mbpp) | 47 | [cc-by-4.0](https://huggingface.co/datasets/google-research-datasets/mbpp) |
| [medmcqa](https://huggingface.co/datasets/openlifescienceai/medmcqa) | 298 | [apache-2.0](https://huggingface.co/datasets/openlifescienceai/medmcqa) |
| [medqa](https://huggingface.co/datasets/openlifescienceai/medqa) | 295 | [mit](https://github.com/jind11/MedQA/blob/master/LICENSE) |
| [mmlu_pro](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) | 298 | [mit](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) |
| [naturalplan_calendar](https://github.com/google-deepmind/natural-plan) | 2,937 | [cc-by-4.0](https://github.com/google-deepmind/natural-plan/blob/ca76db336072ff8931db43bc1ca8d381038cf073/README.md) |
| [naturalplan_meeting](https://github.com/google-deepmind/natural-plan) | 2,954 | [cc-by-4.0](https://github.com/google-deepmind/natural-plan/blob/ca76db336072ff8931db43bc1ca8d381038cf073/README.md) |
| [naturalplan_trip](https://github.com/google-deepmind/natural-plan) | 4,649 | [cc-by-4.0](https://github.com/google-deepmind/natural-plan/blob/ca76db336072ff8931db43bc1ca8d381038cf073/README.md) |
| [office_mail_evidence](https://github.com/zlwang-cs/OfficeBench) | 6 | [apache-2.0](https://github.com/zlwang-cs/OfficeBench/blob/b978b808667c32b52ce19a67ce1def1de9ae02b7/LICENSE) |
| [officebench_constructed_worlds_v1](https://github.com/zlwang-cs/OfficeBench) | 283 | [cc-by-4.0](https://github.com/lmathia2/router-policy-dataset/blob/main/NOTICE.md) |
| [officebench_native_documents_v1](https://github.com/zlwang-cs/OfficeBench) | 18 | [apache-2.0](https://github.com/zlwang-cs/OfficeBench/blob/b978b808667c32b52ce19a67ce1def1de9ae02b7/LICENSE) |
| [paws](https://huggingface.co/datasets/google-research-datasets/paws) | 300 | [LicenseRef-Google-PAWS](https://github.com/google-research-datasets/paws/blob/master/LICENSE) |
| [public_terminal_recovery_slice](https://github.com/harbor-framework/terminal-bench-2) | 4 | [apache-2.0](https://github.com/harbor-framework/terminal-bench-2/blob/2fd12b88aafdd04a52c298e3940bcb189f9766d6/LICENSE) |
| [pubmedqa](https://huggingface.co/datasets/qiaojin/PubMedQA) | 290 | [mit](https://huggingface.co/datasets/qiaojin/PubMedQA) |
| [qasper_research_phase_extension](https://huggingface.co/datasets/allenai/qasper) | 2,724 | [cc-by-4.0](https://huggingface.co/datasets/allenai/qasper) |
| [qasper_research_planning](https://huggingface.co/datasets/allenai/qasper) | 1,152 | [cc-by-4.0](https://huggingface.co/datasets/allenai/qasper) |
| [qmsum_compaction](https://github.com/Yale-LILY/QMSum) | 313 | [MIT AND CC-BY-4.0](https://github.com/Yale-LILY/QMSum/blob/83d7768c1f2b4dfeb091385d3dc7e239b8e5bb7e/LICENSE) |
| [spider](https://huggingface.co/datasets/xlangai/spider) | 7,412 | [cc-by-sa-4.0](https://huggingface.co/datasets/xlangai/spider) |
| [spider_recovery](https://huggingface.co/datasets/xlangai/spider) | 117 | [cc-by-sa-4.0](https://huggingface.co/datasets/xlangai/spider) |
| [spreadsheetbench_verified](https://github.com/RUCKBReasoning/SpreadsheetBench) | 718 | [cc-by-sa-4.0](https://github.com/RUCKBReasoning/SpreadsheetBench/blob/49b73a94775fb489063f60ca1865e3a650079a79/README.md) |
| [swe_verified_coding_gather](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | 60 | [MIT AND LicenseRef-SWE-Upstream-Source-Notices](https://github.com/SWE-bench/SWE-bench/blob/main/LICENSE) |
| [swe_verified_coding_planning](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | 143 | [MIT AND LicenseRef-SWE-Upstream-Source-Notices](https://github.com/SWE-bench/SWE-bench/blob/main/LICENSE) |
| synthetic | 6 | [cc-by-4.0](https://github.com/lmathia2/router-policy-dataset/blob/main/NOTICE.md) |
| [tatqa_checkpoint_proposal](https://github.com/NExTplusplus/TAT-QA) | 1,280 | [cc-by-4.0](https://github.com/NExTplusplus/TAT-QA/blob/870accc41953dcde885aabeb963d94aabdc0fbc3/README.md) |
| [tatqa_native](https://github.com/NExTplusplus/TAT-QA) | 6,280 | [cc-by-4.0](https://github.com/NExTplusplus/TAT-QA/blob/870accc41953dcde885aabeb963d94aabdc0fbc3/README.md) |
| [tau2_cancellation_checkpoint](https://github.com/sierra-research/tau2-bench) | 19 | [mit](https://github.com/sierra-research/tau2-bench/blob/c06b07dd7c4d4ec61ba6ff9bcdf0b15dd7ef36d4/LICENSE) |
| [tau2_multi_operation_checkpoint](https://github.com/sierra-research/tau2-bench) | 34 | [mit](https://github.com/sierra-research/tau2-bench/blob/c06b07dd7c4d4ec61ba6ff9bcdf0b15dd7ef36d4/LICENSE) |
| [terminal_bench_calendar_checkpoints](https://github.com/harbor-framework/terminal-bench-2) | 1 | [apache-2.0](https://github.com/harbor-framework/terminal-bench-2/blob/2fd12b88aafdd04a52c298e3940bcb189f9766d6/LICENSE) |
| [terminal_bench_regex_checkpoints](https://github.com/harbor-framework/terminal-bench-2) | 1 | [apache-2.0](https://github.com/harbor-framework/terminal-bench-2/blob/2fd12b88aafdd04a52c298e3940bcb189f9766d6/LICENSE) |
| [theagentcompany](https://github.com/TheAgentCompany/TheAgentCompany) | 3 | [mit](https://github.com/TheAgentCompany/TheAgentCompany/blob/main/LICENSE) |
| [truthful_qa](https://huggingface.co/datasets/truthfulqa/truthful_qa) | 246 | [apache-2.0](https://huggingface.co/datasets/truthfulqa/truthful_qa) |
| [winogrande](https://huggingface.co/datasets/allenai/winogrande) | 233 | [apache-2.0](https://github.com/allenai/winogrande/blob/master/LICENSE) |

## Reconstructing this edition

The [versioned reconstruction instructions](reproduction/2026.12.06.1/README.md) include original raw-conversion code and accepted-state replay. Actual replay recovered all 42,408 selected logical records. It replays saved annotations and qualification state; it does not rerun model inference. A licensed historical normalized base is supplied for replay without raw-conversion environment setup. Four full upstream master/projection files are deliberately excluded from the raw constructor asset; checksum-locked fetch and regeneration steps are supplied. Original source conditions apply to every reconstruction asset.
