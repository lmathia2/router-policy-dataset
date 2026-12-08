# Reproduction and verification — 2026.12.06.1

The committed Parquet shards contain 42,408 self-contained case records. Loading requires no annotation join, provider credentials, raw downloads or model calls.

```bash
python -m pip install '.[expansion]'
python -c "from router_policy_dataset import verify; verify('.', version='2026.12.06.1')"
python -m unittest discover -s tests -v
```

PyArrow alone is sufficient for loading; the expansion extra supplies the declared dependencies for the complete test suite. Use `load_cases(..., columns=[...])` for inexpensive column selection when inspecting this larger edition.

Follow [the exact reconstruction steps](../reproduction/2026.12.06.1/README.md) to replay accepted annotation/view/policy state against the supplied historical normalized base. The optional raw-construction path includes original converters and checksum-bound sources, with four explicitly omitted upstream master/projection files and byte-exact regeneration instructions. Source-specific grading and full raw reconstruction retain the documented external runtime/asset prerequisites.

Saved annotations and views are explicit snapshot inputs. Replay does not resample annotations, rerun physical reviews, regenerate only views from labels, or create worker answers. It checks every selected logical row and an actual Arrow readback; Parquet container bytes can differ across library versions and row-group layouts. The historical normalized base is a reconstruction input, not another currently qualified cohort.

Older `.03` and `.06` data remain unchanged; the [previous reproduction guide](editions/2026.12.06/docs/REPRODUCING.md) is archived separately.
