# Conversation reconstruction and native-message release contract

This is a source-only data migration. It does not generate candidate responses,
turn source rewards into step labels, or establish native-conversation quality.
The parent edition remains immutable. All native messages and source contracts
must be available in each case row; a runner must not join trajectory tables to
recover its input.

## What is present in the parent

The 2026.11.28.1 edition contains 53,469 disjoint cases: 52,070 main and 1,399
auxiliary. Of these, 38,238 retain a nonempty `state.messages`; 2,486 contain
multiple messages, 257 include a system message, 219 include an assistant
message, and 95 include a tool result. Multiple user messages alone are not a
dialogue. No parent row has a developer message. The old execution protocol
renders its input as text, even when that text contains a role-labelled trace.

These counts describe the immutable public parent, not the larger internal
archive. The contemporaneous parent audit confirms zero split crossings for
stored component IDs, source-world IDs, native task IDs, and worker-input hashes.

## One storage format, explicit execution meaning

Every case should expose the same typed `messages` list. A single-prompt task
has one user message; it does not need invented prior turns. Preserve content
parts, tool-call IDs and argument strings. Preserve the exact upstream source
message separately in provenance when provider-specific fields cannot be sent
unchanged. Do not present removed nulls or normalized provider wrappers as
source-byte identity.

Storage uniformity does not erase the following three task modes:

| Mode | Meaning | Execution boundary |
|---|---|---|
| `single_turn` | A static worker task | One user request, plus only explicitly declared execution instructions. |
| `decision_on_trace` | Classify, compact, audit, or otherwise inspect a historical conversation | Source roles are retained; the active benchmark decision is separately bound. This is a changed execution-authority contract requiring native-protocol qualification. |
| `native_continuation` | Produce the actual next assistant step from a source conversation | Preserve native role order and linked tool events. Original system instructions remain active only if the source contract warrants that interpretation. |

The distinction is critical for existing continuation-looking rows that actually
ask for an execution-state handoff or a finite decision label. Activating their
historical system instructions can change the work being graded. Do not silently
replace that task with solving the original repository issue or completing the
entire agent workflow.

## Recovering raw traces

For each pinned source record, read only source task identity, source messages,
source tool definitions and causal trace events. Do not read rewards, final
patches, test reports, annotated answers, `eval_details`, future assistant text,
or source correctness to select a trajectory or routing boundary.

1. Record shard/file identity, record index, raw source hash and native task/run
   identity. Keep a source inventory for every raw record, including rejects.
2. Recover original system/user/assistant/tool order. A structural reconstruction
   from MathHay `steps`/`rounds` must say so. Missing system prompts, tool results,
   or IDs stay missing; LLM-written replacements are constructed variants.
3. Pair each tool result with exactly one earlier call by native call ID. Reject
   reused IDs, mismatched tool names, duplicate results and dangling calls for a
   closed synchronous checkpoint. Preserve parallel call groups and all their
   results before accepting the next assistant boundary.
4. A checkpoint is a strict prefix before the next assistant decision. Include
   observed earlier assistant text, even if it contains a prior proposed answer;
   exclude all later messages. Do not call an observed next action uniquely
   correct merely because the trace chose it.
5. Select trajectories/checkpoints from causal identity only. Cap the active
   evaluation subset at three checkpoints per underlying native task across
   models, passes and raw sources combined. Keep the complete reconstruction
   archive separate from claims of independent evaluation diversity.
6. Retain menu provenance. SWE-Gym provides a record-level registry. An external
   CMU trace's global/recovered registry is not proof of the exact historical
   tool menu at every decision. Unknown menus exclude tool-choice correctness
   from the primary score; they need not prevent using the observed history for
   other defensible tasks.

## Leakage-free split integration

Construct a transitive union over parent cases and new checkpoints before
assigning any split. Include **inherited `split_component_id`** as an anchor;
rebuilding only world/native/prompt anchors can otherwise split a component that
was joined by an earlier edition's other relationship.

The union must also read identity/lineage edges from **every archived raw run**,
not just the three selected checkpoints. An unselected run can connect a known
native task to another selected task through a shared source question. The first
full archive audit found 185 such component-conflict rows, including 106 crossing
roles, in the selected-prefix-only draft map. The archive converter refused that
map. Full-archive edges must be integrated before freezing active and archive
assignments; selecting a subset does not remove the source relationship.

Use these source-qualified relationships:

