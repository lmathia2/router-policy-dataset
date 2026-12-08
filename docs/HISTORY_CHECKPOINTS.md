# Recovered history checkpoints — 2026.12.07.1

This cumulative release retains every case and all 410 case shards from
2026.12.06.1 byte for byte, then adds 652 cases. There are 516 constructed
observation-audit tasks and 136 auxiliary publisher-tier agreement tasks.
548 additions contain linked assistant calls and tool results. No new
model–effort responses, live agent executions or provider requests were run.

## Contracts

The main audit task asks for a factual handoff record of the last three
completed calls, in result-arrival order. Each record contains the tool name,
argument JSON, an explicit exit status or null, and success/failure/unknown.
The supplied gate rule reports `investigate_failure` if any recorded status
fails; otherwise `inspect_unknown_status` if any status is unknown; otherwise
`proceed_to_next_step`. These are constructed checkpoint rules. They are not
original-task completion labels or claims that a tool's reported output is true.

The source tier task asks for the original TwinRouterBench BFCL tier at its
exact original prefix. It is a separate auxiliary label-agreement diagnostic;
the source tier is neither reassigned to intermediate prefixes nor interpreted
as a success label for an arbitrary model–effort candidate. The publisher labels
were not independently execution-verified by this release.

```python
import json
import pyarrow.compute as pc
from router_policy_dataset import load_cases, native_router_request
from router_policy_dataset.grading import grade

cases = load_cases('.', version='2026.12.07.1', track='main')
new = cases.filter(pc.equal(cases['dataset_version'], '2026.12.07.1'))
case = new.slice(0, 1).to_pylist()[0]
request = native_router_request(
    case,
    candidates=[{'id': 'candidate-low', 'model': 'your-model', 'effort': 'low'}],
    rate_card={'unit': 'USD_per_million_tokens'},
)
# Never send the full evaluator case to a router or worker.
# Once generation is explicitly started later:
# result = grade(case, candidate_response_text)
```

Unknown/missing responses remain unknown. Malformed JSON, duplicate keys,
wrong argument/tool/status/gate values and extra fields fail the exact contract.
Partial gate accuracy and recent-call exact match are diagnostic submetrics;
the primary pass metric requires the whole contract. These graders do not
score original-agent next actions, original tool choice, patches, terminal run
rewards, or unrestricted future agent execution.

## Native representation

All histories are retained as typed `messages`; a constructed user request is
appended after the recorded cutoff. Historical call IDs, argument values,
result order and content remain native. Provider/debug metadata is excluded
from execution. Both provider templates disable new tool calls. Permissive
historical transport schemas support native API representation only: they do
not assert original tool-menu availability. Transport and actual available
tools are separate, and no original-menu tool-choice correctness is scored.

New state/demand annotations describe the explicit constructed contract. They
are mechanically checked, not independent expert or LLM reviews. The verify
phase is caller-constructed, not recovered original agent phase. The raw and
typed-state views retain source history; this is not a new optimized compaction
benchmark. The source-tier auxiliary cases have no qualified judgment-view
annotations and are excluded from the strict matched comparison cohort.

New history storage uses the canonical `MESSAGE_TYPE`, including string call
IDs and structured calls. Loaders unify schemas across old null-only and new
history-bearing shards before reading them. A Parquet consumer bypassing this
loader must likewise unify schemas rather than adopting the first shard's type.

## Splits and provenance

The additions are split into **199 development, 52 probe-support and 401 locked-test cases**. Finding the Right Fit additions are all locked-test. The complete grouping audit includes the
22,637-run archive, even unselected runs that can bridge sources. Previous
locked-test cases are never demoted; in this build no inherited split changed.
Official BFCL IDs were restored from the original normalized item metadata, linking older hashed public IDs to the new Twin prefixes. The full native request, including history, determines request identity; shared final instruction text alone does not. The hashed alias graph in `split-lineage-graph.parquet` exposes those known
relationships without distributing the held raw content. No known relationship
crosses splits. This is not a claim about public pretraining or undetected
semantic paraphrases. Do not calibrate, train or select thresholds on the new
test cases.

Every added row retains source URL, original source/task identity, source file,
row offset, file hash, source revision, transformation and cutoff provenance.
`source` groups by normalized task variant. `original_source` and
`original_dataset` in `source_provenance_json` support grouping by the original
trace publisher and underlying benchmark. Keep those two source levels distinct.
Row `dataset_version` is its task/protocol edition; inherited rows keep
2026.12.06.1. The release manifest identifies the cumulative 2026.12.07.1 edition.

## Qualification, holds and licensing

All 652 admitted prefixes were reread from their raw containers and matched
under the declared source-only normalization. Twenty-five original containers
were rehashed. Every addition passed both provider-template checks and
gold/wrong-answer/malformed/duplicate-key/absent-response grader controls.
The public `history-qualification.json` records the completed checks. No live
provider acceptance or outcome-matrix completeness is claimed.

The 10,396 recovered checkpoint candidates yielded 5,798 locally qualified
audit contracts. Local qualification does not establish public redistribution
rights. SWE-Gym sampled data lacks a card license; its code license is not used
as a substitute. Gated CMU traces also remain unpublished. Other Twin workloads
remain held for embedded-source review; only BFCL is admitted in this addition.
Provider-format holds, malformed arguments, overlong histories/answers and
cases before any completed tool result are also recorded. Detailed metadata-only
dispositions are in `history-dispositions.json`.

Finding the Right Fit is noncommercial and analysis/evaluation only; no model
or router training, fine-tuning or distillation is permitted under the recorded
publisher terms. Its additions remain locked-test. Replay Gap is CC-BY-4.0;
embedded SWE repository code retains its original terms and notices. Twin BFCL
retains publisher Apache-2.0 declarations and upstream attribution. No wrapper
license supersedes embedded third-party rights. Original notices are retained.

The 652 additions are capped at three per new native task across audit and tier
variants. Selection uses source identities, not target tier, reward or gate.
These are repeated checkpoint views of fewer underlying tasks, not 652
independent original problems. Original source/task/component counts ship in
the exact source-count files. Larger local archives retain repeated runs and
must not be counted as independent task diversity.

## Maintainer reproduction

Use Python 3.10+ with the repository's existing PyArrow dependency. From the
workspace root containing this checkout and the saved reconstruction:

```bash
work/benchmark_v6/venv/bin/python -B router-policy-dataset/scripts/build_history_release.py \
  --repo router-policy-dataset \
  --traces work/benchmark_v6/native-conversations-v1 \
  --external /path/to/data/raw/external \
  --evidence work/tool-history-release-v1/source-evidence \
  --work /path/to/new-build-work

work/benchmark_v6/venv/bin/python -B router-policy-dataset/scripts/verify_history_release.py \
  --repo router-policy-dataset \
  --external /path/to/data/raw/external \
  --archive work/benchmark_v6/native-conversations-v1/trace-output-v2/all-trajectory-prefixes.parquet
```

Build in a clean checkout with the parent release present and no new release
directory: the builder refuses to overwrite an edition. Existing raw roots,
source-prefix inventory, catalogue and source evidence are explicit inputs;
the commands do not download or execute remote code. Prior raw-conversion
instructions remain in the earlier reproduction documents. Gated or uncleared
raw sources are not bundled publicly. Full maintainer reconstruction needs
authorized local access; loading and using the published cases does not.

The verifier rederives all new audit references from the histories and checks
every original source prefix, file hash, source tier, provider body and lineage
graph. It also recomputes reference weights for the new cumulative population.
Use a separate disposable checkout for that verification because it materializes
qualification metadata and canonical annotations. Published tags remain immutable.
