# Canonical checkout and storage

GitHub source of truth: https://github.com/lmathia2/router-policy-dataset

Canonical local path: `~/src/router-policy-dataset`.

## Dataset payloads

All 2,091 tracked Parquet paths (including retained historical editions and binary source assets) are managed by Git LFS at the new main-branch tip. Their existing content is unchanged; manifests, IDs, shard paths and checksums still apply. Files remain sharded by the existing release/source/track layout. Every current Parquet file is below 40 MB, so additional resharding would change pinned manifests without a practical benefit.

Run `git lfs install` before cloning and `git lfs pull` if the working tree contains LFS pointer text rather than Parquet bytes. For a small initial Git download use `git clone --depth 1`; a full-history clone still includes earlier ordinary-Git payloads because history has deliberately not been rewritten. Local Git LFS deduplicates identical payloads by SHA-256 even when several versions or tracks refer to them.

The conversion is a new commit, not a new dataset edition. Existing release tags and downloadable release archives remain immutable and self-contained. GitHub's generated source ZIP/tar archives are distinct from the curated release assets; use Git LFS-aware cloning or the explicitly published dataset archive.

## Local-only material

`local/` is ignored and restricted to the local account. It holds the former workspace and its private recovery archive, raw/gated assets, prior paid experiment records, cached-replay export and old workspace Git metadata. None is uploaded with this change. The old Documents/ChatGPT/Model Routing folder contains only a relocation notice. Open the canonical checkout as the workspace for future work; historical paths may require remapping under `local/previous-workspace`.

The redundant curated snapshot was compared byte-for-byte with the actual GitHub checkout and moved to recoverable Trash. No Trash was emptied, and moving files is not a disk-space reclamation claim. Local migration details are recorded in `local/MIGRATION-2026-12-14.json`.

The public dataset still has 43,060 cases in edition 2026.12.07.1. Companion replay inputs/outcomes are a separate local research resource and have not been newly cleared or uploaded. Upstream license restrictions remain in force. No model-response generation, annotation jobs, purchases or account usage were started by this storage migration.

## Integrity checks

```sh
git lfs fsck
git status --short
```

Use the package verification instructions in [REPRODUCING.md](REPRODUCING.md) to check a specific edition's payload checksums. A clean Git status is not a substitute for its manifest checks. Keep evaluator-only labels and references out of router inputs.
