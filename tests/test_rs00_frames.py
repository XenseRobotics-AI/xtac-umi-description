"""Frames, EEF and camera of the RS00 slave, and its offsets from the masters."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from taccap_description import master, slave_rs00
from test_taccap_flange_frames import fingertip_face_centre, frames, mesh_triangles, visuals, world_inertias

MASTER_ASSET_ROOT = master.ASSET_ROOT
get_master_urdf_path = master.get_urdf_path
SLAVE_ASSET_ROOT = slave_rs00.ASSET_ROOT
get_urdf_path = slave_rs00.get_urdf_path
SIDES = slave_rs00.SIDES

# camera_link -> camera_optical_link along +Z: the lens window's outer apex.
OPTICAL_AHEAD = .0257


def slave_meta(side):
    return json.loads(slave_rs00.get_config_path(side=side).read_text())["urdf_frames"]


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("with_mount", [False, True])
@pytest.mark.parametrize("opening", [0, .25, 1])
def test_slave_geometry_inertias_and_eef_match_locked_upstream(side, with_mount, opening):
    # Upstream names its mounted URDFs ``..._with_mount_.urdf``.
    suffix = "_with_mount_" if with_mount else ""
    current = ET.parse(get_urdf_path(side=side, with_mount=with_mount)).getroot()
    source = Path(__file__).resolve().parents[1] / "vendor/taccap_slave_rs00/source"
    original = ET.parse(source / f"urdf/taccap_g1_slave_{side}{suffix}.urdf").getroot()
    angle = opening * .5047492196767601
    old_fk, new_fk = frames(original, angle), frames(current, angle)
    # Upstream RS00 already uses this package's roots and frame names.
    shift = np.eye(4)
    names = {"taccap_base_link", "taccap_motor_link", "taccap_camera_body_link",
             "taccap_left_finger_link", "taccap_right_finger_link", "taccap_eef_link",
             "taccap_camera_link", "taccap_camera_optical_link", "taccap_imu_link"}
    assert {l.get("name") for l in current.findall("link")} == names | ({"taccap_mount_link"} if with_mount else set())
    children = {j.find("child").get("link") for j in current.findall("joint")}
    assert {l.get("name") for l in current.findall("link")} - children == {"taccap_mount_link" if with_mount else "taccap_base_link"}
    # The IMU is local to this package. Check it separately from the locked frames.
    assert new_fk.keys() == old_fk.keys() | {"taccap_imu_link"}
    imu = current.find("joint[@name='taccap_imu_joint']")
    assert imu.get("type") == "fixed"
    assert imu.find("parent").get("link") == "taccap_base_link"
    assert imu.find("child").get("link") == "taccap_imu_link"
    assert not list(current.find("link[@name='taccap_imu_link']"))
    y = {"left": .0272, "right": .0325}[side]
    pose = new_fk["taccap_imu_link"]
    np.testing.assert_allclose(pose[:3, 3], [-.0152, y, .0609 if with_mount else .0489], atol=1e-12)
    np.testing.assert_allclose(pose[:3, :3], new_fk["taccap_eef_link"][:3, :3], atol=1e-12)
    # The optical frame moves 25.7 mm along +Z from
    # camera_link onto the window's outer apex (scripts/import_slave_rs00.py OPTICAL_XYZ).
    optical_shift = np.eye(4)
    optical_shift[2, 3] = OPTICAL_AHEAD
    for name in old_fk:
        expected = shift @ old_fk[name]
        if name == "taccap_camera_optical_link":
            camera = old_fk["taccap_camera_link"]
            expected = shift @ camera @ optical_shift @ np.linalg.inv(camera) @ old_fk[name]
        np.testing.assert_allclose(new_fk[name], expected, atol=1e-12)
    old_visuals, new_visuals = visuals(original, old_fk), visuals(current, new_fk)
    assert old_visuals.keys() == new_visuals.keys()
    for mesh, pose in old_visuals.items():
        np.testing.assert_allclose(new_visuals[mesh], shift @ pose, atol=1e-12)
    old_inertias, new_inertias = world_inertias(original, old_fk), world_inertias(current, new_fk)
    assert len(new_inertias) == (6 if with_mount else 5)
    for name, (mass, com, tensor) in new_inertias.items():
        old_mass, old_com, old_tensor = old_inertias[name]
        assert mass == old_mass
        np.testing.assert_allclose(com, (shift @ np.append(old_com, 1))[:3], atol=1e-12)
        np.testing.assert_allclose(tensor, old_tensor, atol=1e-15)


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("with_mount", [False, True])
def test_slave_flange_axes_and_eef_offset(side, with_mount):
    root = ET.parse(get_urdf_path(side=side, with_mount=with_mount)).getroot()
    fk = frames(root, 0)
    eef = np.linalg.inv(fk["taccap_base_link"]) @ fk["taccap_eef_link"]
    np.testing.assert_allclose(eef[:3, :3], np.eye(3), atol=1e-12)
    np.testing.assert_allclose(eef[:3, 3], [.03485, 0, .209257751567], atol=1e-11)
    meta = slave_meta(side)
    np.testing.assert_allclose(eef[:3, 3], meta["base_to_eef_xyz_m"], atol=1e-11)
    np.testing.assert_allclose(fk["taccap_eef_link"][:3, 3], meta["with_mount" if with_mount else "without_mount"]["root_to_eef_xyz_m"], atol=1e-11)


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("with_mount", [False, True])
def test_slave_flange_lies_on_mounting_faces(side, with_mount):
    root = ET.parse(get_urdf_path(side=side, with_mount=with_mount)).getroot()
    poses = visuals(root, frames(root, 0))

    def face_area(mesh, z, normal_sign):
        t = poses[mesh]
        tri = mesh_triangles(SLAVE_ASSET_ROOT, side, mesh) @ t[:3, :3].T + t[:3, 3]
        normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        flat = (np.ptp(tri[:, :, 2], axis=1) < 1e-7) & (abs(tri[:, :, 2].mean(1) - z) < 1e-7)
        return np.linalg.norm(normal[flat & (normal[:, 2] * normal_sign > 0)], axis=1).sum() / 2

    mating = .012 if with_mount else 0
    # The body's rear face rests on the Asm_link gripper-side face (taccap_base_link).
    assert face_area("body_link.STL", mating, -1) > 5e-4
    if with_mount:
        assert face_area("flange_link.STL", 0, -1) > 1e-3
        assert face_area("flange_link.STL", mating, 1) > 5e-4
        t = poses["flange_link.STL"]
        tri = mesh_triangles(SLAVE_ASSET_ROOT, side, "flange_link.STL") @ t[:3, :3].T + t[:3, 3]
        assert tri[:, :, 2].min() == pytest.approx(0, abs=1e-9)


def correspondence_model(model):
    """URDF root, link prefix, slave-base-equivalent frame and fingertip meshes per model."""
    if model.startswith("slave_"):
        _, side, *mount = model.split("_")
        root = ET.parse(get_urdf_path(side=side, with_mount=bool(mount))).getroot()
        return root, "taccap", "taccap_base_link", SLAVE_ASSET_ROOT, side, ["left_link.STL", "right_link.STL"]
    root = ET.parse(get_master_urdf_path(side=model)).getroot()
    return root, model, f"{model}_follower_link", MASTER_ASSET_ROOT, model, ["link1.STL", "link2.STL"]


@pytest.mark.parametrize("model", ["slave_left", "slave_right"])
def test_eef_is_the_fingertip_face_centre(model):
    root, prefix, _, base, side, meshes = correspondence_model(model)
    fk = frames(root, 0)
    eef = fk[f"{prefix}_eef_link"]
    np.testing.assert_allclose(eef[:3, :3], fk[f"{prefix}_base_link"][:3, :3], atol=1e-12)
    np.testing.assert_allclose(eef[:3, 3], fingertip_face_centre(root, base, side, meshes), atol=1e-4 if model.startswith("slave") else 1e-5)
    assert not list(root.find(f"link[@name='{prefix}_eef_link']"))


def follower_features(model, angle):
    """EEF, camera, fingertip-face centre and hinge (y, z) lines in the slave-base frame."""
    root, prefix, mount, base, side, meshes = correspondence_model(model)
    fk = frames(root, angle)
    inverse = np.linalg.inv(fk[mount])
    np.testing.assert_allclose(inverse[:3, :3], np.eye(3), atol=1e-12)
    fingers = ("left_finger", "right_finger") if model.startswith("slave") else ("left", "right")
    return {
        "eef": (inverse @ fk[f"{prefix}_eef_link"])[:3, 3],
        "camera": (inverse @ fk[f"{prefix}_camera_link"])[:3, 3],
        "tips": (inverse @ np.append(fingertip_face_centre(root, base, side, meshes, angle), 1))[:3],
        # Hinge axes are +X, so only the (y, z) lines are compared.
        **{f"{f.split('_')[0]}_hinge_yz": (inverse @ fk[f"{prefix}_{f}_link"])[1:3, 3] for f in fingers},
    }


SLAVES = ["slave_left", "slave_left_mount", "slave_right", "slave_right_mount"]


@pytest.mark.parametrize("opening", [0, .5, 1])
def test_both_rs00_slaves_agree_in_the_follower_frame(opening):
    """The left and right RS00 slaves (with or without adapter) share every feature."""
    angle = opening * .5047492196767601
    reference = follower_features(SLAVES[0], angle)
    for model in SLAVES[1:]:
        for key, value in follower_features(model, angle).items():
            np.testing.assert_allclose(value, reference[key], atol=1e-4, err_msg=f"{model} {key}")


@pytest.mark.parametrize("side", SIDES)
def test_master_to_slave_offsets_are_the_documented_ones(side):
    """The masters still match the EL05 slave; the RS00 EEF and camera offsets are recorded in model.json."""
    documented = slave_meta(side)["master_correspondence"]["slave_minus_master_xyz_m"]
    rs00, master_features = follower_features(f"slave_{side}", 0), follower_features(side, 0)
    for key in ("eef", "camera"):
        np.testing.assert_allclose(rs00[key] - master_features[key], documented[key], atol=1e-6, err_msg=key)
    # A real offset, not a stale EL05 copy: the EEF moved by more than 1 mm.
    assert np.linalg.norm(rs00["eef"] - master_features["eef"]) > 1e-3


# (model, with_mount, prefix, window ring distance ahead of the camera origin):
# the RS00 camera datum, 22.7 mm behind the ring, which the EL05 slave and masters share.
CAMERA_CASES = [
    ("slave_left", False, "taccap", .0227),
    ("slave_left", True, "taccap", .0227),
    ("slave_right", False, "taccap", .0227),
    ("slave_right", True, "taccap", .0227),
]


@pytest.mark.parametrize("model,with_mount,prefix,ring", CAMERA_CASES)
def test_camera_frames_sit_on_the_dome_window(model, with_mount, prefix, ring):
    """Camera origin lies on the dome-window axis, at the documented depth behind the ring."""
    if model.startswith("slave"):
        side = model.split("_")[1]
        root, base = ET.parse(get_urdf_path(side=side, with_mount=with_mount)).getroot(), SLAVE_ASSET_ROOT
    else:
        root, base, side = ET.parse(get_master_urdf_path(side=model)).getroot(), MASTER_ASSET_ROOT, model
    fk = frames(root, 0)
    camera, optical = fk[f"{prefix}_camera_link"], fk[f"{prefix}_camera_optical_link"]
    for name in ("camera", "camera_optical"):
        assert not list(root.find(f"link[@name='{prefix}_{name}_link']"))  # Massless frames.
    camera_mesh = "camera_link.STL" if model.startswith("slave") else "base_link.STL"
    t = visuals(root, fk)[camera_mesh]
    tri = mesh_triangles(base, side, camera_mesh) @ t[:3, :3].T + t[:3, 3]
    # camera_link shares the flange/EEF axes (+Z along the window normal);
    # REP-103 optical: +Z optical axis, +Y (image down) toward the off-axis fingers.
    np.testing.assert_allclose(camera[:3, :3], fk[f"{prefix}_eef_link"][:3, :3], atol=1e-12)
    np.testing.assert_allclose(optical[:3, :3], camera[:3, :3] @ Rotation.from_euler("z", -np.pi / 2).as_matrix(), atol=1e-12)
    np.testing.assert_allclose(optical[:3, 2], camera[:3, 2], atol=1e-12)
    # The optical frame sits on the window's outer apex, 25.7 mm ahead along +Z.
    np.testing.assert_allclose(optical[:3, 3], camera[:3, 3] + camera[:3, 2] * OPTICAL_AHEAD, atol=1e-12)
    np.testing.assert_allclose(optical[:3, 1] @ fk[f"{prefix}_eef_link"][:3, 0], 1, atol=1e-12)
    if model.startswith("slave"):
        base_frame = fk["taccap_base_link"]
        np.testing.assert_allclose(np.linalg.inv(base_frame)[:3] @ np.append(camera[:3, 3], 1), [-.02465, 0, .06685], atol=1e-9)
        np.testing.assert_allclose(slave_meta(side)["camera"]["base_to_camera_xyz_m"], [-.02465, 0, .06685], atol=1e-12)
    # Flat window ring (r 8.5-9.2 mm) lies `ring` ahead of the origin, on its axis.
    # Express in (axial, lateral, lateral) = (camera z, x, y).
    local = ((tri.reshape(-1, 3) - camera[:3, 3]) @ camera[:3, :3])[:, [2, 0, 1]]
    ring_distance = ring
    local[:, 0] -= ring
    radius = np.hypot(local[:, 1], local[:, 2])
    ring = (abs(local[:, 0]) < 1e-6) & (radius > .0084) & (radius < .0093)
    assert ring.sum() > 20
    assert radius[ring].min() == pytest.approx(.0085, abs=2e-5)
    # Spherical dome (R 13.91 mm) is centred on the optical axis and rises 3.0 mm.
    cap = np.unique(local[(radius < .0085) & (local[:, 0] > 1e-6)].round(9), axis=0)
    a = np.c_[2 * cap, np.ones(len(cap))]
    solution = np.linalg.lstsq(a, (cap ** 2).sum(1), rcond=None)[0]
    centre = solution[:3]
    np.testing.assert_allclose(centre[1:], 0, atol=1e-5)
    assert np.sqrt(solution[3] + centre @ centre) == pytest.approx(.013907, abs=2e-6)
    assert cap[:, 0].max() == pytest.approx(.003, abs=1e-6)
    # That apex, ring + dome, is the optical origin.
    assert ring_distance + cap[:, 0].max() == pytest.approx(OPTICAL_AHEAD, abs=1e-6)
