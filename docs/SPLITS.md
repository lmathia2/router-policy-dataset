# Current additive edition

Version 2026.11.28.1 preserves the base split assignments below and adds independently grouped native/source-derived and procedural worlds. See [the expansion protocol](EXPANSION.md) and its separate native/procedural coverage table. All 56 published source labels have test cases; no prior role changes occur.

# Grouped source-complete split protocol — 2026.11.28

This is a new retrospective split edition of v2026.11.27.1. Task membership, worker inputs, graders, annotations and all frozen router views are unchanged. 599 rows move from development/support into locked test. All previous test rows stay test. Nothing moves from test into training/support.

## Six previously missing original datasets

| Dataset | Development | Probe support | Locked-test cases | Locked-test components |
| --- | ---: | ---: | ---: | ---: |
| CL-Bench | 0 | 0 | 56 | 1 |
| FinQA | 1,575 | 0 | 395 | 77 |
| Tau2 | 51 | 0 | 15 | 4 |
| OfficeBench | 0 | 0 | 6 | 1 |
| WinoGrande | 206 | 22 | 57 | 57 |
| HotpotQA | 7 | 1 | 2 | 2 |

CL-Bench and OfficeBench each have one shared source world. All their cases are held out; neither provides within-source development/support data. Their many checkpoint rows are not independent source worlds. Terminal-Bench regex also has a single component and is test-only. Additional GSM8K phase variants gain test coverage by moving their entire related worlds, including sibling phases.

## Deterministic construction

1. Verify the immutable public parent manifest. Read only identifiers, original split assignments and pre-call task inputs to construct splits; never use candidate responses, scores, graders or annotation judgments for selection.
2. Union every original source-world group, shared native task identity, identical worker-prompt SHA256 and identical nonempty canonical state of at least 160 characters. All members of a transitive component must share one evaluation split. Short shared boilerplate is not a grouping key.
3. Correct Spider task identity aliases: original integer indices restart in each native source split, so qualify them with the original source split. Preserve the original task index and source_split columns. Earlier apparent cross-split integer ID collisions were unrelated indexed questions, not demonstrated repeated answers.
4. A component containing a previous test case remains test. Otherwise preserve its split; if previously separate groups join, prefer support over development. No test component can enter development/support.
5. For each source variant still without test coverage, order its components using SHA256 of the fixed protocol seed, source label and component ID. Hold out complete components until at least 20% of that variant's cases are test; never cut a component to meet an exact percentage. Existing test-covered sources are not otherwise balanced. If a source has only one component, hold out the entire component.
6. Apply assignments consistently to main, auxiliary, matched and published-panel metadata. Store every old/new split and reason in split-assignments.parquet. Preserve all source payloads, graders, annotations and views byte-for-byte. Update coverage from actual output rows.
7. Assert zero split crossings for original worlds, corrected native tasks, exact worker inputs, exact nontrivial states and union components. Assert test coverage for all 52 source labels and preservation of every old test ID. Verify parent files remain unchanged.

## Use and contamination boundary

Independently checked all 1,970 FinQA cases: none of their 784 exact report payloads cross splits.

Train and tune only on this edition's development/probe-support sets, and evaluate only on its locked-test set. Use split_component_id as the resampling/grouping unit; report source-level sample size in components as well as cases. The matched annotated holdout is a subset of the task holdout, and some sources have no qualified matched test rows; the CSV files report this explicitly.

A router already trained, calibrated or selected using parent development/support examples may have seen the 599 promoted rows. Retrain/recalibrate and rebuild any retrieval/support index from scratch using this edition before treating these as held out. Relabeling them cannot erase historical exposure. This is not a newly collected, privately unseen test set. Prior public release and possible pretraining contamination remain limitations. The audit establishes the listed exact/group invariants, not absence of all semantic near-duplicates or unknown shared provenance. Tiny sources, especially one-world sources, cannot support precise domain-wide generalization claims.

## Reproduce

From the repository root with dependencies installed, create a fresh build directory containing only the immutable parent data:

```bash
router_rebuild_dir=$(mktemp -d)
mkdir -p "$router_rebuild_dir/data/releases"
cp -R data/releases/2026.11.27.1 "$router_rebuild_dir/data/releases/"
python scripts/repartition_public.py --repo "$router_rebuild_dir"
python -m unittest discover -s tests -v
```

The output is `$router_rebuild_dir/data/releases/2026.11.28`. Its destination must not already exist. The unit-test command checks the committed edition in the original repository. The splitter itself validates every rebuilt row and refuses an existing destination; published editions are never deleted to bypass this guard. No provider calls, response generation or model-annotation work occurs. The split seed, script hash, parent manifest hash, per-case assignments and audit are published with the edition.
