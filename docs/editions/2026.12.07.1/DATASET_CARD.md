---
license: other
license_name: mixed-source-licenses
license_link: DATASET_CARD.md#original-sources-and-licensing
language: [en]
pretty_name: Router Policy Dataset 2026.12.07.1
---

# Router Policy Dataset — 2026.12.07.1

This cumulative release contains **43,060 cases**: the 42,408 unchanged cases in 2026.12.06.1 plus **652 additions**. Main has 41,736 cases and auxiliary has 1,324. Matched has 42,924 and is not additive. The 53,469-case original archive and all older releases remain intact; this release does not claim full-archive annotation completion.

## New task contracts

| Source variant | Added cases | Contract / evidence |
| --- | ---: | --- |
| trace_audit__finding_the_right_fit | 358 | Constructed observed-call handoff audit; evaluation only, CC-BY-NC-4.0 |
| trace_audit__replay_gap | 106 | Constructed observed-call handoff audit; CC-BY-4.0 measurements, embedded repository terms retained |
| trace_audit__twinrouterbench | 52 | Constructed BFCL history audit; Apache-2.0 source declarations retained |
| twinrouterbench_tier | 136 | Auxiliary agreement with original BFCL tier labels at exact publisher prefixes |

Additions comprise **199 development, 52 probe-support and 401 locked-test cases**. Finding the Right Fit additions are all locked-test. Grouping includes aliases from the full 22,637-run archive, source task identities, existing components and cross-source issue aliases. No inherited split changed, all 410 inherited case shards remain byte-identical, and no known grouping relationship crosses splits. This guards known task relationships, not undiscovered semantic duplicates or public pretraining. New runs must not fit/calibrate on locked-test labels or results.

## Messages and execution

**548 added cases contain linked native tool histories**, with 10,534 tool-result messages in total. The remaining tier examples contain the publisher's exact prefix without tool results. The 516 new main cases all contain linked histories. The current library unifies Arrow schemas so older null-only tool columns cannot erase new fields.

The additions retain source role order, tool IDs, arguments and observations. A constructed final user request is appended after the pre-call cutoff. The observed next assistant answer, final reward, source tier target and other evaluator-only material are not inserted into worker/router input. Historical assistant/tool messages can contain earlier attempted answers; that is observed pre-call state, not a guarantee those answers are correct.

The new source-only worker profiles preserve actual native tool-message structure. Permissive historical transport schemas are constructed for API representation and explicitly unavailable for execution; both provider templates set tool_choice=none. Original available-tool menus remain unverified. No live tool selection, tool execution, original-task completion, or autonomous agent success is scored by the new audit grader. No live API acceptance tests were run.

## Graders and annotations

`trace_observation_audit_v1` requires exact JSON for the last three completed calls, in result-arrival order: tool, arguments, explicit exit code or null, reported success/failure/unknown, and a supplied checkpoint gate. Any reported failure gives investigate_failure; otherwise any unknown gives inspect_unknown_status; otherwise proceed_to_next_step. This is a constructed evidence/contract task, not an inferred original workflow. A zero exit code does not establish that the original task succeeded. Ambiguous/missing status remains unknown. The full pass metric is binary; gate accuracy and recent-call exact match are diagnostic submetrics. Gate distribution: 70 investigate_failure, 93 proceed_to_next_step, 353 inspect_unknown_status.

`source_tier_agreement_v1` grades only exact agreement with the original publisher tier. These labels were not regenerated or independently execution-verified here. They are not arbitrary model–effort outcome labels, and the original labels are not transferred onto intermediate subprefixes. Tiers lack concrete model IDs in the source records; comparisons apply only to the publisher's tier-label task.

New audit state/demand labels are deterministic annotations of this explicit constructed contract, not new LLM/human reviews or judgments of the original agent task's demands. The eight stored router views remain source-only; a typed-state view retains source history and is not claimed to be an optimized compaction. Tier-label cases are outside the strict annotation-view comparison cohort. Existing 42,408 annotations, graders and routing views remain unchanged and retain their earlier scope and runtime prerequisites.

All 652 new cases passed raw-prefix equality under the declared normalization, rehashing of 25 source containers, grader positive/negative/unknown controls and both provider-template checks. The qualification report and hashed lineage graph ship with the data. Task responses, model–effort grades and empirical router/cache cost results remain deferred. Candidate pairs, rate cards and cache simulations are external inputs.

## Exclusions and retained local data

