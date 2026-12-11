# Original data sources and publication scope

## Published curated dataset

The cumulative **2026.12.07.1** release contains **43,060 disjoint cases** (41,736 main / 1,324 auxiliary), across **59 source variants** and **41 distinct declared upstream URLs**. Matched is an overlapping 42,924-case subset. Source variants may share upstream tasks; 59 variants do not mean 59 independent corpora.

Use these authoritative, versioned inventories:

- [All source counts, tracks and evaluation splits](SOURCE_COUNTS.md).
- [Machine-readable source counts](../data/releases/2026.12.07.1/source-counts.csv).
- [Original URLs and source-specific licensing registry](../data/releases/2026.12.07.1/sources.json).
- [Dataset card, source terms and redistribution boundaries](../DATASET_CARD.md).
- [Detailed license review and evidence](license-review.json) and [license notices](../licenses/).
- [Raw-to-case reproduction instructions](REPRODUCING.md), [source augmentation](SOURCE_AUGMENTATION.md), and [recovered history qualification](HISTORY_CHECKPOINTS.md).

Each case retains `source`, `source_url`, `source_license`, `source_task_id`, original split and source/conversation provenance; recovered traces additionally bind raw revisions, hashes, row offsets and prefix cutoffs. Keep these identifiers when producing derived datasets or reporting routing results. Group results by both source and task family, and keep main and auxiliary metrics separate.

All 59 published source variants have locked-test cases. Known component conflicts across evaluation splits are zero under the declared grouping graph; this does not rule out public pretraining exposure or undetected semantic duplicates. See [split policy](SPLITS.md) and [coverage limitations](DATASET-STATISTICS.md).

Mixed upstream data licenses remain in force; MIT applies to repository code. Finding the Right Fit additions are noncommercial and analysis/evaluation only, with no training, fine-tuning or distillation. Source availability does not imply unrestricted reuse. Gated CMU trajectories, uncleared raw traces and private recovery material are not included in this documentation update.

## Companion cached replay (documentation only)

A separate local research export harmonizes existing public benchmark inputs/outcomes. **Its data and raw downloads are not published in this repository.** The following counts describe that local verified export, not extra rows in the curated dataset.

| Upstream source | Selected coverage | Inputs | Existing outcome records | Original source |
| --- | --- | ---: | ---: | --- |
| xRouteBench | Generic text, LoCoMo, LongMemEval | 9,795 | 176,310 | [xRouteBench](https://huggingface.co/datasets/ulab-ai/xRouteBench) |
| Martian RouterBench | Zero-shot | 36,497 | 401,467 | [Martian RouterBench](https://huggingface.co/datasets/withmartian/routerbench) |
| SPROUT | Train, validation, test | 44,241 | 575,133 | [SPROUT](https://huggingface.co/datasets/CARROT-LLM-Routing/SPROUT) |
| AutoBench ARB | Matched questions, answers and grades | 252 | 4,933 | [AutoBench ARB](https://huggingface.co/datasets/AutoBench/router-benchmark-2026-10) |
| LLMRouterBench | Original instance plus identical prompt grouping | 27,203 | 542,571 | [LLMRouterBench](https://huggingface.co/datasets/NPULH/LLMRouterBench) |
| **Total** | | **117,988** | **1,700,414** | |

Inputs contain messages, source identity, split and recorded candidate configurations. Outcomes contain the recorded response, grade, usage and historical cost where available, keyed by input ID and model/optional effort. Every declared cell has a cached outcome and finite nonnegative source score, and each input has at least two recorded configurations. 2,080 xRouteBench records have empty responses and their recorded grades; these are retained attempts, not invented answers.

Source score scales, candidate pools and token conventions differ. Missing effort means unrecorded, not “none”. Cross-source deduplication has not been performed, and exact raw-row/revision provenance is not uniformly preserved by the historical converters. Resolve overlap before training/testing across these sources and report source-specific results. Historical costs are not a substitute for a new external rate card or validated cache simulator.

No blanket redistribution clearance or common data license is claimed for the companion export. Consult each upstream card and its underlying task/model-output terms before reuse or redistribution. Listing the sources here does not add their data to the public release.

## Remaining evaluation work

New model–effort responses for the curated benchmark remain deferred. Preserve source-only routing views, keep evaluator references hidden, satisfy each grader's runtime/assets, and report quality and externally calculated cost per source, family, phase and split. The current release does not measure original-agent continuation correctness, realized cache savings or which new model–effort pair wins.
