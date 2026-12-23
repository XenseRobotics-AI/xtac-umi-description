import hashlib
import json
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

import mujoco
import numpy as np
import pytest
import xacro
from scipy.spatial.transform import Rotation
from taccap_description import slave as el05
from taccap_description import slave_rs00 as slave
ASSET_ROOT = slave.ASSET_ROOT
get_mjcf_path = slave.get_mjcf_path
get_urdf_path = slave.get_urdf_path
SIDES = slave.SIDES


def transform(origin):
    result = np.eye(4)
    if origin is not None:
        result[:3, 3] = np.fromstring(origin.get("xyz", "0 0 0"), sep=" ")
        result[:3, :3] = Rotation.from_euler(
            "xyz", np.fromstring(origin.get("rpy", "0 0 0"), sep=" ")
        ).as_matrix()
    return result


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("with_mount", [False, True])
def test_portable_files_and_mjcf_compile_after_relocation(tmp_path, side, with_mount):
    destination = tmp_path / "relocated assets"
    shutil.copytree(ASSET_ROOT, destination)
    for source in (
        get_urdf_path(side=side, with_mount=with_mount),
        get_mjcf_path(side=side, with_mount=with_mount),
    ):
        path = destination / source.relative_to(ASSET_ROOT)
        root = ET.parse(path).getroot()
        for element in root.iter():
            value = element.get("filename") or element.get("file")
            if value:
                assert not Path(value).is_absolute() and "://" not in value
                target = (path.parent / value).resolve()
                assert target.is_relative_to(destination)
                assert target.is_file()
                # Each side references only its own meshes.
                if element.tag == "mesh":
                    assert target.is_relative_to(destination / "meshes" / side)
        if root.tag == "mujoco":
            model = mujoco.MjModel.from_xml_path(str(path))
            assert (model.nq, model.nu, model.neq) == (2, 1, 1)
    mujoco.MjModel.from_xml_path(str(destination / "mjcf" / f"scene_{side}.xml"))


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("with_mount", [False, True])
@pytest.mark.parametrize("opening", [0.0, 0.25, 0.73, 1.0])
def test_urdf_fk_and_inertias_match_mjcf(side, with_mount, opening):
    urdf = ET.parse(get_urdf_path(side=side, with_mount=with_mount)).getroot()
    model = mujoco.MjModel.from_xml_path(str(get_mjcf_path(side=side, with_mount=with_mount)))
    data = mujoco.MjData(model)
    angle = opening * np.deg2rad(28.92)
    data.qpos[:] = [-angle, angle]
    mujoco.mj_forward(model, data)
    joints = urdf.findall("joint")
    links = {link.get("name"): link for link in urdf.findall("link")}
    roots = set(links) - {joint.find("child").get("link") for joint in joints}
    assert len(roots) == 1
    poses = {roots.pop(): np.eye(4)}
    pending = joints[:]
    while pending:
        before = len(pending)
        for joint in pending[:]:
            parent = joint.find("parent").get("link")
            if parent not in poses:
                continue
            motion = np.eye(4)
            if joint.get("type") == "revolute":
                axis = np.fromstring(joint.find("axis").get("xyz"), sep=" ")
                motion[:3, :3] = Rotation.from_rotvec(
                    axis * angle * (-1 if joint.get("name") == "taccap_left_finger_joint" else 1)
                ).as_matrix()
                mj_joint = model.joint(joint.get("name"))
                limit = joint.find("limit")
                np.testing.assert_allclose(
                    mj_joint.range,
                    [float(limit.get("lower")), float(limit.get("upper"))],
                )
            child = joint.find("child").get("link")
            poses[child] = poses[parent] @ transform(joint.find("origin")) @ motion
            pending.remove(joint)
        assert len(pending) < before, "URDF contains a cycle or disconnected links"
    for name, expected in poses.items():
        actual = data.body(name)
        np.testing.assert_allclose(actual.xpos, expected[:3, 3], atol=1e-12)
        np.testing.assert_allclose(
            actual.xmat.reshape(3, 3), expected[:3, :3], atol=1e-12
        )
        inertial = links[name].find("inertial")
        if inertial is None:
            continue
        body = model.body(name)
        assert body.mass[0] == pytest.approx(float(inertial.find("mass").get("value")))
        np.testing.assert_allclose(
            body.ipos, transform(inertial.find("origin"))[:3, 3], atol=1e-12
        )
        values = {
            key: float(value) for key, value in inertial.find("inertia").attrib.items()
        }
        expected_inertia = np.array(
            [
                [values["ixx"], values["ixy"], values["ixz"]],
                [values["ixy"], values["iyy"], values["iyz"]],
                [values["ixz"], values["iyz"], values["izz"]],
            ]
        )
        rotation = Rotation.from_quat(body.iquat[[1, 2, 3, 0]]).as_matrix()
        np.testing.assert_allclose(
            rotation @ np.diag(body.inertia) @ rotation.T, expected_inertia, atol=1e-10
        )
        assert np.all(np.linalg.eigvalsh(expected_inertia) > 0)


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("with_mount", [False, True])
def test_single_command_couples_both_fingers(side, with_mount):
    model = mujoco.MjModel.from_xml_path(str(get_mjcf_path(side=side, with_mount=with_mount)))
    data = mujoco.MjData(model)
    data.qpos[:] = [-np.deg2rad(28.92), np.deg2rad(28.92)]
    data.ctrl[0] = 0.3
    for _ in range(1500):
        mujoco.mj_step(model, data)
    assert np.isfinite(data.qpos).all()
    assert 0.15 < data.qpos[1] < 0.45
    assert data.qpos[0] == pytest.approx(-data.qpos[1], abs=2e-3)
    root = ET.parse(get_urdf_path(side=side, with_mount=with_mount)).getroot()
    mimic = root.find("./joint[@name='taccap_left_finger_joint']/mimic")
    assert mimic.attrib == {
        "joint": "taccap_right_finger_joint",
        "multiplier": "-1",
        "offset": "0",
    }


