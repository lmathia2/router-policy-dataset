# Router Policy Dataset

**Version 2026.12.03** — a new, versioned dataset publication for offline model/effort routing and pre-call decision research. The older `router-policy-bench` repository and internal dataset editions remain unchanged.

- **53,469 public task cases** across 17 families and all six phases.
- **3,237 legacy-protocol-qualified checkpoints** with all four routing representations × phase off/on. This matched track is a subset of the task cases, not extra cases.
- **All 1,803 historical panel dispositions plus 2,318 expansion dispositions** included as metadata, with licensing-held task content omitted.
- **56 published source labels**; exact [original-dataset and source-level counts](docs/SOURCE_COUNTS.md), splits and distinct tasks/worlds.
- Per-source data licenses, source links, publication holds, schema and checksums. **Code MIT does not relicense third-party data.**
- **No model–effort response matrix yet.** Candidates, rate cards and simulated cache conditions remain external.

Read the [dataset card](DATASET_CARD.md), including its full [original-source licensing table](DATASET_CARD.md#original-sources-and-licensing), before reuse.

## Quick start

```bash
git clone --branch v2026.12.03 https://github.com/lmathia2/router-policy-dataset.git
cd router-policy-dataset
python -m pip install .
```

```python
from router_policy_dataset import load_cases, verify, native_messages, worker_request, native_router_request

verify('.')
case = load_cases('.', track='all', split='development').slice(0, 1).to_pylist()[0]
messages = native_messages(case)
worker = worker_request(case)  # Build only; no generation or tool execution.

# Candidate roster, prices and simulated cache state remain separate inputs.
request = native_router_request(
    case,
    candidates=[{'id': 'candidate-1', 'model': 'your-model-id', 'effort': 'low'}],
    rate_card={'unit': 'USD_per_million_tokens', 'rates': {}},
    cache_scenario={'kind': 'cold', 'simulated': True},
)
```

The rate card above is an empty structural example, not a usable pricing policy. No provider calls occur. Give a router the returned safe context/request, **never the full Parquet row**, which contains evaluator-only references. `load_cases(track='main')` reads primary tasks; `track='auxiliary'` reads separately scored native metrics; `track='matched'` reads the qualified public comparison subset. Every matched row contains its own eight frozen views.

Data: [`data/releases/2026.12.03/`](data/releases/2026.12.03/). Validate with `python -m unittest discover -s tests -v`. Native assets/runtimes remain separate where required; see [asset references](docs/ASSETS.json). This is a data/loader release, not a complete portable native-grader runner or a measured routing benchmark result.

## New editions

Use a new version directory and tag for every correction. The exporter refuses to overwrite an existing edition. See [versioning](docs/VERSIONING.md), [publication steps](docs/REPRODUCING.md), and [release notes](docs/RELEASE_NOTES.md).

ANLI is noncommercial-only; SWE source excerpts retain original repository terms. Read the source-specific notices before reuse. Earlier editions remain unchanged. Version `v2026.12.03` adds grouped test coverage for every published source; see [split protocol and historical-exposure limitations](docs/SPLITS.md).

All 56 published source labels now have locked-test cases. The base 2026.11.28 protocol promoted 599 earlier development/support cases. This additive edition preserves that protocol; a router trained on those older memberships still needs a fresh fit. Native single-world subsets remain held out in full.

The earlier expansion added 2,318 task cases with portable graders; this annotation edition preserves them. [Expansion provenance and exact reproduction](docs/EXPANSION.md) distinguish native-backed inputs from constructed CRM/office worlds. The completed expansion review adds 2,184 qualified annotations to existing rows, bringing the matched annotation/view cohort to 3,237. The full dataset retains all 53,469 task cases; the matched subset is not additive.

## Native messages and the extended catalogue

Every case uses a typed message sequence, including single-prompt tasks.

```python
from router_policy_dataset import load_cases, native_messages, worker_request
case = load_cases('.', track='all').slice(0, 1).to_pylist()[0]
messages = native_messages(case)
request = worker_request(case)  # Constructs only; does not call a model.
```

The current public edition preserves 53,469 licensed cases and the original
3,237 protocol-qualified checkpoints, each with eight frozen views. The local extension adds 10,396 reconstructed
agent checkpoints; those remain ungraded and outside native-protocol quality
claims. External raw trajectories are not silently republished. See
[CONVERSATIONS.md](docs/CONVERSATIONS.md) for native API adapters, scoped grader
reuse, full-archive split unions, loading and reproduction, and
[SOURCE_AUGMENTATION.md](docs/SOURCE_AUGMENTATION.md) for the enterprise/chat/
ticket/safety coverage plan. The source annotation campaign is complete. Its 134 exclusions remain documented and outside the matched subset. See [annotation protocol and reproduction](docs/ANNOTATIONS.md). Model-effort response generation remains deferred.
