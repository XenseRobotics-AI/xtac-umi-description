# TacCap G1 slave: source and notices

## Current model (EL05)

The URDF, six visual meshes, collision meshes and physical properties are the
Xense TacCap G1 slave model release `slave-v2026.10.23` (RobStride EL05), kept in
`vendor/taccap_slave/source/` with only authoring comments removed.
[config/upstream.json](config/upstream.json) records the SHA-256 of every
snapshot file. See [the update workflow](../../docs/UPSTREAM_SLAVE.md).

The meshes derive from the Xense 2026.10.15 TacCap CAD; model version
2026.10.23 includes the corrected camera COM. The robosuite and XTac-UMI
license texts remain in the snapshot; `LICENSES/robosuite.txt` remains in this
package. The RS00 slave is the separate package `taccap_slave_rs00_description`.

## Local changes

- Preserve downstream root frames: bare `taccap_base_link`, mounted
  `taccap_mount_link`; remove the snapshot's bare virtual flange and rename the
  mounted flange/joint. Mounted base offset remains +12 mm along Z.
- Retain 1.1 Nm EL05 effort instead of the snapshot's 4 Nm.
- Move `taccap_camera_link` 2.75 mm along −Z to the RS00 camera datum (22.7 mm
  behind the window ring), and `taccap_camera_optical_link` 25.7 mm ahead of it
  to the outer apex of the lens window.
- Generate prefixable Xacro; preserve mesh bytes, masses, COMs, full inertia
  tensors, local geometry transforms, hinge axes, limits and mimic.
- Visuals use per-material parts cut from the imported meshes, coloured like
  the hardware, plus the XENSE fingertip silkscreen; the imported mesh files
  themselves are unchanged.
- Generate MJCF/USD locally from the adapted URDF. MuJoCo actuator, sensor and
  contact settings come from `config/mujoco.xml`, including exclusions for
  internal motor/finger convex-hull overlap.

## Previous model

Before this update, the model was a Xense robosuite-derived simulation asset,
with robosuite's MIT notice retained in `LICENSES/robosuite.txt`. Repository
history (`c46c088` onward) preserves it; no external source commit was recorded.
