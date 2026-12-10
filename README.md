# XTac-UMI-Description

[中文](README-zh.md)

Robot descriptions of the **XTac-UMI G1** tactile data-collection gripper, in
URDF, Xacro, MJCF and USD:

- **Master** (handheld, the leader): left and right.
- **Slave** (arm-mounted, the follower), bare or with the flange adapter, in two
  models: **RS00** (current, left and right) and **EL05** (earlier, one model
  for both sides, maintained for existing units).

![Slave without/with mount](ros/taccap_slave_description/preview.png)

## Layout

```
ros/taccap_slave_rs00_description/  ROS 2 package: RS00 slave, left and right (URDF, Xacro, MJCF, USD, meshes, launch)
ros/taccap_slave_description/    ROS 2 package: EL05 slave (URDF, Xacro, MJCF, USD, meshes, launch)
ros/taccap_master_description/   ROS 2 package: master assets, left and right
python/taccap_description/       Python package: path helpers over the ROS packages
scripts/                         Generators; all derived files are produced from these
docs/                            Frame specification and appearance
```

The assets live only under `ros/`. The Python package holds no data of its own:
its wheel installs the ROS package directories as `taccap_description.share`,
so a pip install and a ROS install read the very same files.

## Quick start

ROS 2 (Humble/Jazzy):

```bash
cd ~/ws/src && git clone https://github.com/XenseRobotics-AI/xtac-umi-description.git
cd ~/ws && colcon build && source install/setup.bash
ros2 launch taccap_slave_rs00_description display.launch.py side:=left with_mount:=true
ros2 launch taccap_slave_description display.launch.py with_mount:=true   # EL05
ros2 launch taccap_master_description display.launch.py side:=left
```

Attach a slave to your arm (RS00; `side` is required):

```xml
<xacro:include filename="$(find taccap_slave_rs00_description)/urdf/taccap_g1_slave_rs00_macro.xacro"/>
<xacro:taccap_g1_slave_rs00 side="left" prefix="left_" with_mount="false"/>
<joint name="arm_to_gripper" type="fixed">
  <parent link="tool0"/><child link="left_taccap_base_link"/>
  <origin xyz="0 0 0" rpy="0 0 0"/>  <!-- clocking about Z per installation -->
</joint>
```

EL05:

```xml
<xacro:include filename="$(find taccap_slave_description)/urdf/taccap_g1_slave_macro.xacro"/>
<xacro:taccap_g1_slave prefix="right_" with_mount="false"/>
<joint name="arm_to_gripper" type="fixed">
  <parent link="tool0"/><child link="right_taccap_base_link"/>
  <origin xyz="0 0 0" rpy="0 0 0"/>  <!-- clocking about Z per installation -->
</joint>
```

Python, no ROS needed:

```bash
pip install git+https://github.com/XenseRobotics-AI/xtac-umi-description.git
```

```python
from taccap_description import master, slave, slave_rs00

slave_rs00.get_urdf_path(side="left", with_mount=True)
slave_rs00.get_usd_path(side="right")
slave.get_urdf_path(with_mount=True)   # EL05
slave.get_usd_path()
master.get_urdf_path(side="left")
master.get_usd_path(side="right", animated=True)
```

All modules offer `get_urdf_path`, `get_xacro_path`, `get_mjcf_path` and
`get_usd_path`; `slave` takes `with_mount=`, `master` takes `side=`, and
`slave_rs00` takes both.
Plain `.urdf` files use relative mesh paths and open directly in URDF viewers.

## Key parameters

| Item | Value |
| --- | --- |
| Axes (all links) | +Z along the tool axis toward the fingertips, +Y toward the left finger |
| Finger opening | 0 to 0.5047 rad (28.92°); the right finger drives, the left mirrors it |
| Slave finger motor | RS00: RobStride RS00, 3.6 N·m continuous stall torque · EL05: RobStride EL05, 1.1 N·m maximum output torque |
| Slave mass | RS00: 0.930 kg bare, 0.965 kg with the adapter · EL05: 0.750 kg, 0.785 kg |
| Slave EEF (closed fingertip centre) | RS00: `[0.03485, 0, 0.2092578]` m · EL05: `[0.036575, 0, 0.2009217]` m, from `taccap_base_link` (+12 mm with the adapter) |
| Master ↔ slave | `<side>_follower_link` equals the slave `taccap_base_link`. EL05: EEF, fingertips and camera agree within 0.1 mm. RS00 (slave − master): EEF (−1.725, 0, +8.336) mm, camera (−1.80, 0, +8.35) mm |
| Tracker | `<side>_tracker_link` reproduces TacCap-Gripper's built-in tracker → EE extrinsic exactly |

Specification: [frames, flanges and naming](docs/TACCAP_FLANGE_FRAMES.md) ·
[appearance](docs/APPEARANCE.md).

## Development

```bash
pip install -e '.[dev]'
python scripts/import_slave_rs00.py         # RS00 slave Xacro + meshes from its locked snapshot
python scripts/import_slave.py              # EL05 slave Xacro + meshes from its locked snapshot
python scripts/generate_models.py           # slave URDF + MJCF from the Xacro (both models)
python scripts/generate_usd.py              # slave USD (both models)
python scripts/generate_master_models.py    # master Xacro, MJCF, USD from the URDFs
python scripts/generate_appearance_parts.py # per-material mesh parts, silkscreen
python -m pytest -q
```

The slave models are imported from hash-locked snapshots: RS00 (v2026.12.05)
in `vendor/taccap_slave_rs00/`, adapted by `scripts/import_slave_rs00.py`, and
EL05 (v2026.10.23) in `vendor/taccap_slave/`, adapted by
`scripts/import_slave.py` (see [model updates](docs/UPSTREAM_SLAVE.md)). For master changes edit the URDFs in
`ros/taccap_master_description/urdf/`. Colours come from the data files
described in [appearance](docs/APPEARANCE.md). Everything else is generated. Every generator accepts `--check`, which CI runs
to reject stale files.

## Related

- [XTac-UMI G1 documentation](https://xenserobotics-ai.github.io/xtac-umi-g1-docs/)
- [TacCap-Gripper SDK](https://github.com/XenseRobotics-AI/taccap-gripper): motor
  control, IMU/encoder readout and per-device camera intrinsics

## License and contact

MIT, see [LICENSE](LICENSE). Source and third-party notices:
[RS00 slave](ros/taccap_slave_rs00_description/NOTICE.md),
[EL05 slave](ros/taccap_slave_description/NOTICE.md),
[master](ros/taccap_master_description/NOTICE.md).

Questions: open a GitHub issue or contact dylan@xenserobotics.com.
