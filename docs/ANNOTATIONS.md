# Reviewed annotation edition 2026.12.03

This is the **full 53,469-case public dataset**, with 2,184 newly qualified annotations overlaid on existing source rows. Together with 1,053 preserved matched cases, **3,237** cases have all four frozen representations with phase on/off. These are not additional tasks.

## Load the intended population

```python
from router_policy_dataset import load_cases, routing_view
all_cases = load_cases('.', version='2026.12.03', track='all')  # 53,469
matched = load_cases('.', version='2026.12.03', track='matched')  # 3,237
case = matched.slice(0, 1).to_pylist()[0]
view = routing_view(case, 'typed_state_judgments', include_phase=False)
```

Do not give a router the full row: it contains evaluator-only grader references. Roster, rate card and simulated cache scenarios remain separate inputs. Matched is a subset, not additive. Source task grader readiness and annotation-view readiness are separate; most task cases are outside the reviewed matched cohort.

## Annotation and review contract

The 2,318-case expansion uses source-only state/demand extraction and a separate fresh Codex reviewer, both GPT-6.2-Sol / medium. Nine semantic/source checks, exact evidence witnesses, honest unknowns and at most two semantic repairs preceded strict view qualification. No human or cross-provider independence is claimed. Caller phase and future worker responses were hidden from annotation/review. Every newly accepted case retains all eight frozen legacy-worker routing views. Grading authority applies to the original prepared worker protocol, not automatically to the native-message adaptation.

The remaining 134 cases are outside matched: 91 bounded semantic failures, 42 structural/source-witness failures and one review interrupted by transport. Their source task rows and graders remain available; their missing verified annotations never become model-performance labels. These quality filters make matched conditional rather than representative of every source task.

## Exact offline reproduction

In a fresh checkout with Python dependencies installed:

```bash
pip install '.[expansion]'
python scripts/integrate_annotations.py --version 2026.12.03 --parent 2026.12.01
python -m unittest discover -s tests -v
```

The destination must not exist. On a checkout of this published tag, select a **new** version for a trial rebuild, or reproduce the version in a temporary checkout of the parent tag with this integrator and the bundled inputs copied in. Never delete or overwrite a published edition.

The public-safe source snapshot is `assets/annotation-expansion-v1/`: 2,184 annotation/view records, all 2,318 dispositions and content hashes. Every accepted record binds the exact worker prompt, router input and grader hash. `prepare()` whitelists only publication fields; no private paths, provider/account receipts, usage, budget history or candidate results are copied. Source-derived annotation text retains the applicable source licenses in the dataset card. These artifacts reproduce integration, not provider sampling or the private collection environment.

The integrator verifies the parent and annotation input hashes, refuses an existing edition, joins by stable case ID only during the build, validates exact payload bindings, preserves all task/trace/split/qualification fields, writes self-contained shards and expands matched. Runtime consumers perform no annotation joins. It regenerates source/upstream counts and annotation coverage from published rows. The new manifest binds the parent, inputs, integration code and helper hashes. Historical audit documents copied from the parent retain their historical scope; `annotation-audit.json` describes this edition.

For maintainers preparing a new public-safe snapshot from a completed local campaign, `--checkpoint /path/to/completed/checkpoint` invokes the same whitelist before integration. The input snapshot destination must not exist. Original raw CLI logs and credentials are never required by public consumers.

## Preserved scope and pending work

Every prior edition remains immutable. All source instances, messages, grader references, split components/roles, native execution gates and inherited annotations/views remain exact. Public native-message execution qualification is still zero. Public licensing holds on external raw trajectories remain unchanged; their local archive is not silently added. Candidate model-effort response generation and grading remain deferred; no empirical routing quality/cost result is claimed.

See `data/releases/2026.12.03/annotation-coverage.{csv,json}`, `source-counts.{csv,json}`, `upstream-counts.{csv,json}`, `summary.json`, `annotation-audit.json` and `all-panel-dispositions.parquet` for exact populations. The original licensing inventory, ANLI noncommercial restriction and source-specific share-alike/attribution conditions continue to apply.

The [release validation report](ANNOTATION_VALIDATION.json) records the 67 passing checks and byte-identical offline rebuild of all 317 release files.
