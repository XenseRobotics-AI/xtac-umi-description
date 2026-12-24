# 从夹爪模型快照与更新流程

## 来源与方法

两种从夹爪的 URDF、网格和物理参数都来自 Xense 发布的 TacCap G1 从夹爪模型版本，以快照形式
纳入本仓库（删除不属于模型数据的 URDF 注释），并按文件 SHA-256 锁定。版本变化见 [CHANGELOG](../CHANGELOG.md)。

| 型号 | 快照 | 版本 | 适配脚本 | ROS 包 |
| --- | --- | --- | --- | --- |
| RS00（左右手） | `vendor/taccap_slave_rs00/` | `slave-v2026.12.05` | `scripts/import_slave_rs00.py` | `taccap_slave_rs00_description` |
| EL05（左右通用） | `vendor/taccap_slave/` | `slave-v2026.10.23` | `scripts/import_slave.py` | `taccap_slave_description` |

采用 **vendoring（快照纳入本仓库）+ 文件哈希锁定 + 可复现的本地适配**：普通 clone 即包含全部
运行资源；原始快照、本地适配和生成产物可分别审查。

- `vendor/<snapshot>/source/`：模型快照，只包含 `urdf/`、`meshes/`、`LICENSES/`（由各脚本的
  `SNAPSHOT_PREFIXES` 定义）。
- `vendor/<snapshot>/upstream.json`：模型说明、版本，以及快照中每个文件的 SHA-256。
- `config/upstream.json`（各 ROS 包内）：随 ROS/Python 包分发的锁文件副本。

## 本地适配与派生格式

两种型号共同的适配：

1. 保留现有装配接口：裸模型去掉快照中空的 `flange_link` 和 12 mm 固定连接，以 `taccap_base_link`
   为根；带安装座模型把 `flange_link` / `flange_to_base_joint` 改名为 `taccap_mount_link` /
   `taccap_mount_joint`，其物理参数与 12 mm 变换保留。各物理部件的局部参数不变。
2. 将 URDF 转成支持 `prefix`、`with_mount`、`mesh_root` 的 Xacro（RS00 另有必填的 `side`）；
   复制 visual/collision 网格，保持字节不变。
3. 由 Xacro 生成 URDF，再转换成 **MJCF 和 USD**。快照中没有 MJCF/USD，这些格式均为本仓库生成。

型号相关的适配：

- EL05：保留 **1.1 N·m** 力矩上限，覆盖快照 URDF 的 4 N·m；`taccap_camera_link` 沿 −Z 移 2.75 mm，
  与 RS00 的相机安装基准（窗环后 22.7 mm）一致。按材质拆分的 visual 零件由
  `scripts/generate_appearance_parts.py` 生成。
- RS00：力矩上限 **3.6 N·m**（RobStride RS00 持续堵转扭矩）。快照自带按材质拆分的 visual 网格；
  导入脚本检查左右手的材质、裸模型与带安装座模型的一致性，并按各侧 `config/<side>/model.json`
  中的 `urdf_frames.imu` 添加固定坐标系 `taccap_imu_link`。
- 两种型号：`taccap_camera_optical_link` 相对 `taccap_camera_link` 沿光轴前移 25.7 mm，落在镜窗外表面顶点。

质心和完整惯量张量直接保留快照数值。MJCF 的执行器、传感器、接触/控制参数在各包的
`config/mujoco.xml` 维护；电机凸包与夹指铰链重叠，因此排除电机与左右夹指的内部碰撞，物体与夹爪
的碰撞仍保留。USD 同步这些过滤。

## 更新到新的模型版本

1. 在独立分支上修改，保持工作区干净。
2. 将新版本的 `urdf/`、`meshes/`、`LICENSES/` 放到临时目录，审查与现有快照的差异，确认质量、惯量、
   几何和坐标接口的变化。
3. 用新内容整体替换对应的 `vendor/<snapshot>/source/`（包括移除已删除的旧文件），删除 URDF 中的
   注释（`<!-- -->`），再更新 `upstream.json` 的版本和文件哈希。模型数据不直接叠加本地修改。
4. 审查对应导入脚本的适配是否仍适用，运行下面的生成和验证命令，并在 `CHANGELOG.md` 记录变化。
5. 将模型文件更新与适配/生成结果分开提交，便于审查。

```bash
python scripts/import_slave_rs00.py
python scripts/import_slave.py
python scripts/generate_appearance_parts.py
python scripts/generate_models.py
python scripts/generate_usd.py
python scripts/import_slave_rs00.py --check
python scripts/import_slave.py --check
python scripts/generate_appearance_parts.py --check
python scripts/generate_models.py --check
python scripts/generate_usd.py --check
python scripts/generate_master_models.py --check
python -m pytest -q
python -m build
```

校验涵盖快照与网格哈希、快照与本地的质量/质心/完整惯量/运动学对比、MuJoCo 编译与开合、USD
引用和物理属性、Xacro 多实例前缀与安装包资源路径。ROS/RViz 实际运行、Isaac Sim PhysX 运行及
硬件动力学需在相应环境验证。
