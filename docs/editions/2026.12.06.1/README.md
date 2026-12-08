# Router Policy Dataset

**2026.12.06.1** is a curated, source-bound snapshot for offline model/effort routing: **42,408 selected cases**, comprising **41,220 main** and **1,188 auxiliary** cases. Matched contains the same selected cases and is not additive. The original population is 53,469; **11,061** cases remain outside this selected edition for recorded reasons. This is not full-archive annotation completion.

Actual coverage: **55 source variants, 17 families, 6 phases**; splits are **26,438 development / 8,266 probe-support / 7,704 locked-test**. [Counts](docs/SOURCE_COUNTS.md) · [Dataset card](DATASET_CARD.md) · [Edition evidence](docs/editions/2026.12.06.1/QUALIFICATION.md) · [Earlier docs](docs/editions/README.md).

## Load and construct requests

From a clone of this repository:

```bash
python -m pip install .
```

```python
from router_policy_dataset import load_cases, verify, worker_request, routing_view, openai_responses_request
verify('.', version='2026.12.06.1')
cases = load_cases('.', version='2026.12.06.1', track='main', split='development')
case = cases.slice(0, 1).to_pylist()[0]
view = routing_view(case, 'typed_state_judgments', include_phase=False)
context = worker_request(case)
request = openai_responses_request(case, model='your-model-id', max_output_tokens=4096)
```

Builders return dictionaries and send no requests. Never give a router a full evaluator row. Use routing views for router features and qualified source-only worker/provider templates for worker inputs. Models, effort and experimental caps are external.

## Labels and views

This edition retains canonical eight operation tags, 15 demand axes and eight routing views. `.06.1` returns its stored canonical views; the `.06`-only coverage/constant-act/eight-demand analysis projection is not silently applied to this edition. Labels describe workload features, not candidate success or model quality.

## Evidence and limitations

The qualified current worker contexts contain 276 assistant-bearing inputs and 0 linked assistant/tool histories. These are attributed source records, not a model-response matrix or proof of autonomous agent execution. Authentic agent/tool trajectories newly executed by this release: **zero**. No end-to-end agent benchmark is claimed. Phase labels may be constructed task/checkpoint conventions; they do not establish observed execution history.

Task-response generation remains deferred. There is no measured model–effort quality matrix, routing-cost result or empirical cache-saving claim. Candidate models/effort, rate cards, output budgets and optional cache simulations are external. Existing grader contracts/helpers retain their declared scope and external assets/runtime prerequisites. Annotation review negatives and operational exclusions do **not** mean the underlying task is invalid or a worker failed.

Collection ended before full-archive annotation coverage. Current annotations remain incomplete across the full original 53,469 population; the selected public cohort and clean exclusion metadata are distinct from the retained full assessment archive. Source-policy and mechanical inverse checks do not imply fresh all-eight-body native review or human expert review for every case. Main and auxiliary results must be reported separately. Sparse strata and conditional annotation availability limit generalization; reference weights do not remove selection bias.

**Data retain mixed upstream licenses.** See the [source terms table](DATASET_CARD.md#original-sources-and-licensing); MIT covers code only. Old `.03`/`.06` data and tags are preserved.