def test_xacro_can_compose_two_prefixed_grippers(tmp_path):
    path = ASSET_ROOT / "urdf" / "taccap_g1_slave_rs00_macro.xacro"
    source = tmp_path / "pair.xacro"
    source.write_text(
        f"""<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="pair">
      <xacro:include filename="{path}"/>
      <link name="world"/>
      <xacro:taccap_g1_slave_rs00 side="left" prefix="left_" with_mount="false"/>
      <xacro:taccap_g1_slave_rs00 side="right" prefix="right_" with_mount="true"/>
      <joint name="left_mount" type="fixed"><parent link="world"/><child link="left_taccap_base_link"/></joint>
      <joint name="right_mount" type="fixed"><parent link="world"/><child link="right_taccap_mount_link"/></joint>
    </robot>"""
    )
    root = ET.fromstring(xacro.process_file(str(source)).toxml())
    for tag in ("link", "joint", "material"):
        names = [element.get("name") for element in root.findall(tag)]
        assert len(names) == len(set(names))
    for prefix in ("left_", "right_"):
        mimic = root.find(f"./joint[@name='{prefix}taccap_left_finger_joint']/mimic")
        assert mimic.get("joint") == f"{prefix}taccap_right_finger_joint"
        imu = root.find(f"joint[@name='{prefix}taccap_imu_joint']")
        assert imu.find("parent").get("link") == f"{prefix}taccap_base_link"
        assert imu.find("child").get("link") == f"{prefix}taccap_imu_link"
        assert root.find(f"link[@name='{prefix}taccap_imu_link']") is not None
    for prefix in ("left_", "right_"):
        meshes = root.findall(f".//link[@name='{prefix}taccap_base_link']//mesh")
        assert meshes and all(
            mesh.get("filename").startswith(f"package://taccap_slave_rs00_description/meshes/{prefix[:-1]}/")
            for mesh in meshes
        )
    # The two sides are distinct CAD models: their body meshes differ.
    assert root.find(".//link[@name='left_taccap_base_link']/visual[@name='left_body_link_visual_pcb']") is not None
    assert root.find(".//link[@name='right_taccap_base_link']/visual[@name='right_body_link_visual_pcb']") is None


@pytest.mark.parametrize("side", ["", "up", "Left"])
def test_xacro_rejects_a_missing_or_unknown_side(tmp_path, side):
    with pytest.raises(xacro.XacroException):
        xacro.process_file(
            str(ASSET_ROOT / "urdf" / "taccap_g1_slave_rs00.urdf.xacro"),
            mappings={"side": side} if side else {},
        )


