# Schema and native-message example — 2026.12.07.1

## Dataset schema

The release uses a self-contained **102-column Parquet case schema**. [Exact field names and Arrow types](https://github.com/lmathia2/router-policy-dataset/blob/v2026.12.07.1/data/releases/2026.12.07.1/schema.json) are pinned to the release tag; DATASET-SCHEMA.json is also attached. `_json` fields are JSON-encoded strings, while `messages` and `lineage_anchors` are native nested Parquet columns. Nullable/legacy fields must not be interpreted as negative labels.

| Purpose | Principal fields | Meaning |
| --- | --- | --- |
| Identity and provenance | `example_id`, `dataset_version`, `source`, `source_url`, `source_license`, `source_task_id`, `source_split`, `source_provenance_json`, `conversation_provenance_json` | Original source, revision, file/row/hash and pre-call cutoff. Row version is task/protocol edition; inherited rows retain 2026.12.06.1. |
| Task and split | `task_family`, `phase`, `phase_provenance`, `case_track`, `evaluation_split`, `native_task_identity`, `task_group_id`, `split_component_id`, `lineage_anchors` | Main/auxiliary scope and grouped development/probe-support/locked-test membership. |
| Source and worker input | `messages`, `message_mode`, `router_input_json`, `prepared_worker_prompt`, `worker_protocol`, `release_execution_profile_json` | Canonical source messages and the exact qualified worker framing. New prepared_worker_prompt serializes the whole native context, not just the shared instruction. |
| Annotations and router views | `annotations_json`, `annotation_method`, `annotation_disposition`, `routing_views_json` | Operation/demand labels and frozen prompt/history/state/judgment views, where qualified. |
| Evaluator-only ground truth | `grader_spec_json`, `grader_requires_external_assets` | Source-scoped grader, reference and prerequisites. Never expose the full evaluator row to the router or worker. |
| Readiness and integrity | `grader_ready`, `evaluation_eligible`, `release_*`, `*_sha256`, message/tool counts | Qualification gates, declared limits and input/template bindings; no candidate-response matrix. |

Canonical nested message shape (optional/null fields shown):

```text
messages: list<struct<
  role: string,
  content: list<struct<type: string, text: string?, uri: string?,
                       mime_type: string?, source_json: string?>>,
  tool_calls: list<struct<id: string, type: string, name: string,
                          arguments: string>>,
  tool_call_id: string?, name: string?, source_message_index: int32?,
  source_metadata_json: string?
>>
lineage_anchors: list<string>
```

Arguments remain JSON strings in stored tool calls. Use `worker_request(case)` to get ordinary native role/content/tool-call messages and `native_router_request(...)` for a safe source-only router input. Use the package loader to unify older null-only nested columns with new history fields; inherited physical types can also be promoted, such as a message index to int64. Candidate model/effort pairs, rate cards and simulated cache conditions are supplied externally.

## Real example: checkpoint input and expected output

Case **`trace-audit/a75154fecd8c756907a5ce877b096d2b`**, source `trace_audit__replay_gap`, task `sphinx-doc__sphinx-9711`, split `development`. The record contains **32 messages**. The following is an abridged display of its last historical call/result; earlier messages and optional metadata are omitted here only. The dataset retains the full prefix.

```json
[
  {
    "role": "assistant",
    "content": [
      {
        "type": "text",
        "text": "I need to look for any other files that might be relevant to the `needs_extensions` check and version comparisons. Let me search for more files.\n\n\n\n\n"
      }
    ],
    "tool_calls": [
      {
        "id": "chatcmpl-tool-880517cecc86c6fc",
        "type": "function",
        "name": "bash",
        "arguments": "{\"command\": \"find . -name '*.py' | grep -i version\"}"
      }
    ]
  },
  {
    "role": "tool",
    "content": [
      {
        "type": "text",
        "text": "<returncode>0</returncode>\n<output>\n./utils/bump_version.py\n./tests/roots/test-versioning/conf.py\n./tests/test_versioning.py\n./sphinx/versioning.py\n</output>"
      }
    ],
    "tool_call_id": "chatcmpl-tool-880517cecc86c6fc"
  }
]
```

The final delegated request asks for the last three completed calls, their explicit exit codes/statuses, and the supplied gate rule. Evaluator-only expected output for this case:

```json
{
  "gate": "investigate_failure",
  "recent_calls": [
    {
      "arguments": {
        "command": "cat ./utils/checks.py"
      },
      "exit_code": 0,
      "status": "success",
      "tool": "bash"
    },
    {
      "arguments": {
        "command": "find . -name '*.py' | grep -i needs_extensions"
      },
      "exit_code": 1,
      "status": "failure",
      "tool": "bash"
    },
    {
      "arguments": {
        "command": "find . -name '*.py' | grep -i version"
      },
      "exit_code": 0,
      "status": "success",
      "tool": "bash"
    }
  ]
}
```

The recorded exit code 1 yields `investigate_failure` under that rule. This does not establish whether the original Sphinx task was solved, or what the correct next agent action would be.

Load just this record and construct requests without generating a response:

```python
import pyarrow.parquet as pq
from router_policy_dataset import worker_request, native_router_request

case = pq.read_table(
    "data/releases/2026.12.07.1/main/trace_audit__replay_gap-0002.parquet",
    filters=[("example_id", "=", "trace-audit/a75154fecd8c756907a5ce877b096d2b")],
).to_pylist()[0]

worker = worker_request(case)  # preserves native messages; sends nothing
router = native_router_request(
    case,
    candidates=[{"id": "candidate-low", "model": "your-model", "effort": "low"}],
    rate_card={"unit": "USD_per_million_tokens"},
)
```

The router returns a candidate ranking. After the deferred response matrix is generated, evaluation looks up the selected pair's graded quality and computes cost under the supplied rate card/cache scenario. The expected audit output above is for evaluators, not part of that router request.

