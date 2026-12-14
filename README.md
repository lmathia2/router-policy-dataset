# Router Policy Dataset

**Current self-contained download: [v2026.12.14.1](https://github.com/lmathia2/router-policy-dataset/releases/tag/v2026.12.14.1).** This packaging release includes hydrated data, code, graders, source/license documentation and checksums. The current data edition remains `2026.12.07.1` with 43,060 cases. Git and LFS are not required to load the downloaded package.

**2026.12.07.1** adds qualified tasks over recovered tool histories to the unchanged **42,408** cases in `2026.12.06.1`.

| Coverage | Cases |
| --- | ---: |
| Cumulative release | 43,060 |
| Main track | 41,736 |
| Auxiliary track | 1,324 |
| Added observed-history audit tasks | 516 |
| Added exact-prefix publisher tier-label tasks | 136 |
| Added cases containing linked tool histories | 548 |

There are **59 source variants, 18 task families and six phase categories**. The additions use a constructed verify checkpoint; they do not add observed original-agent phase labels. The additions are split into **199 development, 52 probe-support and 401 locked-test cases**. Finding the Right Fit additions are all locked-test. Existing splits and all 410 inherited case shards are unchanged. Matched contains 42,924 cases and is a subset, not extra data.

## Load

```python
from router_policy_dataset import load_cases, worker_request, native_router_request
cases = load_cases('.', version='2026.12.07.1', track='all')
import pyarrow.compute as pc
history_cases = cases.filter(pc.equal(cases['dataset_version'], '2026.12.07.1'))
case = history_cases.slice(0, 1).to_pylist()[0]
request = worker_request(case)  # constructs native messages; sends nothing
assert request['tools_execution_allowed'] is False
```

Each case remains self-contained. Row `dataset_version` identifies its task/protocol edition: inherited rows retain `2026.12.06.1`; added rows use `2026.12.07.1`. The containing release is identified by its directory/manifest. Stored tool histories reach the new worker templates as native assistant calls and linked tool results, rather than a flattened user prompt. Historical transport schemas are explicitly constructed, do not claim to recover original tool menus, and are disabled with `tool_choice=none`.

## What is qualified

The 516 new main tasks produce a factual handoff audit of the last three completed calls and apply an explicit supplied gate rule. Their exact JSON graders are recomputable from pre-call observations. The 136 auxiliary cases measure agreement with the publisher's original TwinRouterBench BFCL tier label at its exact original prefix; they do not establish quality for a new model roster. Main/auxiliary scores must be reported separately.

Every addition was checked against its original raw prefix and file hash, both provider templates, positive/negative grader controls, and the graph including 22,637 archived runs. These are offline qualification checks; no live provider acceptance or original-agent continuation correctness is claimed. Candidate response generation remains deferred.

[Dataset card](DATASET_CARD.md) · [Exact source counts](docs/SOURCE_COUNTS.md) · [History tasks, exclusions and reproduction](docs/HISTORY_CHECKPOINTS.md)

**Mixed source licenses remain in force.** Finding the Right Fit additions are noncommercial, analysis/evaluation only: no training, fine-tuning or distillation. See the dataset card and source terms. Earlier release tags are preserved.

## Documentation and benchmark status

- [Dataset card and source licensing](DATASET_CARD.md)
- [Original sources, provenance and companion replay sources](docs/DATA_SOURCES.md)
- [Coverage, quality, diversity and limitations](docs/DATASET-STATISTICS.md) · [machine-readable statistics](docs/DATASET-STATISTICS.json)
- [Exact counts by source and split](docs/SOURCE_COUNTS.md)
- [Schema and real native-message input/output example](docs/DATASET_SCHEMA.md) · [schema summary JSON](docs/DATASET-SCHEMA.json)
- [History qualification and exclusions](docs/HISTORY_CHECKPOINTS.md)

To obtain the published data, download the [v2026.12.14.1 self-contained release](https://github.com/lmathia2/router-policy-dataset/releases/tag/v2026.12.14.1), extract its archive, then run `python -m pip install -e .` inside the extracted repository. Install declared grader assets/runtimes separately where required.

### Two evaluation resources, separate scopes

| Resource | Coverage | Availability |
| --- | --- | --- |
| Curated routing tasks v2026.12.07.1 | 43,060 cases; 59 source variants, 18 task families, six phase categories | Published in this repository/release |
| Companion cached replay | 117,988 inputs and 1,700,414 existing outcome records from five benchmarks | Local research export; documentation only here, data not included or cleared for blanket redistribution |

The companion uses previously published outcomes, not newly generated answers for the curated cases. These are different benchmarks; their counts and quality metrics must not be pooled without an explicit evaluation design. [Source coverage and limits](docs/DATA_SOURCES.md#companion-cached-replay-documentation-only).

**Next evaluation step is deferred model–effort response generation and grading.** Candidate rosters/efforts, rate cards and simulated cache scenarios are external experiment inputs. Readiness flags do not establish measured model quality, cost savings or live provider acceptance. Source-specific asset/runtime requirements still apply.

This documentation update leaves dataset files and release tags unchanged. Private recovery archives, gated raw downloads, account/run logs and local cleanup manifests are excluded from publication.

## Canonical checkout and large-file storage

Use **`~/src/router-policy-dataset`** as the single local checkout, with this GitHub repository as the source of truth. Dataset Parquet files are stored through **Git LFS**, retaining the existing source/track shards and byte-identical payloads. See [storage and migration details](docs/STORAGE.md).

```sh
git lfs install
git clone --depth 1 https://github.com/lmathia2/router-policy-dataset.git ~/src/router-policy-dataset
cd ~/src/router-policy-dataset
git lfs pull
python -m pip install -e .
```

`local/` is ignored local recovery/research material, not part of the dataset or GitHub publication. New model–effort response generation remains deferred.