@pytest.mark.parametrize("function", [get_urdf_path, get_mjcf_path, slave.get_usd_path, slave.get_config_path])
def test_python_api_requires_a_known_side(function):
    with pytest.raises(TypeError):
        function()
    with pytest.raises(ValueError):
        function(side="up")


@pytest.mark.parametrize("side", SIDES)
def test_meshes_match_recorded_hashes(side):
    metadata = json.loads(slave.get_config_path(side=side).read_text())
    assert metadata["side"] == side
    assert set(metadata["mesh_sha256"]) == {
        str(p.relative_to(ASSET_ROOT / "meshes" / side)) for p in (ASSET_ROOT / "meshes" / side).rglob("*.STL")
    }
    for filename, expected in metadata["mesh_sha256"].items():
        assert (
            hashlib.sha256((ASSET_ROOT / "meshes" / side / filename).read_bytes()).hexdigest()
            == expected
        )


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("with_mount", [False, True])
def test_closed_open_closed_motion_and_signed_limits(side, with_mount):
    model = mujoco.MjModel.from_xml_path(str(get_mjcf_path(side=side, with_mount=with_mount)))
    model.opt.gravity[:] = 0
    data = mujoco.MjData(model)
    limit = np.deg2rad(28.92)
    np.testing.assert_allclose(model.jnt_range, [[-limit, 0], [0, limit]])
    np.testing.assert_allclose(model.jnt_axis, [[1, 0, 0], [1, 0, 0]])
    np.testing.assert_allclose(model.actuator_ctrlrange, [[0, limit]])
    assert model.actuator_trnid[0, 0] == model.joint("taccap_right_finger_joint").id
    for opening in (1.0, 0.0, 0.5, 0.0):
        target = opening * limit
        data.ctrl[0] = target
        for _ in range(1500):
            mujoco.mj_step(model, data)
        np.testing.assert_allclose(data.qpos, [-target, target], atol=2e-3)
        assert data.ncon == 0


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("with_mount", [False, True])
def test_finger_torque_limit_is_the_motor_stall_torque(side, with_mount):
    """URDF effort and the MJCF actuator forcerange both equal the RS00 continuous stall torque."""
    motor = json.loads(slave.get_config_path(side=side).read_text())["finger_motor"]
    assert motor["motor"] == "RobStride RS00"
    torque = motor["continuous_stall_torque_nm"]
    assert torque == 3.6
    urdf = ET.parse(get_urdf_path(side=side, with_mount=with_mount)).getroot()
    for joint in urdf.findall("joint[@type='revolute']"):
        assert float(joint.find("limit").get("effort")) == torque
    model = mujoco.MjModel.from_xml_path(str(get_mjcf_path(side=side, with_mount=with_mount)))
    index = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, "gripper")
    assert model.actuator_forcelimited[index]
    np.testing.assert_allclose(model.actuator_forcerange[index], [-torque, torque])


def test_el05_and_rs00_macros_compose_in_one_robot(tmp_path):
    """A cell with an EL05 slave and an RS00 slave: distinct macros, prefixes keep names unique."""
    source = tmp_path / "mixed.xacro"
    source.write_text(
        f"""<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="mixed">
      <xacro:include filename="{el05.get_xacro_path()}"/>
      <xacro:include filename="{slave.get_xacro_path()}"/>
      <xacro:taccap_g1_slave prefix="old_" with_mount="true"/>
      <xacro:taccap_g1_slave_rs00 side="left" prefix="new_" with_mount="true"/>
    </robot>"""
    )
    root = ET.fromstring(xacro.process_file(str(source)).toxml())
    for tag in ("link", "joint", "material"):
        names = [element.get("name") for element in root.findall(tag)]
        assert len(names) == len(set(names))
    old = {m.get("filename") for m in root.findall(".//link[@name='old_taccap_base_link']//mesh")}
    new = {m.get("filename") for m in root.findall(".//link[@name='new_taccap_base_link']//mesh")}
    assert all(f.startswith("package://taccap_slave_description/meshes/") for f in old)
    assert all(f.startswith("package://taccap_slave_rs00_description/meshes/left/") for f in new)
