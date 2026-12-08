# Annotation and feature scope — 2026.12.06

All 8,794 selected cases have canonical annotations and four representations ×phase off/on: `prompt_only`, `raw_history`, `typed_state`, `typed_state_judgments`. Main (7,905) and auxiliary (889) are disjoint; matched (8,794) contains the same cases. The full 53,469-case `.03` archive remains unchanged and is not claimed to have this complete new qualification.

## What the labels mean

Annotations contain seven state-fact slots, eight operation tags and 15 workload-demand axes with source witnesses and explicit uncertainty. They describe the CURRENT delegated worker call and its delivered contract. A user's reported work is attributed rather than treated as verified agent execution. Static supplied files, tables or proposed plans do not by themselves establish completed work. Current blockers and source/asset limitations remain represented.

Labels are workload features, not which-model-wins labels, worker success, token usage or cost ground truth. Teacher/oracle features can be used in an ablation, but deployed extraction must be measured and charged separately. No response matrix or actual routing-cost result exists yet.

## Qualification and provenance

The latest one-pass 202 candidate campaign used GPT-6.2-Sol/medium authorship and a fresh critic: 102 calls/about 12 minutes, 178 accepted and 24 review-negative. Negatives remain explicit exclusions; they are not asserted to be invalid source tasks. That pass produced routing annotations rather than underlying task answers.

Historical provenance is mixed: native AI annotation/review, source/quote compatibility repairs and assistant source-policy adjudications. Same-provider fresh context is not cross-model independence or human review. Later QASPER, planning, SQL, financial-QA and finite tool-contract policies are source-bound mechanical derivations; previous labels and verdicts remain archived. Do not describe every current annotation as a new native all-nine pass or every projected body as freshly physically reviewed by a model. Canonical eight-body hashes, source/native bindings and public inverse/replay have their own mechanical proof scope.

The 38 finite BFCL revisions make drafted JSON call payloads write/edit artifacts and distinguish them from external execution; the 23 tool-score decisions already used decision semantics. Embedded classification and executable-code cases retain their casewise labels. Invocation difficulty is not normalized by tool count. All canonical demand axes remain retained, including features outside the optional experiment.

## Router-facing default and optional feature experiment

For `.06`, `routing_view` returns a copy with administrative `semantic_summary.coverage` flags removed from typed representations and constant `act` removed from judgment features. It retains the seven fact slots, current blockers, instructions and actual source content. Canonical annotations, original views and worker inputs stay unchanged.

The default remains 15 demand axes. To run the predeclared global 8-axis experiment (positions 1–3,5,9–10,12,14):

```python
from router_policy_dataset import load_cases, routing_view
case = load_cases('.', version='2026.12.06', track='matched').slice(0, 1).to_pylist()[0]
axes = ('retrieve_evidence', 'ground_claims', 'integrate_evidence',
         'derive_result', 'plan_actions', 'maintain_state',
         'reason_about_executable_behavior', 'satisfy_output_contract')
view = routing_view(case, 'typed_state_judgments', demand_axes=axes)
```

Apply one fixed mask to every source/case and report it. Source-conditional masks or difficulty assignments based on menu count are not part of this edition. Input phase availability is a separate ablation; worker context and candidate/rate/cache inputs must be held constant when comparing views.

## Records and reproduction

The 102-field rows include exact current source/worker bindings, annotations and canonical views; no runtime label join is required. Public lineage preserves original public fields and hashes, old Boolean facts and the explicit source-policy origin. It omits private provider logs, credentials, account ledgers and raw collection proof bundles. Grader references are evaluator-only and must never be given to the router or used to construct annotations.

The [exporter and source converters](REPRODUCING.md) reproduce their declared deterministic stages. Re-exporting a frozen record does not reproduce stochastic raw LLM sampling or the private historical review environment. Source licenses continue to apply to annotation-derived material. Do not alter a published case's protected metadata after semantic archives are created; write a new edition and rerun its qualified projection instead.
