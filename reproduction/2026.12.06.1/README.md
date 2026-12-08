# Reconstruct the 2026.12.06.1 snapshot

The benchmark contains **42,408 selected cases**. Reconstruction separates original source data, the historical normalized base and accepted annotation/policy snapshot. No provider account or model call is needed for replay.

## Download and verify

Run in a new directory. GitHub CLI downloads the three reconstruction assets, source-license inventory and checksum file:

```bash
gh release download v2026.12.06.1 --repo lmathia2/router-policy-dataset --dir reconstruction
cd reconstruction
shasum -a 256 -c SHA256SUMS
tar -xzf router-policy-2026.12.06.1-selected-replay.tar.gz
python -m pip install 'pyarrow>=15'
```

| Asset | Purpose |
| --- | --- |
| `router-policy-2026.12.06.1-normalized-base.parquet` | Historical 53,469-row reconstruction input; its older labels do not establish current qualification. |
| `router-policy-2026.12.06.1-selected-replay.tar.gz` | Exact replay code, pure helpers, accepted state patches, selected IDs, schema, admitted SWE metadata mapping and actual replay verification. |
| `router-policy-2026.12.06.1-raw-constructor.tar.gz` | Original checksum-bound converters and admitted inputs, with four explicit upstream-fetch prerequisites. |

MIT covers code only. Data and derived content retain upstream licenses and conditions; the constructor preserves source declarations and original license/notice files.

## Replay the selected snapshot

```bash
python -I -B selected-replay/reproduce.py replay \
  --raw-base router-policy-2026.12.06.1-normalized-base.parquet \
  --raw-base-sha256 b3cd130dc289117e22847e7b56cad77ce30555edff1bee80ee3465f92592b561 \
  --bundle selected-replay/accepted-state \
  --bundle-manifest-sha256 6343e289502627cde1101f5254c19e19d0090f5de00d9b7129357644a58b88dd \
  --out reconstructed-selected
```

Success requires 42,408 rows, a typed Arrow readback and this selected logical-row digest:

```text
30709de5cea92ad790e5968e590186d4011b82866a6e8e7fdf5ba352f2e38d3a
```

`reconstructed-selected/cases.parquet` has the same 102 logical fields and case values as the published selected snapshot. Container bytes can differ. Replay rejects changes to original task inputs, worker text, messages, opaque evaluator references and task identity. Only the exact admitted SWE mapping can change original split/component metadata; historical role exposure is retained.

The saved state includes accepted annotations, mechanically derived views, qualification state and provenance. It does not rerun nondeterministic annotation inference, claim fresh physical reviews, execute worker answers or requalify live providers. Models/effort, rates, output budgets, cache simulations and responses remain external.

## Optional raw reconstruction

```bash
tar -xzf router-policy-2026.12.06.1-raw-constructor.tar.gz
```

Follow `raw-rebuild/FETCH-SOURCES.md` and `raw-rebuild/RUNTIME-QUALIFICATION.md` first. These contain pinned official sources, checksums, exact projection code and environment requirements. Four full CoQA/LegalBench/QMSum master or projection files contain records beyond the admitted redistribution scope and are deliberately absent. Fetch upstream originals under their terms into a working copy and regenerate projections byte-for-byte. Their original checksums remain in the unchanged constructor manifest.

Then run:

```bash
python -I -B raw-rebuild/rebuild.py \
  --manifest-sha256 af1140ea2f985719e0cf78663c174cb3cae8d313f0bc27bd62ef7e3b919a3e90 \
  --out raw-output
```

Use `raw-output/cases.parquet` as the replay's `--raw-base`. If its container bytes differ, supply its actual SHA-256; replay independently requires the exact full-base logical digest. This path needs the declared conversion runtimes and assets. The supplied normalized base avoids those prerequisites for snapshot replay.

Do not add the full base, selected cohort and matched track together as independent cases. The current benchmark remains 42,408 cases; the 53,469-row base/archive include unfinished or excluded conditions.
