# Source coverage — 2026.12.06

Actual published rows: **8,794 =7,905 main+889 auxiliary**, with the same 8,794 in matched. Matched is a subset, not additive. There are 54 variants, 38 upstream lineages (37 external+ourconstructed collection), 17 families and 6 phases. All 54 variants have locked-test cases. Counts are computed from the exported rows, not upstream download sizes.

The retained `.03` archive contains 53,469 cases. This curated edition does not claim new annotation qualification for that whole archive. Distinct native identities (8,672), task groups (7,521) and components (7,431) are different grouping units; they do not establish independent real organizations or autonomous trajectories. Some identities/components span variants, so distinct counts cannot simply be added across this table.

## Variants and splits

| Source variant | Cases | Main | Auxiliary | Development | Probe | Locked test |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| anli | 254 | 254 | 0 | 213 | 33 | 8 |
| arc_challenge | 108 | 108 | 0 | 92 | 8 | 8 |
| arc_crm_native_preflight | 1 | 1 | 0 | 0 | 0 | 1 |
| arc_easy | 110 | 110 | 0 | 88 | 12 | 10 |
| banking77 | 257 | 257 | 0 | 217 | 31 | 9 |
| bbh | 107 | 107 | 0 | 91 | 9 | 7 |
| bfcl | 300 | 300 | 0 | 248 | 38 | 14 |
| bigcodebench | 91 | 91 | 0 | 64 | 10 | 17 |
| clbench_constructed_worlds_v1 | 300 | 300 | 0 | 150 | 50 | 100 |
| commonsense_qa | 108 | 108 | 0 | 85 | 15 | 8 |
| constructed_decision_checks_v1 | 45 | 45 | 0 | 0 | 38 | 7 |
| coqa | 104 | 0 | 104 | 98 | 4 | 2 |
| finqa_official | 299 | 299 | 0 | 297 | 0 | 2 |
| glaive_fc | 145 | 145 | 0 | 124 | 11 | 10 |
| gsm8k | 226 | 226 | 0 | 188 | 29 | 9 |
| gsm8k_arithmetic_recovery | 101 | 101 | 0 | 100 | 0 | 1 |
| gsm8k_bounded_plan | 70 | 70 | 0 | 61 | 0 | 9 |
| hendrycks_math | 189 | 189 | 0 | 159 | 20 | 10 |
| hotpotqa_grounded_native_v1 | 299 | 0 | 299 | 90 | 25 | 184 |
| humanevalplus | 161 | 161 | 0 | 119 | 10 | 32 |
| ifbench | 177 | 0 | 177 | 168 | 0 | 9 |
| ifeval | 309 | 0 | 309 | 300 | 0 | 9 |
| legalbench | 110 | 110 | 0 | 100 | 0 | 10 |
| mbpp | 246 | 246 | 0 | 211 | 10 | 25 |
| mbpp_coding_recovery | 37 | 37 | 0 | 15 | 8 | 14 |
| medmcqa | 109 | 109 | 0 | 100 | 0 | 9 |
| medqa | 108 | 108 | 0 | 99 | 1 | 8 |
| mmlu_pro | 110 | 110 | 0 | 100 | 0 | 10 |
| naturalplan_calendar | 300 | 300 | 0 | 294 | 3 | 3 |
| naturalplan_meeting | 298 | 298 | 0 | 272 | 3 | 23 |
| naturalplan_trip | 300 | 300 | 0 | 295 | 3 | 2 |
| office_mail_evidence | 1 | 1 | 0 | 0 | 0 | 1 |
| officebench_constructed_worlds_v1 | 300 | 300 | 0 | 150 | 50 | 100 |
| officebench_native_documents_v1 | 18 | 18 | 0 | 0 | 0 | 18 |
| paws | 227 | 227 | 0 | 212 | 5 | 10 |
| public_terminal_recovery_slice | 2 | 2 | 0 | 1 | 0 | 1 |
| pubmedqa | 105 | 105 | 0 | 95 | 1 | 9 |
| qasper_research_phase_extension | 296 | 296 | 0 | 289 | 2 | 5 |
| qasper_research_planning | 297 | 297 | 0 | 278 | 3 | 16 |
| qmsum_compaction | 270 | 270 | 0 | 220 | 22 | 28 |
| spider | 300 | 300 | 0 | 260 | 23 | 17 |
| spider_recovery | 115 | 115 | 0 | 100 | 0 | 15 |
| spreadsheetbench_verified | 297 | 297 | 0 | 205 | 23 | 69 |
| swe_verified_coding_gather | 53 | 53 | 0 | 38 | 0 | 15 |
| swe_verified_coding_planning | 142 | 142 | 0 | 140 | 0 | 2 |
| tatqa_checkpoint_proposal | 294 | 294 | 0 | 262 | 0 | 32 |
| tatqa_native | 297 | 297 | 0 | 264 | 25 | 8 |
| tau2_cancellation_checkpoint | 19 | 19 | 0 | 18 | 0 | 1 |
| tau2_multi_operation_checkpoint | 34 | 34 | 0 | 33 | 0 | 1 |
| terminal_bench_calendar_checkpoints | 1 | 1 | 0 | 0 | 0 | 1 |
| terminal_bench_regex_checkpoints | 1 | 1 | 0 | 0 | 0 | 1 |
| theagentcompany | 3 | 3 | 0 | 0 | 0 | 3 |
| truthful_qa | 235 | 235 | 0 | 202 | 24 | 9 |
| winogrande | 108 | 108 | 0 | 100 | 0 | 8 |

