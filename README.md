# XTac-UMI-Description

[中文](README-zh.md)

Robot descriptions of the **XTac UMI G1** tactile data-collection gripper in
URDF, Xacro, MJCF and USD.

[Master Gripper (L/R)](#master-gripper-lr) · [Slave Gripper](#slave-gripper) ·
[Quick start](#quick-start) · [Frames and flange](docs/TACCAP_FLANGE_FRAMES.md)

The previews use the models from commit `e8521b2`.
Each loop rotates the model through 360° and shows the full finger travel.
Both formats share the same camera and timing for each gripper. The USD previews
use OpenUSD geometry, colours and kinematic poses with the same renderer as the MJCF previews.

## Master Gripper (L/R)

The handheld gripper is available in L and R configurations. Both models provide visual geometry and kinematics.

<details open>
<summary><strong>USD · OpenUSD preview</strong></summary>

<table>
<tr><th width="50%">L</th><th width="50%">R</th></tr>
<tr>
<td align="center"><img src="assets/readme/master-left-usd.gif" width="360" alt="Master Gripper (L) USD model rotating and opening its fingers"></td>
<td align="center"><img src="assets/readme/master-right-usd.gif" width="360" alt="Master Gripper (R) USD model rotating and opening its fingers"></td>
</tr>
<tr>
<td align="center"><a href="ros/taccap_master_description/usd/left_open_close.usda">Animated USD</a></td>
<td align="center"><a href="ros/taccap_master_description/usd/right_open_close.usda">Animated USD</a></td>
</tr>
</table>

</details>

<details open>
<summary><strong>MJCF · MuJoCo</strong></summary>

<table>
<tr><th width="50%">L</th><th width="50%">R</th></tr>
<tr>
<td align="center"><img src="assets/readme/master-left-mjcf.gif" width="360" alt="Master Gripper (L) MJCF model rotating and opening its fingers"></td>
<td align="center"><img src="assets/readme/master-right-mjcf.gif" width="360" alt="Master Gripper (R) MJCF model rotating and opening its fingers"></td>
</tr>
<tr>
<td align="center"><a href="ros/taccap_master_description/mjcf/left.xml">MJCF file</a></td>
<td align="center"><a href="ros/taccap_master_description/mjcf/right.xml">MJCF file</a></td>
</tr>
</table>

</details>

[Master Gripper model guide](ros/taccap_master_description/README.md) ·
[URDF (L)](ros/taccap_master_description/urdf/taccap_g1_master_left.urdf) ·
[URDF (R)](ros/taccap_master_description/urdf/taccap_g1_master_right.urdf)

## Slave Gripper

### RS00

Model version `slave-v2026.12.05`. The previews show the L and R configurations with the flange adapter installed.

<details open>
<summary><strong>USD · OpenUSD preview</strong></summary>

<table>
<tr><th width="50%">L</th><th width="50%">R</th></tr>
<tr>
<td align="center"><img src="assets/readme/slave-rs00-left-with-mount-usd.gif" width="360" alt="RS00 Slave Gripper (L) with flange adapter, rotating and opening in the USD preview"></td>
<td align="center"><img src="assets/readme/slave-rs00-right-with-mount-usd.gif" width="360" alt="RS00 Slave Gripper (R) with flange adapter, rotating and opening in the USD preview"></td>
</tr>
<tr>
<td align="center"><a href="ros/taccap_slave_rs00_description/usd/taccap_g1_slave_rs00_left_with_mount.usda">USD file</a></td>
<td align="center"><a href="ros/taccap_slave_rs00_description/usd/taccap_g1_slave_rs00_right_with_mount.usda">USD file</a></td>
</tr>
</table>

</details>

<details open>
<summary><strong>MJCF · MuJoCo</strong></summary>

<table>
<tr><th width="50%">L</th><th width="50%">R</th></tr>
<tr>
<td align="center"><img src="assets/readme/slave-rs00-left-with-mount-mjcf.gif" width="360" alt="RS00 Slave Gripper (L) with flange adapter, rotating and opening in MuJoCo"></td>
<td align="center"><img src="assets/readme/slave-rs00-right-with-mount-mjcf.gif" width="360" alt="RS00 Slave Gripper (R) with flange adapter, rotating and opening in MuJoCo"></td>
</tr>
<tr>
<td align="center"><a href="ros/taccap_slave_rs00_description/mjcf/taccap_g1_slave_rs00_left_with_mount.xml">MJCF file</a></td>
<td align="center"><a href="ros/taccap_slave_rs00_description/mjcf/taccap_g1_slave_rs00_right_with_mount.xml">MJCF file</a></td>
</tr>
</table>

</details>

[RS00 Slave Gripper model guide](ros/taccap_slave_rs00_description/README.md)

### EL05

Model version `slave-v2026.10.23`. The EL05 Slave Gripper uses one model for both sides. The mounting assembly model includes the 12 mm `Asm_link` flange adapter.

<details open>
<summary><strong>USD · OpenUSD preview</strong></summary>

<table>
<tr><th width="50%">Slave Gripper</th><th width="50%">Slave Gripper + Flange Adapter</th></tr>
<tr>
<td align="center"><img src="assets/readme/slave-bare-usd.gif" width="360" alt="Slave Gripper USD model rotating and opening its fingers"></td>
<td align="center"><img src="assets/readme/slave-with-mount-usd.gif" width="360" alt="Slave Gripper USD model with flange adapter rotating and opening its fingers"></td>
</tr>
<tr>
<td align="center"><a href="ros/taccap_slave_description/usd/taccap_g1_slave.usda">USD file</a></td>
<td align="center"><a href="ros/taccap_slave_description/usd/taccap_g1_slave_with_mount.usda">USD file</a></td>
</tr>
</table>

</details>

<details open>
<summary><strong>MJCF · MuJoCo</strong></summary>

<table>
<tr><th width="50%">Slave Gripper</th><th width="50%">Slave Gripper + Flange Adapter</th></tr>
<tr>
<td align="center"><img src="assets/readme/slave-bare-mjcf.gif" width="360" alt="Slave Gripper MJCF model rotating and opening its fingers"></td>
<td align="center"><img src="assets/readme/slave-with-mount-mjcf.gif" width="360" alt="Slave Gripper MJCF model with flange adapter rotating and opening its fingers"></td>
</tr>
<tr>
<td align="center"><a href="ros/taccap_slave_description/mjcf/taccap_g1_slave.xml">MJCF file</a></td>
<td align="center"><a href="ros/taccap_slave_description/mjcf/taccap_g1_slave_with_mount.xml">MJCF file</a></td>
</tr>
</table>

</details>

[Slave Gripper model guide](ros/taccap_slave_description/README.md) ·
[Slave Gripper URDF](ros/taccap_slave_description/urdf/taccap_g1_slave.urdf) ·
[Slave Gripper + Flange Adapter URDF](ros/taccap_slave_description/urdf/taccap_g1_slave_with_mount.urdf)

## Layout

```
ros/taccap_slave_rs00_description/  ROS 2 package: RS00 slave, left and right
ros/taccap_slave_description/       ROS 2 package: EL05 slave
ros/taccap_master_description/      ROS 2 package: master, left and right
python/taccap_description/          Python package: path helpers over the ROS packages
vendor/                             Hash-locked slave model snapshots
scripts/                            Model and preview generators
assets/readme/                      Animated previews for the repository homepage
docs/                               Frames, appearance, model updates
tests/                              Model and generator tests
```

Each ROS package holds the URDF, Xacro, MJCF, USD, meshes and an RViz launch
file. The Python wheel installs the ROS package directories as
`taccap_description.share` and uses the same model files as a ROS installation.

## Quick start

ROS 2 (Humble/Jazzy):

```bash
cd ~/ws/src && git clone https://github.com/XenseRobotics-AI/xtac-umi-description.git
cd ~/ws && rosdep install --from-paths src --ignore-src -y
colcon build && source install/setup.bash
ros2 launch taccap_slave_rs00_description display.launch.py side:=left with_mount:=true
ros2 launch taccap_slave_description display.launch.py with_mount:=true   # EL05
ros2 launch taccap_master_description display.launch.py side:=left
```

Attach a slave to your arm. RS00 (`side` is required):

```xml
<xacro:include filename="$(find taccap_slave_rs00_description)/urdf/taccap_g1_slave_rs00_macro.xacro"/>
<xacro:taccap_g1_slave_rs00 side="left" prefix="left_" with_mount="false"/>
<joint name="arm_to_gripper" type="fixed">
  <parent link="tool0"/><child link="left_taccap_base_link"/>
  <origin xyz="0 0 0" rpy="0 0 0"/>  <!-- clocking about Z per installation -->
</joint>
```

For EL05, include `$(find taccap_slave_description)/urdf/taccap_g1_slave_macro.xacro`
and use `<xacro:taccap_g1_slave prefix="right_" with_mount="false"/>`; the link
names are the same.

Python, no ROS needed:

```bash
pip install git+https://github.com/XenseRobotics-AI/xtac-umi-description.git
```

```python
from taccap_description import master, slave, slave_rs00

slave_rs00.get_urdf_path(side="left", with_mount=True)   # RS00
slave.get_urdf_path(with_mount=True)                     # EL05
master.get_usd_path(side="right", animated=True)
```

Use `side=` to select the Master Gripper configuration and `animated=` to
select the animated USD. The EL05 URDF, MJCF and USD helpers accept
`with_mount=`. Their RS00 equivalents require `side=` and also accept
`with_mount=`. Both Slave Gripper modules provide a shared macro through
`get_xacro_path()`. Pass `with_mount` when instantiating the macro, and
also pass `side` for RS00. RS00 provides `get_config_path(side=)` for model
metadata. Plain `.urdf` files use relative mesh paths and open directly in URDF viewers.

## Key parameters

| Item | RS00 slave | EL05 slave |
| --- | --- | --- |
| Finger motor | RobStride RS00, 3.6 N·m continuous stall torque | RobStride EL05, 1.1 N·m maximum output torque |
| Mass (gripper / gripper + adapter) | 0.930 / 0.965 kg | 0.750 / 0.785 kg |
| EEF from `taccap_base_link` | `[0.03485, 0, 0.2092578]` m | `[0.036575, 0, 0.2009217]` m |
| Offset from the master, in `<side>_follower_link` | EEF (−1.725, 0, +8.336) mm, camera (−1.80, 0, +8.35) mm | within 0.1 mm |

- Axes on every link: +Z along the tool axis toward the fingertips, +Y toward
  the left finger.
- Fingers open from 0 to 0.5047 rad (28.92°); the right finger drives, the left
  mirrors it.
- The EEF is the centre of the closed fingertips. With the adapter,
  `taccap_mount_link` sits 12 mm below `taccap_base_link`.
- `*_camera_optical_link` is the wrist camera viewpoint, on the outer apex of
  the lens window; use it for camera extrinsics and simulated cameras.
- The master's `<side>_follower_link` equals the slave's `taccap_base_link`.
  `<side>_tracker_link` reproduces TacCap-Gripper's built-in tracker → EE
  extrinsic exactly.

Specification: [frames, flanges and naming](docs/TACCAP_FLANGE_FRAMES.md) ·
[appearance](docs/APPEARANCE.md).

## Development

```bash
pip install -e '.[dev]'
python scripts/import_slave_rs00.py         # RS00 Xacro and meshes from its snapshot
python scripts/import_slave.py              # EL05 Xacro and meshes from its snapshot
python scripts/generate_appearance_parts.py # per-material mesh parts and silkscreen
python scripts/generate_models.py           # slave URDF and MJCF
python scripts/generate_usd.py              # slave USD
python scripts/generate_master_models.py    # master Xacro, MJCF and USD
python -m pytest -q
```

Run the model generators in the order shown above. CI runs these six scripts
with `--check` to detect stale files.

- The slave models come from the hash-locked snapshots in `vendor/`. See the
  [model update workflow](docs/UPSTREAM_SLAVE.md) (in Chinese).
- For master changes, edit the URDFs in `ros/taccap_master_description/urdf/`.
- Colours come from the data files described in [appearance](docs/APPEARANCE.md).
- Everything else is generated.

Regenerate the README previews from the checkout. `MUJOCO_GL=egl` selects the
offscreen renderer on Linux with EGL support.

```bash
python -m pip install -e '.[dev]' Pillow
MUJOCO_GL=egl python scripts/render-readme-previews.py
```

## Related

- [XTac UMI G1 documentation](https://xenserobotics-ai.github.io/xtac-umi-g1-docs/)
- [TacCap-Gripper SDK](https://github.com/XenseRobotics-AI/taccap-gripper): motor
  control, IMU/encoder readout and per-device camera intrinsics

## License and contact

MIT, see [LICENSE](LICENSE). Source and third-party notices:
[RS00 slave](ros/taccap_slave_rs00_description/NOTICE.md),
[EL05 slave](ros/taccap_slave_description/NOTICE.md),
[master](ros/taccap_master_description/NOTICE.md).

Questions: open a GitHub issue or contact dylan@xenserobotics.com.
