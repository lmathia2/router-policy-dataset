# Source messages and qualified worker contexts — 2026.12.07.1

The cumulative release adds 652 cases to the unchanged 42,408 prior cases. **548 additions have linked native assistant-call/tool-result histories**, including all 516 new main-track audit tasks and 32 auxiliary tier-label tasks. They contain 10,534 tool-result messages. Historical calls and results reach the qualified worker templates as native messages; no new live tool execution is enabled. The other 104 auxiliary tier-label cases have no tool-result history at their exact original prefix.

The new main tasks are constructed observation/handoff audits. Auxiliary tasks measure original publisher tier-label agreement. These do not establish original next-action correctness, current-roster model quality, live API acceptance or final agent success. New transport schemas are explicitly not original menus. See [contracts, qualification and reproduction](HISTORY_CHECKPOINTS.md).

Row dataset_version retains each task's original protocol edition. For inherited cases, existing worker framing and graders remain unchanged. The following section describes that inherited 2026.12.06.1 population only.

## Inherited 2026.12.06.1 contexts

This is a source-grounded pre-call/phase-decision routing dataset, not a corpus of newly executed autonomous agent trajectories. Source messages, constructed checkpoints and attributed reported work are distinct from generated worker responses.

## Actual delivered contexts

| Property | Cases |
| --- | ---: |
| Selected cases / qualified current profiles | 42,408 |
| Stored multiple-message inputs | 2,425 |
| Stored inputs with a tool role | 95 |
| Qualified worker contexts with multiple messages | 2,425 |
| Qualified worker contexts with an assistant role | 276 |
| Qualified worker contexts with an assistant tool call | 0 |
| Qualified worker contexts with a tool role | 0 |
| Qualified linked assistant-call/tool-result histories | 0 |

The current qualified contexts contain **zero linked tool histories**. Some stored source records have tool roles, but the qualified protocol can frame that material inside a literal single-user wrapper; stored roles must not be counted as executed native tool interactions. Authentic linked agent/tool rollouts newly executed by this release: zero.

Assistant-bearing provenance is source-specific:

| Source provenance | Assistant-bearing cases |
| --- | ---: |
| CoQA source QA dialogue | 106 |
| Explicit Glaive nonhistorical variant | 8 |
| Glaive source prefix | 62 |
| Constructed checkpoint | 100 |


Original CoQA dialogue and Glaive source prefixes are not responses produced for this routing experiment. Explicit nonhistorical variants and controlled checkpoints remain labeled as such. A phase tag, supplied table, observation-shaped note or proposed plan does not by itself establish an authentic prior agent attempt.

## Correct request boundary

`native_messages` returns stored source roles. `worker_request` and the OpenAI/Anthropic builders return the qualified executed framing, including the literal legacy-wrapper protocol where applicable. Use those templates for workers and `routing_view`/`router_request` for router features; do not give a router the full evaluator row or substitute raw stored roles for qualified framing. Profiles are source-only and do not contain grader answers or annotations.

Builders construct dictionaries only. Live tool execution is disabled in the stored request profile. Models, reasoning effort and experimental caps are external choices. No provider acceptance, task-model performance, end-to-end agent capability or model–effort response matrix is claimed. Task-response generation remains deferred.
