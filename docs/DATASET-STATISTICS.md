## Dataset statistics: coverage, quality evidence and limits

Counts below are recomputed from **main + auxiliary** shards of the released data. Matched overlaps those tracks and is never added to the total.

| Property | Value |
| --- | --- |
| Published cases | 43,060 |
| Main / auxiliary | 41,736 / 1,324 |
| Matched subset, non-additive | 42,924 |
| Source variants / distinct upstream URLs | 59 / 41 |
| Task families / phase categories | 18 / 6 |
| Distinct declared native task IDs | 33,526 |
| Distinct declared task/world groups | 15,891 |
| Split components | 15,561 |
| Sources with locked-test cases | 59 / 59 |
| Known component conflicts across splits | 0 |

Declared IDs and components are grouping units, not a proof of semantically independent questions. Source variants can share an upstream publisher or underlying benchmark. Public pretraining exposure and undetected paraphrases are not ruled out.

### Split coverage

| Split | Main | Auxiliary | Total |
| --- | --- | --- | --- |
| development | 25,830 | 807 | 26,637 |
| probe_support | 8,166 | 152 | 8,318 |
| locked_test | 7,740 | 365 | 8,105 |

Additions alone: **199 development / 52 probe-support / 401 locked-test**. The 358 Finding the Right Fit audit cases are noncommercial, evaluation-only and all locked-test.

### Task-family diversity

| Task family | Main | Auxiliary | Total | Share |
| --- | --- | --- | --- | --- |
| planning_scheduling | 10,540 | 0 | 10,540 | 24.5% |
| finance_analysis | 9,492 | 0 | 9,492 | 22.0% |
| sql_data_analysis | 7,529 | 0 | 7,529 | 17.5% |
| grounded_qa_retrieval | 3,876 | 411 | 4,287 | 10.0% |
| tools_workflows | 3,273 | 0 | 3,273 | 7.6% |
| domain_knowledge | 2,629 | 0 | 2,629 | 6.1% |
| classification_extraction | 893 | 0 | 893 | 2.1% |
| coding | 792 | 0 | 792 | 1.8% |
| writing_instructions | 0 | 777 | 777 | 1.8% |
| documents_spreadsheets | 736 | 0 | 736 | 1.7% |
| math_logic | 709 | 0 | 709 | 1.6% |
| enterprise_crm_analysis | 394 | 0 | 394 | 0.9% |
| summarization_synthesis | 313 | 0 | 313 | 0.7% |
| office_enterprise | 293 | 0 | 293 | 0.7% |
| closed_book_qa | 246 | 0 | 246 | 0.6% |
| routing_supervision | 0 | 136 | 136 | 0.3% |
| enterprise_policy_approval | 19 | 0 | 19 | 0.04% |
| terminal_operations | 2 | 0 | 2 | 0.005% |

Planning/scheduling, finance and SQL account for **64.0%** of cases. Terminal operations (2 cases) and enterprise policy approval (19) are sparse exploratory strata; their presence does not establish precise domain-wide routing estimates.

### Phase-label distribution

| Phase | Cases | Share |
| --- | --- | --- |
| produce | 27,263 | 63.3% |
| verify | 5,688 | 13.2% |
| recover | 3,660 | 8.5% |
| plan | 3,341 | 7.8% |
| compact | 1,640 | 3.8% |
| gather | 1,468 | 3.4% |

Phase categories include constructed checkpoint conventions. All 652 additions have a constructed verify phase; this table does not establish six observed natural phases per real trajectory.

### Source concentration

| Largest source variants | Cases | Share |
| --- | --- | --- |
| spider | 7,412 | 17.2% |
| tatqa_native | 6,280 | 14.6% |
| naturalplan_trip | 4,649 | 10.8% |
| naturalplan_meeting | 2,954 | 6.9% |
| naturalplan_calendar | 2,937 | 6.8% |
| qasper_research_phase_extension | 2,724 | 6.3% |
| bfcl | 2,456 | 5.7% |
| finqa_official | 1,932 | 4.5% |
| tatqa_checkpoint_proposal | 1,280 | 3.0% |
| qasper_research_planning | 1,152 | 2.7% |

The largest source contributes **17.2%**; the top three contribute **42.6%**. Report per-source and per-family results alongside aggregate scores. The release includes reference weights that balance family, source, component and case within each track/split; they are an optional workload definition, not an empirical production mix.

All 59 source counts and splits: [source-counts.csv](https://github.com/lmathia2/router-policy-dataset/blob/v2026.12.07.1/data/releases/2026.12.07.1/source-counts.csv). Underlying benchmarks for additions: [added-original-source-counts.json](https://github.com/lmathia2/router-policy-dataset/blob/v2026.12.07.1/data/releases/2026.12.07.1/added-original-source-counts.json).

### Conversation and tool-history coverage

| Stored source-context property | Cases or messages |
| --- | --- |
| Cases with multiple stored messages | 3,077 |
| Cases containing an assistant role | 824 |
| Cases containing a tool role, including unlinked legacy rows | 643 |
| Cases with linked assistant-call/tool-result histories | 548 |
| Total stored tool-result messages | 10,629 |
| New qualified native tool-result messages | 10,534 |

Only 548 cases have linked tool histories: 516 new main audits and 32 auxiliary tier examples. The 95 inherited stored tool-role cases are unlinked and are wrapped in their qualified execution framing. Multiple messages alone do not establish an authentic agent trajectory.

| Stored-context measure | p50 | p90 | p95 | p99 | Maximum |
| --- | --- | --- | --- | --- | --- |
| Messages per case | 1 | 1 | 2 | 16 | 300 |
| Text + argument characters per case | 679 | 13,699 | 33,532 | 73,375 | 206,661 |

Characters describe stored source messages plus tool arguments, not provider token counts, billed cost or exact executed context size. Qualified legacy framing can differ. Tokenization and cache simulation remain candidate/provider-specific.

### Annotation and grader readiness

| Recorded property | Cases |
| --- | --- |
| Annotations present | 42,924 |
| Frozen routing views present | 42,924 |
| Saved release_annotation_verified flag | 42,924 |
| Saved release_native_verified flag | 43,060 |
| Saved release_public_grader_closed flag | 43,060 |
| Saved release_generation_ready flag | 43,060 |
| Grader spec declares external assets | 9,855 |

These flags have source/contract-specific qualification scopes. They do not imply uniform independent human review, live API acceptance, or that every grader runs without its declared assets/runtime. The 516 new audit annotations are contract-derived; 136 auxiliary tier cases lack state/demand annotations and strict routing views.

The new exact graders were checked against all 652 original prefixes and 25 rehashed source containers, with positive, incorrect, malformed, duplicate-key and missing-response controls. **83 regression tests passed.** The archive was extracted and verified separately, and all four original uploaded asset digests matched local files.

New audit gate labels: **353 inspect_unknown_status / 70 investigate_failure / 93 proceed_to_next_step**. Score the complete JSON contract, not gate accuracy alone, and report class-specific results: the largest gate class is 68.4%. These are explicit supplied gate rules, not original-task completion labels. Auxiliary publisher-tier agreement is reported separately.

**No empirical model quality, routing headroom, reasoning-effort benefit, realized cache savings or quality–cost frontier is established yet. Model–effort response generation and grading that outcome matrix remain deferred.**
