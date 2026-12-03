# Reproduce the publication projection

End users can use the committed Parquet files directly; original raw source access is not needed for loading. Verify the file manifest before use. The exact normalized-parent catalogue, annotated-panel and cohort hashes are in the edition manifest. Original upstream revisions are included when retained; missing raw revisions are not inferred.

Maintainers with the hash-bound parent release and original view adapter can recreate the export with:

```bash
python scripts/export_public.py \
  --catalogue /path/to/normalized-quality-release \
  --panel /path/to/completed-annotation-snapshot \
  --cohort /path/to/frozen-conditional-cohort \
  --internal-adapter /path/to/qualified-annotation-view-adapter \
  --repo /path/to/a-fresh-checkout
```

The edition destination must not already exist. For later editions change the version, update the publication policy/evidence and write to a new path. Never delete a published edition to bypass this guard. This is not a complete raw-to-normalized construction pipeline, native grader environment or automatic license-clearance tool. The original annotation procedure/native qualification records remain outside this public package; publisher license metadata and source declarations included here support the publication decisions.

The exporter:

1. Reads the immutable normalized parent and qualified cohort; never edits them.
2. Inventories every original source and its publication decision.
3. Selects source/subset content covered by the recorded publisher license review; holds uncleared domains/content and tasks with host-specific paths.
4. Preserves exact original worker input strings/hashes; exports native reference contracts and flags external grader assets.
5. Extracts source-only annotation values without private collection receipts; reconstructs eight qualified views and checks each against its frozen source-view hash.
6. Replaces source-component/task identifiers with deterministic SHA256 aliases; verifies no component crosses splits and no task appears more than three times.
7. Exports self-contained Parquet shards, all-panel disposition metadata, source licenses, counts, schema and content hashes. No provider/account calls occur.

Model/effort responses and native runtime assets are not silently fabricated. Grading requires each source's declared contract and, where needed, the external runtime/asset. Prices and simulated cache policies remain separate evaluation inputs.

Version 2026.11.27.1 uses `docs/license-review.json` as the explicit publication policy; CoQA is domain-filtered and QMSum is limited to exact transcript-matched Academic/Product records. The selected LegalBench configurations are recorded in `docs/legalbench-case-subsets.json`. SWE repository notices are bundled per pinned instance/commit. The policy and statistics implementation hashes are in the edition manifest. `source-counts.*` and `upstream-counts.*` are generated inside the export from the actual published rows, not estimated from source inventory totals.

For the current 2026.11.28 split edition, use `scripts/repartition_public.py` on the immutable public 2026.11.27.1 parent; see [the exact protocol](SPLITS.md). This needs neither private parent catalogues nor the internal view adapter.

Current additive edition 2026.11.28.1: see [the expansion protocol](EXPANSION.md) for source-snapshot conversion, offline deterministic rebuild and portable grading. No internal annotation adapter or provider call is needed.

Current reviewed annotation edition 2026.12.03: use [ANNOTATIONS.md](ANNOTATIONS.md) and `scripts/integrate_annotations.py`. The full 53,469 cases are retained; only 2,184 existing cases gain verified annotations. No model-effort response generation is part of the rebuild.
