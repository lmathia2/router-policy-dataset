# Canonical checkout and storage

GitHub source of truth: https://github.com/lmathia2/router-policy-dataset

Canonical local path: `~/src/router-policy-dataset`.

## Dataset payloads

All 2,091 tracked Parquet paths (including retained historical editions and binary source assets) are managed by Git LFS at the new main-branch tip. Their existing content is unchanged; manifests, IDs, shard paths and checksums still apply. Files remain sharded by the existing release/source/track layout. Every current Parquet file is below 40 MB, so additional resharding would change pinned manifests without a practical benefit.

Run `git lfs install` before cloning and `git lfs pull` if the working tree contains LFS pointer text rather than Parquet bytes. For a small initial Git download use `git clone --depth 1`; a full-history clone still includes earlier ordinary-Git payloads because history has deliberately not been rewritten. Local Git LFS deduplicates identical payloads by SHA-256 even when several versions or tracks refer to them.

The conversion is a new commit, not a new dataset edition. Historical Git tags remain unchanged. Superseded release downloads and reports are preserved byte-for-byte in the new release's historical-assets archive before older release entries are removed. GitHub's generated source ZIP/tar archives are distinct from the curated release assets; use Git LFS-aware cloning or the explicitly published dataset archive.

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

## Self-contained release v2026.12.14.1

Download `router-policy-dataset-v2026.12.14.1.tar.gz` and `SHA256SUMS` from the latest release. The main package contains the hydrated tracked public repository, including all nine retained data directories, rather than Git LFS pointer text. Its current edition is still 2026.12.07.1; historical directories are not extra current cases. The package has `PACKAGE-SHA256SUMS` for every packaged public file and a `RELEASE.md` with loading commands. Git and LFS are unnecessary for archive users.

`superseded-release-assets-v2026.12.14.1.tar` separately preserves the original downloads and reports from all seven superseded GitHub release entries, grouped by original tag. It is needed only for historical package/report provenance and asset-specific reconstruction. The associated inventory retains original URLs, sizes and available publisher digests. Git tags remain available even after superseded release entries are removed.

The main package supports offline loading and includes the repository's graders and source terms. Python dependencies must be installed, and some graders still require their documented external runtimes/assets. No model responses are generated, and neither the private archive nor the companion cached replay is included.