- Parent component ID, task-group/world ID, native identity and exact worker-input
  hash. Qualify native row indices by native split when a source restarts them
  (the parent's Spider correction must remain).
- Actual upstream task identity. `swe_verified_coding_gather.source_task_id`,
  external SWE-bench `task_id` and SWE-Gym `instance_id` share repository/issue
  IDs such as `matplotlib__matplotlib-23476`; opaque normalized IDs alone will
  miss these cross-source joins. Group the same issue across runs, phases,
  repositories' naming aliases, and candidate models.
- Tau2 identity is `(domain, native task ID)`, e.g. `airline/12`, never integer
  `12` alone. Also join exact shared user/entity/database observation snapshots
  when they constitute the evaluated source world. A shared simulator/library
  alone is not evidence that two questions are the same task. If evaluating
  unseen database worlds, declare that stronger grouping and hold out entire
  snapshots; do not claim that regime from task-disjoint splitting alone.
- MathHay question identity spans all models and passes. The earlier 1,324 runs
  covered only 75 distinct questions, so the three-checkpoint cap cannot be
  applied separately to every trajectory or file.
- Search task IDs require benchmark/dataset namespace (`browsecomp/2` differs
  from an unrelated task `2`); MCP IDs require their source/server namespace.
- Terminal slugs can conservatively link the same task, but a 0.1.1 external
  trace and Terminal-Bench-2 fixture are not automatically identical runtime
  worlds. Retain revisions and report ambiguous lineage joins.
- Identical full source prefixes and sufficiently substantial exact context
  payloads. Preserve existing Hotpot article/long-sentence, FinQA report,
  OfficeBench workbook component, CoQA story and other document-world groups.
  Do not union every record sharing boilerplate system instructions or one tool
  schema. Do not use gold answers as identity/selection keys.

For a component containing parent rows, assign the most protective parent role:
`locked_test` before `probe_support` before `development`. No old test case can
be demoted. Fresh components may use a deterministic source-qualified hash
allocation. If joins promote old development/support cases into test, publish
the exact movement and require fresh router fitting/calibration and retrieval
indexes; the movement cannot undo historical exposure.

Assert one split per component, world, upstream task, substantial exact context,
and identical source prefix. Build support retrieval only from allowed support
components. Never retrieve siblings of a locked-test component, including raw
trajectory variants omitted from the selected test subset.

## Grader, annotation and replay reuse

Preserve original grader/reference bytes for provenance. Reuse the actual grader
as qualified only when the delegated task, supplied facts, output contract and
authority ordering remain equivalent. Converting a string into a single user
message can meet this condition. A new active system/developer/tool conversation
is a new execution protocol requiring qualification, even if its text matches an
old serialized prompt.

| Existing artifact | Safe treatment after migration |
|---|---|
| Deterministic worker grader | Keep implementation/reference; separately record native-protocol control/qualification state. |
| Recorded next assistant action | Observed behavior, not an oracle or acceptable-tool set. |
| Prior candidate responses/grades | Reuse only for the exact old executed-input/protocol fingerprint. Do not attach as native-conversation outcomes. |
| Source-only state/demand annotation | Retain under its exact source/phase/role condition. If active-role meaning or current task changes, mark review needed. |
| Frozen qualified router view | Retain under the old view condition/hash. Regenerate and qualify a new view rather than silently adding unseen source history. |
| Reconstructed trace without a defensible grader | Keep a self-contained case with `grader_ready=false`; exclude from quality/cost primary comparisons. |

Native-protocol controls should verify unchanged current worker instructions,
system/developer authority, tool result linkage, argument byte preservation,
multimodal parts, absence of future/gold data, output-contract handling and
explicit refusal of incomplete/missing-menu execution profiles. No response
generation is required to check schema and source conservation. Actual model
performance and provider export execution remain deferred.

## Public versus local source coverage

The existing license review explicitly excludes external
`SWE-Gym/OpenHands-Sampled-Trajectories`: public download availability and the
SWE-Gym implementation license do not establish trajectory redistribution rights.
The pinned receipt identifies 6,055 raw trajectories at revision
`baf3a4e4bff514d48ddc08a93a2ade5c126212c7`. Its earlier internal bounded-handoff
conversion selected 697 prefixes from 331 issues, with its own validated grader;
that does not grant publication permission.

MIT Tau2 and Apache-2.0 Terminal-Bench permissions in the current public card
cover selected benchmark-authored tasks. They must not automatically be applied
to CMU-generated agent histories, retrieved website content, copied repository
code, or other material embedded in those histories. Treat unresolved external
trajectory data as local-only until its own rights/provenance are established.
Source transfer approval and local access are not public redistribution grants.

Publish a new version containing only cleared rows. Keep unresolved reconstructed
cases in the local same-schema Parquet catalogue, and publish counts/reasons for
withheld sources without copying their private/restricted content. Do not
overwrite parent editions or claim that public release counts cover all local
raw traces.

## Required release evidence

Report per source and split: raw records inventoried, reconstructed records,
quarantines by reason, distinct native tasks, selected checkpoints, actual
message/role/tool-result counts, verified/unknown menus, grader-ready cases,
native-protocol-qualified views, annotation dispositions, and public versus
local-only coverage. Store input file hashes, conversion/schema/adapter hashes,
split movements and zero-crossing assertions. State explicitly that model-effort
response generation remains deferred.

## Implemented edition and local catalogue

Edition `2026.12.01` stores every public case as typed Arrow `messages`, including
one-user-message cases. The local extended catalogue adds 10,396 selected native
trace checkpoints to the 53,469 parent cases, for 63,865 self-contained cases.
Twelve trace candidates were held by the native-task cap after joining parent
variants, and 66 more by exact SWE problem-statement caps across issue IDs. The full archive preserves 22,637 safe prefixes from 22,778 raw
records, across 3,783 native task groups. These are different scopes; do not add
archive rows to the evaluation case count.

The all-run alias audit found 106 cross-split bridges in the first draft. The
final union includes every archive identity and alias before assigning active
case splits. Zero known active/archive split conflicts remain, and no parent
case split was changed. Existing locked-test cases remain locked test.

The public edition contains the same 53,469 licensed cases; external trajectory
checkpoints and the full archive remain local pending their redistribution
review. TwinRouterBench declares Apache-2.0, Replay Gap CC-BY-4.0 and Finding the
Right Fit CC-BY-NC-4.0 in their downloaded cards. External CMU and SWE-Gym trace
rights are not established by the licenses on their underlying benchmark code.
Declared trajectory licenses also do not silently relicense embedded third-party
materials. Source audit files retain the evidence and publication holds.

`native_messages(case)` returns ordinary role/content/tool-call dictionaries.
`worker_request(case)` preserves source role order and appends the explicitly
delegated current decision/state where needed. Active benchmark instructions
are bound separately by the provider adapter; it does not flatten history into
a single user turn. Static state-only cases retain their original prepared
prompt verbatim as one user message.

`openai_responses_request` and `anthropic_messages_request` construct actual
provider-native request bodies without sending them. Unsupported role/media/
tool schemas fail explicitly. The latter rejects late system/developer messages
that cannot be represented without changing authority.

All old `prepared_worker_prompt`, `worker_protocol`, grader references, source
annotations and eight frozen views remain exact. Their validity is scoped to
their original protocol. New native framing has `requires_contract_review`;
structural request eligibility is distinct from `eligible_for_scored_evaluation`.
The added raw traces have no step grader: observed next actions, final rewards
and run success are not ground truth. No worker responses were generated.

## Load and query one format

```python
from router_policy_dataset import load_cases, load_catalogue, native_messages, worker_request

# Public edition: main + auxiliary, without duplicating the matched subset.
table = load_cases('.', track='all')
case = table.slice(0, 1).to_pylist()[0]
messages = native_messages(case)
request = worker_request(case)
assert request['response_generation_performed'] is False

# Local catalogue: same case schema, plus source-only ungraded trace cases.
table = load_catalogue('/path/to/catalogue-v3', columns=[
    'example_id', 'source', 'evaluation_split', 'message_count',
    'tool_result_count', 'grader_ready', 'execution_qualification'])
```

Parquet shards are storage partitions, not join tables. Each case contains its
messages, current task/state, tools, provenance, split and grader metadata. The
full archive is separately labelled non-evaluation and has the same typed
message representation; it must not be mixed into training or test unfiltered.
Never give the full case row to a model: use `native_router_request`,
`worker_request`, or the supported provider body constructors, which exclude
evaluator references and account/source collection receipts.

## Reproduce

Public-only projection from the immutable parent, without external trace joins:

```bash
python scripts/build_native_conversations.py
```

For the complete local build, use the reconstruction script and pinned inputs
recorded with the local conversion audit. Then pass its `checkpoints.jsonl` and
full `all-trajectory-prefixes.parquet` to `--traces` and `--archive-lineages`, plus
a fresh `--local-out` directory. The full archive lineage input is mandatory
when traces are integrated. Existing edition/output paths are never overwritten.
An integrated public build's component IDs depend on the full source-only alias
audit; public-only rebuilding reconstructs equivalent storage but is a separate
build condition and is not promised to reproduce that combined manifest hash.

## Complete local reconstruction commands

Run from the repository root after installing the package. Inputs must already
be downloaded and pinned; these commands never contact a model provider.

```bash
python scripts/reconstruct_raw_traces.py \
  --external-root /path/to/downloaded/external \
  --raw-root /path/to/project/work/benchmark_v6/raw \
  --project-root /path/to/project \
  --out /path/to/fresh/trace-output

# Build into a scratch repository root so no shipped edition is overwritten.
mkdir -p /path/to/fresh/rebuild/data/releases
cp -R data/releases/2026.11.28.1 /path/to/fresh/rebuild/data/releases/
cp -R router_policy_dataset /path/to/fresh/rebuild/
python scripts/build_native_conversations.py \
  --repo /path/to/fresh/rebuild \
  --traces /path/to/fresh/trace-output/checkpoints.jsonl \
  --archive-lineages /path/to/fresh/trace-output/all-trajectory-prefixes.parquet \
  --local-out /path/to/fresh/catalogue

python scripts/convert_trajectory_archive.py \
  --input /path/to/fresh/trace-output/all-trajectory-prefixes.parquet \
  --output /path/to/fresh/typed-archive \
  --split-map /path/to/fresh/catalogue/trace-task-split-map.json \
  --dataset-version 2026.12.01
python scripts/verify_trajectory_archive.py \
  --archive /path/to/fresh/typed-archive \
  --split-map /path/to/fresh/catalogue/trace-task-split-map.json
```

Keep the documented project-relative raw-source layout for stable native IDs.
The source converter hashes every input file, records raw row locators and pins
all source-prefix identities. Its inventory classifies sources without actual
message/trace data separately. Code-only benchmark repositories do not become
fictional trajectories. Missing or malformed histories remain audited holds.