## Original upstream lineages

| Original upstream | Cases | Split components |
| --- | ---: | ---: |
| [https://github.com/Arc-Computer/CL-Bench](https://github.com/Arc-Computer/CL-Bench) | 301 | 301 |
| [https://github.com/NExTplusplus/TAT-QA](https://github.com/NExTplusplus/TAT-QA) | 591 | 127 |
| [https://github.com/RUCKBReasoning/SpreadsheetBench](https://github.com/RUCKBReasoning/SpreadsheetBench) | 297 | 258 |
| [https://github.com/TheAgentCompany/TheAgentCompany](https://github.com/TheAgentCompany/TheAgentCompany) | 3 | 1 |
| [https://github.com/Yale-LILY/QMSum](https://github.com/Yale-LILY/QMSum) | 270 | 158 |
| [https://github.com/czyssrs/FinQA](https://github.com/czyssrs/FinQA) | 299 | 299 |
| [https://github.com/google-deepmind/natural-plan](https://github.com/google-deepmind/natural-plan) | 898 | 898 |
| [https://github.com/harbor-framework/terminal-bench-2](https://github.com/harbor-framework/terminal-bench-2) | 4 | 4 |
| [https://github.com/sierra-research/tau2-bench](https://github.com/sierra-research/tau2-bench) | 53 | 19 |
| [https://github.com/zlwang-cs/OfficeBench](https://github.com/zlwang-cs/OfficeBench) | 319 | 307 |
| [https://huggingface.co/datasets/EleutherAI/hendrycks_math](https://huggingface.co/datasets/EleutherAI/hendrycks_math) | 189 | 189 |
| [https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) | 110 | 110 |
| [https://huggingface.co/datasets/allenai/IFBench_test](https://huggingface.co/datasets/allenai/IFBench_test) | 177 | 177 |
| [https://huggingface.co/datasets/allenai/ai2_arc](https://huggingface.co/datasets/allenai/ai2_arc) | 218 | 218 |
| [https://huggingface.co/datasets/allenai/qasper](https://huggingface.co/datasets/allenai/qasper) | 593 | 515 |
| [https://huggingface.co/datasets/allenai/winogrande](https://huggingface.co/datasets/allenai/winogrande) | 108 | 108 |
| [https://huggingface.co/datasets/bigcode/bigcodebench](https://huggingface.co/datasets/bigcode/bigcodebench) | 91 | 91 |
| [https://huggingface.co/datasets/evalplus/humanevalplus](https://huggingface.co/datasets/evalplus/humanevalplus) | 161 | 161 |
| [https://huggingface.co/datasets/facebook/anli](https://huggingface.co/datasets/facebook/anli) | 254 | 254 |
| [https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2) | 145 | 145 |
| [https://huggingface.co/datasets/google-research-datasets/mbpp](https://huggingface.co/datasets/google-research-datasets/mbpp) | 283 | 268 |
| [https://huggingface.co/datasets/google-research-datasets/paws](https://huggingface.co/datasets/google-research-datasets/paws) | 227 | 227 |
| [https://huggingface.co/datasets/google/IFEval](https://huggingface.co/datasets/google/IFEval) | 309 | 309 |
| [https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) | 300 | 279 |
| [https://huggingface.co/datasets/hotpotqa/hotpot_qa](https://huggingface.co/datasets/hotpotqa/hotpot_qa) | 299 | 299 |
| [https://huggingface.co/datasets/legacy-datasets/banking77](https://huggingface.co/datasets/legacy-datasets/banking77) | 257 | 257 |
| [https://huggingface.co/datasets/lukaemon/bbh](https://huggingface.co/datasets/lukaemon/bbh) | 107 | 107 |
| [https://huggingface.co/datasets/nguha/legalbench](https://huggingface.co/datasets/nguha/legalbench) | 110 | 110 |
| [https://huggingface.co/datasets/openai/gsm8k](https://huggingface.co/datasets/openai/gsm8k) | 397 | 234 |
| [https://huggingface.co/datasets/openlifescienceai/medmcqa](https://huggingface.co/datasets/openlifescienceai/medmcqa) | 109 | 109 |
| [https://huggingface.co/datasets/openlifescienceai/medqa](https://huggingface.co/datasets/openlifescienceai/medqa) | 108 | 108 |
| [https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | 195 | 101 |
| [https://huggingface.co/datasets/qiaojin/PubMedQA](https://huggingface.co/datasets/qiaojin/PubMedQA) | 105 | 105 |
| [https://huggingface.co/datasets/stanfordnlp/coqa](https://huggingface.co/datasets/stanfordnlp/coqa) | 104 | 53 |
| [https://huggingface.co/datasets/tau/commonsense_qa](https://huggingface.co/datasets/tau/commonsense_qa) | 108 | 108 |
| [https://huggingface.co/datasets/truthfulqa/truthful_qa](https://huggingface.co/datasets/truthfulqa/truthful_qa) | 235 | 235 |
| [https://huggingface.co/datasets/xlangai/spider](https://huggingface.co/datasets/xlangai/spider) | 415 | 155 |
| original constructed checkpoint collection | 45 | 27 |

## Families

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

## Phases

| Phase | Cases |
| --- | ---: |
| gather | 210 |
| plan | 714 |
| produce | 5,692 |
| verify | 1,045 |
| recover | 718 |
| compact | 415 |

Phase counts describe current delegated tasks and controlled/conventional conditions, not observed autonomous episode lengths. Sparse locked-test coverage (policy 2,terminal 2,closed-book 9,writing 18) supports exploratory comparisons.

Machine-readable [source counts](../data/releases/2026.12.06/source-counts.csv), [upstream counts](../data/releases/2026.12.06/upstream-counts.csv), [summary](../data/releases/2026.12.06/summary.json) and [54source license rules](../data/releases/2026.12.06/sources.json) are authoritative. Reference [weights](../data/releases/2026.12.06/plan-weights.json) are separate for main/auxiliary/matched and normalized within final split by family→source→component→case. They provide an exploratory reference, not a mandatory deployment mixture or a remedy for nonrandom exclusions. Report main and auxiliary metrics separately.
