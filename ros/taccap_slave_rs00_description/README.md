# TacCap G1 slave (RS00)

[中文](README-zh.md)

Arm-mounted gripper with the RobStride RS00 finger motor, bare or with the flange
adapter. Model `slave-v2026.12.05`. The left-arm and right-arm slaves are
**separate models** (two CAD assemblies, mirror images in layout but not
identical), so every entry point takes a side. Both weigh 0.930 kg bare and
0.965 kg with the adapter. Body (199 g), motor (397 g), each finger (158 g) and
the camera module (18 g) are separate inertial links (`taccap_motor_link`,
`taccap_camera_body_link`) with centres of mass and full inertia tensors from
the model release. ROS package `taccap_slave_rs00_description`; Python module
`taccap_description.slave_rs00`. The RobStride EL05 slave is the separate
package [`taccap_slave_description`](../taccap_slave_description/README.md);
both share link and joint names, so either fits the same cell.

![Left and right slave with the adapter, closed and open](preview.png)

## Entry points

`<side>` is `left` or `right`.

| Format | Files |
| --- | --- |
| URDF | `urdf/taccap_g1_slave_rs00_<side>.urdf`, `urdf/taccap_g1_slave_rs00_<side>_with_mount.urdf` |
| Xacro | `urdf/taccap_g1_slave_rs00_macro.xacro` (macro, both sides), `urdf/taccap_g1_slave_rs00.urdf.xacro` (standalone) |
| MJCF | `mjcf/taccap_g1_slave_rs00_<side>.xml`, `mjcf/taccap_g1_slave_rs00_<side>_with_mount.xml`, `mjcf/scene_<side>.xml` |
| USD | `usd/taccap_g1_slave_rs00_<side>.usda`, `usd/taccap_g1_slave_rs00_<side>_with_mount.usda` |
| Metadata | `config/<side>/model.json` |

```python
from taccap_description import slave_rs00
slave_rs00.get_urdf_path(side="left", with_mount=True)   # also get_mjcf_path, get_usd_path, get_config_path
slave_rs00.get_xacro_path()                               # one macro; pass side= to it
```

The Xacro macro `taccap_g1_slave_rs00` takes `side` (required), `prefix`, `with_mount` and
`mesh_root`; meshes are under `meshes/<side>/`. Frames and offsets are in the
[frame specification](../../docs/TACCAP_FLANGE_FRAMES.md).

## Joints

`taccap_right_finger_joint` drives, 0 to 0.5047 rad (28.92°), 0 = closed;
`taccap_left_finger_joint` mirrors it (URDF `mimic`, MJCF equality, USD PhysX
mimic). The 3.6 N·m limit is the RS00 finger motor's continuous stall torque
(TacCap-Gripper SDK force-position configuration), taken from the model
release; the MJCF `forcerange` and USD `maxForce` are generated from it.

## RViz

```bash
ros2 launch taccap_slave_rs00_description display.launch.py side:=left                   # bare
ros2 launch taccap_slave_rs00_description display.launch.py side:=right with_mount:=true  # with adapter
```

`side:=` is required. Fixed frame `taccap_base_link`; `prefix:=` namespaces
links, joints and materials.

RViz2 colours every visual of a link with that link's first material. The
launch file therefore moves each additional per-material visual onto its own
fixed child link, `<link>__visual<N>`. Only the displayed copy changes. When
you include the macro in your own robot, apply the same split, for example
with `one_visual_per_link()` from the launch file, to see the colours in RViz.

## MuJoCo

Robosuite-style names: actuator `gripper` (position control, 0 to 0.5047 rad),
sites `grip_site` and `ee*` on `taccap_eef_link`, and `ft_frame` with sensors
`force_ee`/`torque_ee` on the flange contact face. `mjcf/scene_<side>.xml` adds a
floor and light.

## USD / Isaac Sim

```python
from pxr import Usd
from taccap_description import slave_rs00
stage = Usd.Stage.Open(str(slave_rs00.get_usd_path(side="right", with_mount=True)))
```

- Default prim `/TacCap`, Z-up, metres and kilograms. **Angles are in degrees**:
  set `drive:angular:physics:targetPosition` on
  `/TacCap/joints/taccap_right_finger_joint` to `28.92` to open, `0` to close.
- Only the right joint has a drive; the left follows via `PhysxMimicJointAPI`,
  which needs a PhysX runtime such as Isaac Sim.
- No world, ground, light or physics scene is included.
- `joints/root_fixed_joint` fixes it to the world. To mount it on a robot,
  replace that joint with your flange joint and remove its articulation-root API.

## Validation status

Geometry, masses and inertia come from the RS00 CAD and the right slave's
weighing; the left slave's mass properties are mirrored from the right.
Opening range, joint velocity, damping and contact settings keep the v0.3.0
values. RS00 hardware limits, contact response and camera calibration have not
been measured yet.

## Regenerate

The model is imported from a locked model snapshot: run
`python scripts/import_slave_rs00.py` (Xacro and meshes), then
`python scripts/generate_models.py` and `python scripts/generate_usd.py`. See
[source and notices](NOTICE.md) and the
[update workflow](../../docs/UPSTREAM_SLAVE.md).