The recovered 10,396-checkpoint catalogue was assessed, yielding 5,798 locally qualified audit contracts. Most are not publicly admitted because trajectory-data licensing is unresolved, embedded benchmark rights were not cleared, or the added per-task cap applies. Other cases have no completed tool result, overlong histories/answers, malformed arguments or provider-format constraints. Detailed metadata-only dispositions are in the release; original raw content and qualified local-only data are not published.

SWE-Gym sampled trajectories have no data license declared on their dataset card; the code repository's Apache license is not substituted. CMU trajectories are gated and lack a recorded redistribution declaration. Other Twin workloads are held for embedded-source review; this addition admits BFCL only. Finding the Right Fit retains its no-training/no-distillation and noncommercial conditions; all its additions are test-only. These exclusions are distinct from the older 11,061 original-archive exclusions, which remain documented in the prior release.

## Original sources and licensing

MIT covers this repository's code only. Data and derivatives retain upstream licenses, attribution, embedded-code notices and restrictions. Finding the Right Fit is analysis/evaluation only; do not use its examples or labels for model/router training, fine-tuning or distillation. Publisher declarations are retained in licenses/publisher-declarations/2026.12.07.1. Existing source notices remain in NOTICE.md and licenses/. A wrapper license does not supersede embedded third-party rights.

The full current sources.json contains license evidence and exact counts:

