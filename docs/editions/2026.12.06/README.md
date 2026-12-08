# Router Policy Dataset

**2026.12.06** is a curated, annotated release for offline model and reasoning-effort routing research: **8,794 cases**, comprising **7,905 primary tasks** and **889 auxiliary native-metric cases**. All cases have canonical state/demand annotations and eight routing views. The matched track contains the same 8,794 cases and is a subset, so it is never added to the main/auxiliary total.

The edition covers **17 families, six phases and 54 source variants**, with locked-test cases for every variant. Its evaluation splits contain **7,305 development / 549 probe-support / 940 locked-test cases**. There are 7,431 split components and 8,672 native identities. Small holdouts remain exploratory. [Coverage](docs/SOURCE_COUNTS.md) · [Splits](docs/SPLITS.md) · [Dataset card](DATASET_CARD.md)

This is a quality-focused subset of the retained **53,469-case 2026.12.03 archive**. It makes no claim that all 53,469 cases have the new annotation qualification. Earlier data and the [earlier root documents](docs/editions/README.md) remain available.

## Load and construct requests

```bash
python -m pip install .
```

```python
from router_policy_dataset import load_cases, verify, worker_request, routing_view
from router_policy_dataset import openai_responses_request

verify('.', version='2026.12.06')
cases = load_cases('.', version='2026.12.06', track='main', split='development')
case = cases.slice(0, 1).to_pylist()[0]
context = worker_request(case)  # Qualified worker context; no model call.
view = routing_view(case, 'typed_state_judgments', include_phase=False)
request = openai_responses_request(case, model='your-model-id', max_output_tokens=4096)
```

Builders return dictionaries and send no requests. For this edition they use source-bound, qualified provider templates. The model, reasoning effort and experimental output budget are external choices. The shipped 1,024-token transport default is a placeholder; override it for the experiment and record the chosen cap. Read [request framing and grading scope](DATASET_CARD.md#worker-input-and-native-protocols).

Never give a router the full row: it includes evaluator-only references. Use `routing_view`/`router_request` for routing features and `worker_request` or provider builders for worker inputs. Stored `native_messages` are useful source records; they are not a replacement for the edition's qualified framing. Candidate rosters, rate cards and programmatically simulated cache scenarios remain external.

## Canonical labels and routing features

The canonical files retain **eight operation tags, 15 demand axes and all eight views**. For `.06`, the router getter removes administrative state-coverage flags and the constant response-only `act` feature. Fact statements, current blockers and source instructions stay available. Fifteen demand axes remain the default; a predeclared global eight-axis experiment can use:

```python
axes = ('retrieve_evidence', 'ground_claims', 'integrate_evidence',
         'derive_result', 'plan_actions', 'maintain_state',
         'reason_about_executable_behavior', 'satisfy_output_contract')
view = routing_view(case, 'typed_state_judgments', demand_axes=axes)
```

Use the same mask for every source and row. Canonical labels and worker inputs stay unchanged. Labels describe source workload features; they are not model-quality ground truth. Source-policy corrections and AI review histories are recorded honestly; no universal fresh eight-body model review or human-expert review is claimed. See [annotations](docs/ANNOTATIONS.md).

## Evaluation and reuse

There is **no model–effort response matrix, measured routing-cost table or empirical cache-saving result yet**. Response generation and source-specific grading remain separate work. The package includes grading specifications and portable helpers for their declared scope; external databases, workbooks and runtimes are still needed where referenced.

Report primary and auxiliary results separately. Reference weights are supplied independently for `main`, `auxiliary` and `matched`, normalized within each final split by family → source → component → case. They are an exploratory balanced reference, not a mandatory workload mixture or a correction for selection bias.

**MIT applies to code, not all data.** The [54-variant licensing table](DATASET_CARD.md#original-sources-and-licensing) retains upstream attribution and conditions, including ANLI's noncommercial restriction, SWE repository terms and the PAWS notice. Read [reproduction](docs/REPRODUCING.md) and [release notes](docs/RELEASE_NOTES.md) before reuse. No end-to-end agent results or genuinely autonomous trace coverage are claimed.
