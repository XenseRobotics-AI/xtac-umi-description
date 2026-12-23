# XTac-UMI-Description

[English](README.md)

**XTac UMI G1** 触觉数据采集夹爪的机器人描述文件，提供 URDF、Xacro、MJCF 和 USD。

[主夹爪（L/R）](#主夹爪lr) · [从夹爪](#从夹爪) · [快速开始](#快速开始) ·
[坐标系与法兰](docs/TACCAP_FLANGE_FRAMES-zh.md)

动图使用提交 `e8521b2` 中的模型生成。每段动图展示模型 360° 旋转和手指的完整开合。
同一夹爪的两种格式使用相同的相机和时序。
USD 预览通过 OpenUSD 读取几何、颜色和运动学姿态，并与 MJCF 预览共用渲染器。

## 主夹爪（L/R）

手持主夹爪提供 L、R 两种构型的外观与运动学模型。

<details open>
<summary><strong>USD · OpenUSD 预览</strong></summary>

<table>
<tr><th width="50%">L</th><th width="50%">R</th></tr>
<tr>
<td align="center"><img src="assets/readme/master-left-usd.gif" width="360" alt="主夹爪（L）USD 模型旋转与开合"></td>
<td align="center"><img src="assets/readme/master-right-usd.gif" width="360" alt="主夹爪（R）USD 模型旋转与开合"></td>
</tr>
<tr>
<td align="center"><a href="ros/taccap_master_description/usd/left_open_close.usda">带动画的 USD</a></td>
<td align="center"><a href="ros/taccap_master_description/usd/right_open_close.usda">带动画的 USD</a></td>
</tr>
</table>

</details>

<details open>
<summary><strong>MJCF · MuJoCo</strong></summary>

<table>
<tr><th width="50%">L</th><th width="50%">R</th></tr>
<tr>
<td align="center"><img src="assets/readme/master-left-mjcf.gif" width="360" alt="主夹爪（L）MJCF 模型旋转与开合"></td>
<td align="center"><img src="assets/readme/master-right-mjcf.gif" width="360" alt="主夹爪（R）MJCF 模型旋转与开合"></td>
</tr>
<tr>
<td align="center"><a href="ros/taccap_master_description/mjcf/left.xml">MJCF 文件</a></td>
<td align="center"><a href="ros/taccap_master_description/mjcf/right.xml">MJCF 文件</a></td>
</tr>
</table>

</details>

[主夹爪模型说明](ros/taccap_master_description/README-zh.md) ·
[URDF（L）](ros/taccap_master_description/urdf/taccap_g1_master_left.urdf) ·
[URDF（R）](ros/taccap_master_description/urdf/taccap_g1_master_right.urdf)

## 从夹爪

### RS00

模型版本 `slave-v2026.12.05`。动图并排展示 L、R 两种构型的从夹爪与法兰转接件总成。

<details open>
<summary><strong>USD · OpenUSD 预览</strong></summary>

<table>
<tr><th width="50%">L</th><th width="50%">R</th></tr>
<tr>
<td align="center"><img src="assets/readme/slave-rs00-left-with-mount-usd.gif" width="360" alt="RS00 从夹爪（L）与法兰转接件总成的 USD 旋转与开合预览"></td>
<td align="center"><img src="assets/readme/slave-rs00-right-with-mount-usd.gif" width="360" alt="RS00 从夹爪（R）与法兰转接件总成的 USD 旋转与开合预览"></td>
</tr>
<tr>
<td align="center"><a href="ros/taccap_slave_rs00_description/usd/taccap_g1_slave_rs00_left_with_mount.usda">USD 文件</a></td>
<td align="center"><a href="ros/taccap_slave_rs00_description/usd/taccap_g1_slave_rs00_right_with_mount.usda">USD 文件</a></td>
</tr>
</table>

</details>

<details open>
<summary><strong>MJCF · MuJoCo</strong></summary>

<table>
<tr><th width="50%">L</th><th width="50%">R</th></tr>
<tr>
<td align="center"><img src="assets/readme/slave-rs00-left-with-mount-mjcf.gif" width="360" alt="RS00 从夹爪（L）与法兰转接件总成的 MuJoCo 旋转与开合预览"></td>
<td align="center"><img src="assets/readme/slave-rs00-right-with-mount-mjcf.gif" width="360" alt="RS00 从夹爪（R）与法兰转接件总成的 MuJoCo 旋转与开合预览"></td>
</tr>
<tr>
<td align="center"><a href="ros/taccap_slave_rs00_description/mjcf/taccap_g1_slave_rs00_left_with_mount.xml">MJCF 文件</a></td>
<td align="center"><a href="ros/taccap_slave_rs00_description/mjcf/taccap_g1_slave_rs00_right_with_mount.xml">MJCF 文件</a></td>
</tr>
</table>

</details>

[RS00 从夹爪模型说明](ros/taccap_slave_rs00_description/README-zh.md)

### EL05

模型版本 `slave-v2026.10.23`。EL05 从夹爪的 L、R 共用同一模型。安装总成模型包含从夹爪本体和 12 mm 的 `Asm_link` 法兰转接件。

<details open>
<summary><strong>USD · OpenUSD 预览</strong></summary>

<table>
<tr><th width="50%">从夹爪本体</th><th width="50%">从夹爪 + 法兰转接件</th></tr>
<tr>
<td align="center"><img src="assets/readme/slave-bare-usd.gif" width="360" alt="从夹爪本体 USD 模型旋转与开合"></td>
<td align="center"><img src="assets/readme/slave-with-mount-usd.gif" width="360" alt="从夹爪与法兰转接件总成 USD 模型旋转与开合"></td>
</tr>
<tr>
<td align="center"><a href="ros/taccap_slave_description/usd/taccap_g1_slave.usda">USD 文件</a></td>
<td align="center"><a href="ros/taccap_slave_description/usd/taccap_g1_slave_with_mount.usda">USD 文件</a></td>
</tr>
</table>

</details>

<details open>
<summary><strong>MJCF · MuJoCo</strong></summary>

<table>
<tr><th width="50%">从夹爪本体</th><th width="50%">从夹爪 + 法兰转接件</th></tr>
<tr>
<td align="center"><img src="assets/readme/slave-bare-mjcf.gif" width="360" alt="从夹爪本体 MJCF 模型旋转与开合"></td>
<td align="center"><img src="assets/readme/slave-with-mount-mjcf.gif" width="360" alt="从夹爪与法兰转接件总成 MJCF 模型旋转与开合"></td>
</tr>
<tr>
<td align="center"><a href="ros/taccap_slave_description/mjcf/taccap_g1_slave.xml">MJCF 文件</a></td>
<td align="center"><a href="ros/taccap_slave_description/mjcf/taccap_g1_slave_with_mount.xml">MJCF 文件</a></td>
</tr>
</table>

</details>

[从夹爪模型说明](ros/taccap_slave_description/README-zh.md) ·
[从夹爪本体 URDF](ros/taccap_slave_description/urdf/taccap_g1_slave.urdf) ·
[从夹爪与法兰转接件总成 URDF](ros/taccap_slave_description/urdf/taccap_g1_slave_with_mount.urdf)

## 目录结构

```
ros/taccap_slave_rs00_description/  ROS 2 包：RS00 从爪，左右手
ros/taccap_slave_description/       ROS 2 包：EL05 从爪
ros/taccap_master_description/      ROS 2 包：主爪，左右手
python/taccap_description/          Python 包：基于各 ROS 包的路径接口
vendor/                             哈希锁定的从爪模型快照
scripts/                            模型和预览素材的生成脚本
assets/readme/                      仓库首页的预览动图
docs/                               坐标系、外观、模型更新流程
tests/                              模型与生成脚本的测试
```

每个 ROS 包都包含 URDF、Xacro、MJCF、USD、网格和 RViz launch 文件。Python 包本身不含数据：它的 wheel
把各 ROS 包目录装成 `taccap_description.share`，所以 pip 安装和 ROS 安装读取的是同一份文件。

## 快速开始

ROS 2（Humble/Jazzy）：

```bash
cd ~/ws/src && git clone https://github.com/XenseRobotics-AI/xtac-umi-description.git
cd ~/ws && rosdep install --from-paths src --ignore-src -y
colcon build && source install/setup.bash
ros2 launch taccap_slave_rs00_description display.launch.py side:=left with_mount:=true
ros2 launch taccap_slave_description display.launch.py with_mount:=true   # EL05
ros2 launch taccap_master_description display.launch.py side:=left
```

把从爪装到机械臂上。RS00（必须指定 `side`）：

```xml
<xacro:include filename="$(find taccap_slave_rs00_description)/urdf/taccap_g1_slave_rs00_macro.xacro"/>
<xacro:taccap_g1_slave_rs00 side="left" prefix="left_" with_mount="false"/>
<joint name="arm_to_gripper" type="fixed">
  <parent link="tool0"/><child link="left_taccap_base_link"/>
  <origin xyz="0 0 0" rpy="0 0 0"/>  <!-- 绕 Z 的安装角按实际调整 -->
</joint>
```

EL05 则包含 `$(find taccap_slave_description)/urdf/taccap_g1_slave_macro.xacro`，并使用
`<xacro:taccap_g1_slave prefix="right_" with_mount="false"/>`；link 命名相同。

Python（无需 ROS）：

```bash
pip install git+https://github.com/XenseRobotics-AI/xtac-umi-description.git
```

```python
from taccap_description import master, slave, slave_rs00

slave_rs00.get_urdf_path(side="left", with_mount=True)   # RS00
slave.get_urdf_path(with_mount=True)                     # EL05
master.get_usd_path(side="right", animated=True)
```

主夹爪用 `side=` 选择 L 或 R 构型，USD 另有 `animated=` 选项。
EL05 的 URDF、MJCF 和 USD 路径接口接受 `with_mount=`。RS00 的对应接口还需要指定 `side=`。
两个从夹爪模块的 `get_xacro_path()` 均返回共用宏，实例化时可传入 `with_mount`，RS00 还需要指定 `side`。
RS00 的 `get_config_path(side=)` 返回模型元数据。

普通 `.urdf` 使用相对网格路径，可直接用 URDF 查看器打开。

## 关键参数

| 项目 | RS00 从爪 | EL05 从爪 |
| --- | --- | --- |
| 手指电机 | RobStride RS00，持续堵转扭矩 3.6 N·m | RobStride EL05，最大输出扭矩 1.1 N·m |
| 质量（本体 / 本体 + 转接件） | 0.930 / 0.965 kg | 0.750 / 0.785 kg |
| EEF 相对 `taccap_base_link` | `[0.03485, 0, 0.2092578]` m | `[0.036575, 0, 0.2009217]` m |
| 相对主爪的偏移（在 `<side>_follower_link` 中） | EEF (−1.725, 0, +8.336) mm，相机 (−1.80, 0, +8.35) mm | 小于 0.1 mm |

- 所有 link 的轴向一致：+Z 沿工具轴指向指尖，+Y 指向左手指。
- 手指开合范围 0 至 0.5047 rad（28.92°）；右手指主动，左手指镜像跟随。
- EEF 为闭合指尖中心。带转接件时，`taccap_mount_link` 位于 `taccap_base_link` 下方 12 mm。
- `*_camera_optical_link` 是腕部相机视点，位于镜窗外表面顶点；相机外参和仿真相机请使用它。
- 主爪的 `<side>_follower_link` 等同于从爪的 `taccap_base_link`。`<side>_tracker_link` 精确复现
  TacCap-Gripper 内置的 tracker → EE 外参。

规范文档：[坐标系、法兰与命名](docs/TACCAP_FLANGE_FRAMES-zh.md) · [外观](docs/APPEARANCE-zh.md)。

## 开发

```bash
pip install -e '.[dev]'
python scripts/import_slave_rs00.py         # 从快照生成 RS00 的 Xacro 和网格
python scripts/import_slave.py              # 从快照生成 EL05 的 Xacro 和网格
python scripts/generate_appearance_parts.py # 按材质拆分的网格零件与丝印
python scripts/generate_models.py           # 从爪 URDF 与 MJCF
python scripts/generate_usd.py              # 从爪 USD
python scripts/generate_master_models.py    # 主爪 Xacro、MJCF 与 USD
python -m pytest -q
```

请按上述顺序运行模型生成脚本。CI 使用 `--check` 运行这六个脚本，检查生成文件是否已过期。

- 从爪模型来自 `vendor/` 中哈希锁定的快照，见[模型更新流程](docs/UPSTREAM_SLAVE.md)。
- 修改主爪请编辑 `ros/taccap_master_description/urdf/` 下的 URDF。
- 颜色来自[外观](docs/APPEARANCE-zh.md)中说明的数据文件。
- 其余文件都是生成的。

可在仓库中重新生成首页动图。`MUJOCO_GL=egl` 在支持 EGL 的 Linux 环境中启用离屏渲染。

```bash
python -m pip install -e '.[dev]' Pillow
MUJOCO_GL=egl python scripts/render-readme-previews.py
```

## 相关链接

- [XTac UMI G1 文档](https://xenserobotics-ai.github.io/xtac-umi-g1-docs/)
- [TacCap-Gripper SDK](https://github.com/XenseRobotics-AI/taccap-gripper)：电机控制、IMU/编码器读取、逐台相机内参

## 许可与联系

MIT 许可，见 [LICENSE](LICENSE)。来源与第三方声明：
[RS00 从爪](ros/taccap_slave_rs00_description/NOTICE.md)、[EL05 从爪](ros/taccap_slave_description/NOTICE.md)、
[主爪](ros/taccap_master_description/NOTICE.md)。

问题请提交 GitHub issue 或联系 dylan@xenserobotics.com。
