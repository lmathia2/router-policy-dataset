# Versioning

This is a new dataset publication repository. The first public edition is
`2026.11.27`, tagged `v2026.11.27`. It supersedes older internal preparation
editions for publication purposes and does not overwrite them or the separate
`lmathia2/router-policy-bench` code repository.

Each edition lives under `data/releases/<version>/` with its own manifest,
source licensing table, schema, coverage and content hashes. Published paths
and Git tags must not be overwritten or force-pushed. Corrections require a
new version and release notes describing changed rows, inputs, annotations,
licenses, splits and compatibility. The exporter refuses an existing edition.

The public projection has a distinct schema: task inputs and qualified views
are retained; collection credentials, usage/account records, raw provider
receipts, cached worker responses and private filesystem proof references are
not copied. Stable SHA256 aliases preserve source-world/task equivalence.
This projection is not byte-identical to older internal Parquet schemas.

Public subset membership depends on source licensing and portability, never
candidate performance. It does not replace the original frozen test IDs or
claim that metadata-only sources are publicly downloadable here.

Version 2026.11.28 deliberately creates new evaluation roles while preserving all prior test assignments. It is compatible at the task payload level, not at the old training membership level; retrain using the new roles before reporting held-out results. Original source worlds remain intact; split_component_id additionally groups exact related inputs.
