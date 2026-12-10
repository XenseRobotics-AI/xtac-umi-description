# TacCap slave model snapshot (RS00)

`source/` is the released Xense TacCap G1 slave model `slave-v2026.12.05`
(RS00), kept unmodified: `urdf/` (one bare and one mounted URDF per side),
`meshes/{left,right}/` and `LICENSES/`. `upstream.json` records the SHA-256 of
every file.

Do not apply downstream patches here. Run `python scripts/import_slave_rs00.py` to
adapt the snapshot, and `--check` to verify it. See
[the update workflow](../../docs/UPSTREAM_SLAVE.md).