| Source variant / original upstream | Published cases | Data declaration |
| --- | ---: | --- |
| [anli](https://huggingface.co/datasets/facebook/anli) | 288 | cc-by-nc-4.0 |
| [arc_challenge](https://huggingface.co/datasets/allenai/ai2_arc) | 259 | cc-by-sa-4.0 |
| [arc_crm_native_preflight](https://github.com/Arc-Computer/CL-Bench) | 56 | mit |
| [arc_easy](https://huggingface.co/datasets/allenai/ai2_arc) | 300 | cc-by-sa-4.0 |
| [banking77](https://huggingface.co/datasets/legacy-datasets/banking77) | 299 | cc-by-4.0 |
| [bbh](https://huggingface.co/datasets/lukaemon/bbh) | 145 | mit |
| [bfcl](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) | 2,456 | apache-2.0 |
| [bigcodebench](https://huggingface.co/datasets/bigcode/bigcodebench) | 91 | apache-2.0 |
| [clbench_constructed_worlds_v1](https://github.com/Arc-Computer/CL-Bench) | 338 | MIT AND CC-BY-4.0 |
| [commonsense_qa](https://huggingface.co/datasets/tau/commonsense_qa) | 292 | mit |
| [constructed_decision_checks_v1](original constructed checkpoint collection) | 105 | cc-by-4.0 |
| [coqa](https://huggingface.co/datasets/stanfordnlp/coqa) | 106 | cc-by-sa-4.0 |
| [finqa_official](https://github.com/czyssrs/FinQA) | 1,932 | mit |
| [glaive_fc](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2) | 162 | apache-2.0 |
| [gsm8k](https://huggingface.co/datasets/openai/gsm8k) | 294 | mit |
| [gsm8k_arithmetic_recovery](https://huggingface.co/datasets/openai/gsm8k) | 125 | mit |
| [gsm8k_bounded_plan](https://huggingface.co/datasets/openai/gsm8k) | 75 | mit |
| [hendrycks_math](https://huggingface.co/datasets/EleutherAI/hendrycks_math) | 215 | mit |
| [hotpotqa_grounded_native_v1](https://huggingface.co/datasets/hotpotqa/hotpot_qa) | 305 | cc-by-sa-4.0 |
| [humanevalplus](https://huggingface.co/datasets/evalplus/humanevalplus) | 162 | apache-2.0 |
| [ifbench](https://huggingface.co/datasets/allenai/IFBench_test) | 252 | odc-by-1.0 |
| [ifeval](https://huggingface.co/datasets/google/IFEval) | 525 | apache-2.0 |
| [legalbench](https://huggingface.co/datasets/nguha/legalbench) | 219 | cc-by-4.0 |
| [mbpp](https://huggingface.co/datasets/google-research-datasets/mbpp) | 286 | cc-by-4.0 |
| [mbpp_coding_recovery](https://huggingface.co/datasets/google-research-datasets/mbpp) | 47 | cc-by-4.0 |
| [medmcqa](https://huggingface.co/datasets/openlifescienceai/medmcqa) | 298 | apache-2.0 |
| [medqa](https://huggingface.co/datasets/openlifescienceai/medqa) | 295 | mit |
| [mmlu_pro](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) | 298 | mit |
| [naturalplan_calendar](https://github.com/google-deepmind/natural-plan) | 2,937 | cc-by-4.0 |
| [naturalplan_meeting](https://github.com/google-deepmind/natural-plan) | 2,954 | cc-by-4.0 |
| [naturalplan_trip](https://github.com/google-deepmind/natural-plan) | 4,649 | cc-by-4.0 |
| [office_mail_evidence](https://github.com/zlwang-cs/OfficeBench) | 6 | apache-2.0 |
| [officebench_constructed_worlds_v1](https://github.com/zlwang-cs/OfficeBench) | 283 | cc-by-4.0 |
| [officebench_native_documents_v1](https://github.com/zlwang-cs/OfficeBench) | 18 | apache-2.0 |
| [paws](https://huggingface.co/datasets/google-research-datasets/paws) | 300 | LicenseRef-Google-PAWS |
| [public_terminal_recovery_slice](https://github.com/harbor-framework/terminal-bench-2) | 4 | apache-2.0 |
| [pubmedqa](https://huggingface.co/datasets/qiaojin/PubMedQA) | 290 | mit |
| [qasper_research_phase_extension](https://huggingface.co/datasets/allenai/qasper) | 2,724 | cc-by-4.0 |
| [qasper_research_planning](https://huggingface.co/datasets/allenai/qasper) | 1,152 | cc-by-4.0 |
| [qmsum_compaction](https://github.com/Yale-LILY/QMSum) | 313 | MIT AND CC-BY-4.0 |
| [spider](https://huggingface.co/datasets/xlangai/spider) | 7,412 | cc-by-sa-4.0 |
| [spider_recovery](https://huggingface.co/datasets/xlangai/spider) | 117 | cc-by-sa-4.0 |
| [spreadsheetbench_verified](https://github.com/RUCKBReasoning/SpreadsheetBench) | 718 | cc-by-sa-4.0 |
| [swe_verified_coding_gather](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | 60 | MIT AND LicenseRef-SWE-Upstream-Source-Notices |
| [swe_verified_coding_planning](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | 143 | MIT AND LicenseRef-SWE-Upstream-Source-Notices |
| [synthetic](original constructed checkpoint collection) | 6 | cc-by-4.0 |
| [tatqa_checkpoint_proposal](https://github.com/NExTplusplus/TAT-QA) | 1,280 | cc-by-4.0 |
| [tatqa_native](https://github.com/NExTplusplus/TAT-QA) | 6,280 | cc-by-4.0 |
| [tau2_cancellation_checkpoint](https://github.com/sierra-research/tau2-bench) | 19 | mit |
| [tau2_multi_operation_checkpoint](https://github.com/sierra-research/tau2-bench) | 34 | mit |
| [terminal_bench_calendar_checkpoints](https://github.com/harbor-framework/terminal-bench-2) | 1 | apache-2.0 |
| [terminal_bench_regex_checkpoints](https://github.com/harbor-framework/terminal-bench-2) | 1 | apache-2.0 |
| [theagentcompany](https://github.com/TheAgentCompany/TheAgentCompany) | 3 | mit |
| [trace_audit__finding_the_right_fit](https://huggingface.co/datasets/yixuanli97/finding-the-right-fit) | 358 | cc-by-nc-4.0 |
| [trace_audit__replay_gap](https://huggingface.co/datasets/ashritha0907/replay-gap-trajectories) | 106 | cc-by-4.0 |
| [trace_audit__twinrouterbench](https://huggingface.co/datasets/Amorph/TwinRouterBench) | 52 | apache-2.0 |
| [truthful_qa](https://huggingface.co/datasets/truthfulqa/truthful_qa) | 246 | apache-2.0 |
| [twinrouterbench_tier](https://huggingface.co/datasets/Amorph/TwinRouterBench) | 136 | apache-2.0 |
| [winogrande](https://huggingface.co/datasets/allenai/winogrande) | 233 | apache-2.0 |

See [reproduction and detailed limitations](docs/HISTORY_CHECKPOINTS.md), [source counts](docs/SOURCE_COUNTS.md), and the [prior edition card](docs/editions/2026.12.06.1/DATASET_CARD.md) for unchanged source-specific conditions. Inclusion grants no rights beyond upstream terms.
