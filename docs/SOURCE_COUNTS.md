# Published source coverage — 2026.11.27.1

Exactly **51,151 task cases**, from **52 normalized source labels** grouped into **38 upstream entries** (including our original constructed collection). Only sources whose content is present in the Parquet files appear below. Phase variants of one original dataset are combined in the upstream table.

A **case** is one checkpoint/task input. **Distinct tasks** count unique native task identity aliases; **source worlds** count split-group components. Neither is an assertion of independent real-world task diversity. Counts refer to this curated release, not the full original upstream datasets. **Qualified matched** is the source-grounded annotation/view subset of the cases, not additional cases. The other cases have task contracts but are not all qualified for the four-view comparison. There is no model-effort response matrix in this release.

Cases equal main plus auxiliary counts. The three split columns partition cases. Distinct task/world counts must be recomputed as unions when combining sources, not summed: a world can occur in multiple source variants. The CSV/JSON files include main and auxiliary counts separately.

## Original upstream dataset entries

| Original dataset / upstream | Cases | Distinct tasks | Source worlds | Qualified matched | Development | Probe support | Locked test |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Arc-Computer/CL-Bench](https://github.com/Arc-Computer/CL-Bench) | 56 | 35 | 1 | 1 | 56 | 0 | 0 |
| [NExTplusplus/TAT-QA](https://github.com/NExTplusplus/TAT-QA) | 15,450 | 14,152 | 168 | 74 | 4,383 | 3,058 | 8,009 |
| [RUCKBReasoning/SpreadsheetBench](https://github.com/RUCKBReasoning/SpreadsheetBench) | 789 | 335 | 335 | 117 | 396 | 155 | 238 |
| [TheAgentCompany/TheAgentCompany](https://github.com/TheAgentCompany/TheAgentCompany) | 9 | 7 | 1 | 3 | 0 | 0 | 9 |
| [Yale-LILY/QMSum](https://github.com/Yale-LILY/QMSum) | 334 | 334 | 167 | 62 | 220 | 48 | 66 |
| [czyssrs/FinQA](https://github.com/czyssrs/FinQA) | 1,970 | 1,970 | 387 | 10 | 1,970 | 0 | 0 |
| [google-deepmind/natural-plan](https://github.com/google-deepmind/natural-plan) | 10,800 | 3,600 | 3,600 | 190 | 6,435 | 2,148 | 2,217 |
| [harbor-framework/terminal-bench-2](https://github.com/harbor-framework/terminal-bench-2) | 10 | 6 | 5 | 3 | 4 | 0 | 6 |
| [sierra-research/tau2-bench](https://github.com/sierra-research/tau2-bench) | 66 | 22 | 21 | 11 | 66 | 0 | 0 |
| [zlwang-cs/OfficeBench](https://github.com/zlwang-cs/OfficeBench) | 6 | 6 | 1 | 1 | 6 | 0 | 0 |
| [EleutherAI/hendrycks_math](https://huggingface.co/datasets/EleutherAI/hendrycks_math) | 220 | 220 | 220 | 0 | 164 | 20 | 36 |
| [TIGER-Lab/MMLU-Pro](https://huggingface.co/datasets/TIGER-Lab/MMLU-Pro) | 298 | 298 | 298 | 0 | 244 | 27 | 27 |
| [allenai/IFBench_test](https://huggingface.co/datasets/allenai/IFBench_test) | 261 | 261 | 261 | 0 | 172 | 30 | 59 |
| [allenai/ai2_arc](https://huggingface.co/datasets/allenai/ai2_arc) | 561 | 561 | 561 | 1 | 443 | 46 | 72 |
| [allenai/qasper](https://huggingface.co/datasets/allenai/qasper) | 4,578 | 3,080 | 1,580 | 146 | 2,611 | 816 | 1,151 |
| [allenai/winogrande](https://huggingface.co/datasets/allenai/winogrande) | 285 | 285 | 285 | 1 | 259 | 26 | 0 |
| [bigcode/bigcodebench](https://huggingface.co/datasets/bigcode/bigcodebench) | 91 | 91 | 91 | 20 | 64 | 10 | 17 |
| [evalplus/humanevalplus](https://huggingface.co/datasets/evalplus/humanevalplus) | 163 | 163 | 163 | 35 | 119 | 11 | 33 |
| [facebook/anli](https://huggingface.co/datasets/facebook/anli) | 300 | 300 | 300 | 9 | 213 | 33 | 54 |
| [glaiveai/glaive-function-calling-v2](https://huggingface.co/datasets/glaiveai/glaive-function-calling-v2) | 173 | 173 | 173 | 1 | 135 | 11 | 27 |
| [google-research-datasets/mbpp](https://huggingface.co/datasets/google-research-datasets/mbpp) | 333 | 333 | 286 | 62 | 226 | 44 | 63 |
| [google-research-datasets/paws](https://huggingface.co/datasets/google-research-datasets/paws) | 300 | 300 | 300 | 8 | 212 | 30 | 58 |
| [google/IFEval](https://huggingface.co/datasets/google/IFEval) | 532 | 532 | 532 | 0 | 360 | 69 | 103 |
| [gorilla-llm/Berkeley-Function-Calling-Leaderboard](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) | 2,635 | 2,635 | 2,449 | 125 | 1,837 | 279 | 519 |
| [hotpotqa/hotpot_qa](https://huggingface.co/datasets/hotpotqa/hotpot_qa) | 10 | 10 | 10 | 0 | 9 | 1 | 0 |
| [legacy-datasets/banking77](https://huggingface.co/datasets/legacy-datasets/banking77) | 300 | 300 | 300 | 8 | 217 | 31 | 52 |
| [lukaemon/bbh](https://huggingface.co/datasets/lukaemon/bbh) | 149 | 149 | 149 | 0 | 107 | 13 | 29 |
| [nguha/legalbench](https://huggingface.co/datasets/nguha/legalbench) | 225 | 225 | 225 | 1 | 163 | 24 | 38 |
| [openai/gsm8k](https://huggingface.co/datasets/openai/gsm8k) | 497 | 497 | 296 | 4 | 414 | 29 | 54 |
| [openlifescienceai/medmcqa](https://huggingface.co/datasets/openlifescienceai/medmcqa) | 300 | 300 | 300 | 1 | 213 | 27 | 60 |
| [openlifescienceai/medqa](https://huggingface.co/datasets/openlifescienceai/medqa) | 300 | 300 | 300 | 1 | 220 | 20 | 60 |
| [princeton-nlp/SWE-bench_Verified](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) | 209 | 209 | 197 | 32 | 171 | 0 | 38 |
| [qiaojin/PubMedQA](https://huggingface.co/datasets/qiaojin/PubMedQA) | 300 | 300 | 300 | 1 | 216 | 27 | 57 |
| [stanfordnlp/coqa](https://huggingface.co/datasets/stanfordnlp/coqa) | 106 | 106 | 53 | 0 | 98 | 4 | 4 |
| [tau/commonsense_qa](https://huggingface.co/datasets/tau/commonsense_qa) | 299 | 299 | 299 | 0 | 204 | 23 | 72 |
| [truthfulqa/truthful_qa](https://huggingface.co/datasets/truthfulqa/truthful_qa) | 300 | 300 | 300 | 41 | 204 | 41 | 55 |
| [xlangai/spider](https://huggingface.co/datasets/xlangai/spider) | 7,822 | 6,854 | 160 | 76 | 4,731 | 1,259 | 1,832 |
| original constructed checkpoint collection | 114 | 114 | 60 | 8 | 0 | 38 | 76 |

## Normalized source variants

| Source label | Cases | Distinct tasks | Source worlds | Qualified matched | Development | Probe support | Locked test |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| anli | 300 | 300 | 300 | 9 | 213 | 33 | 54 |
| arc_challenge | 261 | 261 | 261 | 1 | 231 | 22 | 8 |
| arc_crm_native_preflight | 56 | 35 | 1 | 1 | 56 | 0 | 0 |
| arc_easy | 300 | 300 | 300 | 0 | 212 | 24 | 64 |
| banking77 | 300 | 300 | 300 | 8 | 217 | 31 | 52 |
| bbh | 149 | 149 | 149 | 0 | 107 | 13 | 29 |
| bfcl | 2,635 | 2,635 | 2,449 | 125 | 1,837 | 279 | 519 |
| bigcodebench | 91 | 91 | 91 | 20 | 64 | 10 | 17 |
| commonsense_qa | 299 | 299 | 299 | 0 | 204 | 23 | 72 |
| constructed_decision_checks_v1 | 108 | 108 | 58 | 8 | 0 | 38 | 70 |
| coqa | 106 | 106 | 53 | 0 | 98 | 4 | 4 |
| finqa_official | 1,970 | 1,970 | 387 | 10 | 1,970 | 0 | 0 |
| glaive_fc | 173 | 173 | 173 | 1 | 135 | 11 | 27 |
| gsm8k | 296 | 296 | 296 | 2 | 213 | 29 | 54 |
| gsm8k_arithmetic_recovery | 125 | 125 | 125 | 1 | 125 | 0 | 0 |
| gsm8k_bounded_plan | 76 | 76 | 76 | 1 | 76 | 0 | 0 |
| hendrycks_math | 220 | 220 | 220 | 0 | 164 | 20 | 36 |
| hotpotqa | 10 | 10 | 10 | 0 | 9 | 1 | 0 |
| humanevalplus | 163 | 163 | 163 | 35 | 119 | 11 | 33 |
| ifbench | 261 | 261 | 261 | 0 | 172 | 30 | 59 |
| ifeval | 532 | 532 | 532 | 0 | 360 | 69 | 103 |
| legalbench | 225 | 225 | 225 | 1 | 163 | 24 | 38 |
| mbpp | 286 | 286 | 286 | 39 | 211 | 30 | 45 |
| mbpp_coding_recovery | 47 | 47 | 47 | 23 | 15 | 14 | 18 |
| medmcqa | 300 | 300 | 300 | 1 | 213 | 27 | 60 |
| medqa | 300 | 300 | 300 | 1 | 220 | 20 | 60 |
| mmlu_pro | 298 | 298 | 298 | 0 | 244 | 27 | 27 |
| naturalplan_calendar | 3,000 | 1,000 | 1,000 | 23 | 1,779 | 600 | 621 |
| naturalplan_meeting | 3,000 | 1,000 | 1,000 | 128 | 1,800 | 600 | 600 |
| naturalplan_trip | 4,800 | 1,600 | 1,600 | 39 | 2,856 | 948 | 996 |
| office_mail_evidence | 6 | 6 | 1 | 1 | 6 | 0 | 0 |
| paws | 300 | 300 | 300 | 8 | 212 | 30 | 58 |
| public_terminal_recovery_slice | 5 | 4 | 4 | 1 | 2 | 0 | 3 |
| pubmedqa | 300 | 300 | 300 | 1 | 216 | 27 | 57 |
| qasper_research_phase_extension | 2,998 | 1,500 | 1,500 | 64 | 1,740 | 544 | 714 |
| qasper_research_planning | 1,580 | 1,580 | 1,580 | 82 | 871 | 272 | 437 |
| qmsum_compaction | 334 | 334 | 167 | 62 | 220 | 48 | 66 |
| spider | 7,705 | 6,737 | 160 | 60 | 4,631 | 1,259 | 1,815 |
| spider_recovery | 117 | 117 | 117 | 16 | 100 | 0 | 17 |
| spreadsheetbench_verified | 789 | 335 | 335 | 117 | 396 | 155 | 238 |
| swe_verified_coding_gather | 64 | 64 | 54 | 16 | 42 | 0 | 22 |
| swe_verified_coding_planning | 145 | 145 | 145 | 16 | 129 | 0 | 16 |
| synthetic | 6 | 6 | 2 | 0 | 0 | 0 | 6 |
| tatqa_checkpoint_proposal | 2,596 | 1,298 | 91 | 34 | 1,058 | 0 | 1,538 |
| tatqa_native | 12,854 | 12,854 | 168 | 40 | 3,325 | 3,058 | 6,471 |
| tau2_cancellation_checkpoint | 24 | 8 | 8 | 3 | 24 | 0 | 0 |
| tau2_multi_operation_checkpoint | 42 | 14 | 13 | 8 | 42 | 0 | 0 |
| terminal_bench_calendar_checkpoints | 3 | 1 | 1 | 1 | 0 | 0 | 3 |
| terminal_bench_regex_checkpoints | 2 | 1 | 1 | 1 | 2 | 0 | 0 |
| theagentcompany | 9 | 7 | 1 | 3 | 0 | 0 | 9 |
| truthful_qa | 300 | 300 | 300 | 41 | 204 | 41 | 55 |
| winogrande | 285 | 285 | 285 | 1 | 259 | 26 | 0 |

Machine-readable tables: [source CSV](../data/releases/2026.11.27.1/source-counts.csv), [source JSON](../data/releases/2026.11.27.1/source-counts.json), [upstream CSV](../data/releases/2026.11.27.1/upstream-counts.csv), [upstream JSON](../data/releases/2026.11.27.1/upstream-counts.json). These are generated from the actual published rows and included in the content manifest.

## Sources without locked-test coverage

The following included sources have **zero locked-test cases** in the preserved parent splits: `CL-Bench`, `FinQA`, `tau2-bench`, `OfficeBench`, `winogrande`, `hotpot_qa`. They are available for development/support where shown, but this release cannot establish held-out routing performance for these sources individually. No rows were reassigned merely to improve the table.

## Task family and agent phase

| Task family | Published cases | Qualified matched subset |
| --- | ---: | ---: |
| classification_extraction | 906 | 25 |
| closed_book_qa | 310 | 41 |
| coding | 800 | 149 |
| documents_spreadsheets | 789 | 117 |
| domain_knowledge | 2,717 | 6 |
| enterprise_crm_analysis | 56 | 1 |
| enterprise_policy_approval | 22 | 11 |
| finance_analysis | 17,420 | 84 |
| grounded_qa_retrieval | 4,684 | 146 |
| math_logic | 717 | 4 |
| office_enterprise | 18 | 5 |
| planning_scheduling | 10,800 | 190 |
| sql_data_analysis | 7,822 | 76 |
| summarization_synthesis | 334 | 62 |
| terminal_operations | 3 | 2 |
| tools_workflows | 2,960 | 134 |
| writing_instructions | 793 | 0 |

| Agent phase | Published cases | Qualified matched subset |
| --- | ---: | ---: |
| compact | 1,833 | 95 |
| gather | 1,568 | 47 |
| plan | 3,801 | 164 |
| produce | 34,252 | 490 |
| recover | 4,442 | 118 |
| verify | 5,255 | 139 |

