# TacCap slave model snapshot (EL05)

`source/` is the released Xense TacCap G1 slave model `slave-v2026.10.23`
(RobStride EL05): `urdf/`, `meshes/` and `LICENSES/`, with source
comments removed from the URDFs.
`upstream.json` records the SHA-256 of every file.

Do not edit files under `source/` directly. Run
`python scripts/import_slave.py` to adapt the snapshot, and `--check` to
verify it. See [the update workflow](../../docs/UPSTREAM_SLAVE.md).
