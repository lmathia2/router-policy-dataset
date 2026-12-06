# Reproduction and verification — 2026.12.06

## Use the published data

The committed Parquet shards are self-contained case records; loading requires no annotation join, provider credentials or raw downloads. Verify their manifest and run the repository tests. The full test suite uses the declared expansion dependencies:

```bash
python -m pip install '.[expansion]'
python -c "from router_policy_dataset import verify; verify('.', version='2026.12.06')"
python -m unittest discover -s tests -v
```

`main` has 7,905 cases and `auxiliary` 889. `matched` is the same 8,794-case annotated cohort and is never added to those counts. The release includes schema, summary, source/upstream counts, 54 source license rules, 74 clean exclusion records and track-specific reference weights.

## Re-export a frozen qualified public input

The current immutable exporter consumes the exact final PUBLIC 102 input and preserves its canonical strings. With that frozen input available, write to a fresh repository destination:

```bash
python scripts/export_curated.py \
  --input /path/to/final-public-cases.parquet \
  --sha256 c6b078a1c1c217f93af7e139bca46f62d16de44c639f8605d08b6c540ee8b6cd \
  --version 2026.12.06 \
  --repo /path/to/fresh-checkout
```

The destination edition must not exist. Do not delete a published directory to bypass this guard. The default clean exclusion metadata is `scripts/exclusions74-public.json`; explicit alternative exclusion inputs require their exact hashes. The export does not resample annotations, run worker models, reapply semantic policies or change request framing. It writes source-partitioned main/auxiliary/matched shards, manifests and actual counts. Reference weights are normalized separately for each track/final split by family→source→component→case.

The monolithic qualified build input and private historical collection environment are distinct from the shipped shards. The publication integrator reproduces export when given its hash-bound input; it does not promise fresh raw LLM annotation reproduction. Current public lineage supports the recorded field/body reverse/replay scope, not arbitrary re-annotation under newer models or taxonomies.

## Source construction and earlier editions

Existing source converters remain available: `prepare_expansion_sources.py`/`expand_sources.py` for declared source-backed/constructed expansions, `reconstruct_raw_traces.py`/`convert_trajectory_archive.py` for their separate historical archive scope, and the earlier repartition/annotation integrators for their corresponding versions. Read [expansion](EXPANSION.md), [conversations](CONVERSATIONS.md), [versioning](VERSIONING.md), original notices and the script's exact inputs. Those converters do not turn the current subset into an autonomous-agent rollout corpus or grant rights to unshipped raw material.

For a new build, finalize source/license selection, groups/splits, native protocol metadata and local readiness FIRST; then join approved source curations and apply the qualified source-copy/scalar policies. Canonical semantic archives bind the complete protected rows. Changing request templates, source metadata or readiness after those archives requires a new qualified projection. Export only the public 102 result; do not sanitize/reproject an already-qualified canonical row and silently discard its lineage.

## Worker requests, assets and grading

The `.06` builders use exact source-bound compiled provider templates in the execution-profile field. Source messages, qualified worker framing and grading authority are distinct contracts. Supply model/effort/output limits externally; the 1,024-token transport default is not a task-specific recommended budget. Builders construct dictionaries only, with live tool execution disabled.

The rows include evaluator-only references and qualified local grader specifications. Portable helpers cover specified contracts, but SQL databases, original workbooks, source repositories, environment images or response-bound semantic judges may still be external. [ASSETS.json](ASSETS.json) and source notices identify references; a reference identifier does not itself ship the asset. Do not claim fully self-contained native execution or treat missing grading assets as worker failure.

There is no worker response matrix, empirical routing-cost table or measured cache-benefit result. Candidate profiles, rate cards and cache scenarios are external; cache conditions are programmatically simulated unless separately measured. This publication/rebuild makes no provider calls and does not run an end-to-end agent.
