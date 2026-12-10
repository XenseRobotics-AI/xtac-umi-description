"""Appearance of the RS00 slave: the same palette as the EL05 slave and masters.

The RS00 meshes arrive from upstream already split per material, in link
frames with +Z along the finger (the EL05 and master meshes use native CAD +X).
"""

import json
import xml.etree.ElementTree as ET

import numpy as np
import pytest
from pxr import Usd, UsdShade
from taccap_description import slave_rs00 as slave

from test_appearance import EXPECTED, _area, _read, _solid_materials, urdf_materials

ASSET_ROOT = slave.ASSET_ROOT
get_urdf_path = slave.get_urdf_path
get_usd_path = slave.get_usd_path
SIDES = slave.SIDES
# The RS00 slave adapter is anodised AL6061-T6.
SLAVE_EXPECTED = {**EXPECTED, "taccap_al6061_t6_anodized": ((0.71, 0.72, 0.72), 0.75, 0.55)}
FINGER_MESHES = [(side, stem) for side in SIDES for stem in ("left_link", "right_link")]
AXIS = 2  # finger axis in the RS00 mesh files


def _finger_dir(side):
    return ASSET_ROOT / "meshes" / side


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("stem", ["left_link", "right_link"])
@pytest.mark.parametrize("faces", [296, 1136])
def test_shipped_screw_heads_are_black(side, stem, faces):
    """Every fingertip screw head / pin ships black in the parts."""
    screws = _solid_materials(ASSET_ROOT / "meshes" / side, stem, faces)
    assert screws
    for materials in screws:
        assert set(materials) == {"black"}, (stem, materials)


@pytest.mark.parametrize("side", SIDES)
def test_slave_fingertips_are_yellow_on_both_hands(side):
    materials = urdf_materials(get_urdf_path(side=side, with_mount=True))
    for name in SLAVE_EXPECTED:
        np.testing.assert_allclose(materials[name], SLAVE_EXPECTED[name][0], atol=1e-6)
    root = ET.parse(get_urdf_path(side=side)).getroot()
    for finger in ("left_finger", "right_finger"):
        meshes = {
            visual.find("geometry/mesh").get("filename").split("/")[-1]
            for visual in root.findall(
                f".//link[@name='taccap_{finger}_link']/visual"
            )
        }
        assert f"{finger.split('_')[0]}_link__yellow.STL" in meshes
    # No pink/cyan side coding from the previous design.
    for rgb in materials.values():
        assert not (abs(rgb[0] - 0.96) < 0.01 and abs(rgb[1] - 0.45) < 0.01)
        assert not (abs(rgb[0] - 0.20) < 0.01 and abs(rgb[1] - 0.83) < 0.01)


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("stem", ["body_link", "motor_link", "left_link", "right_link", "camera_link", "flange_link"])
def test_slave_parts_reassemble_the_upstream_mesh(side, stem):
    """Upstream's per-material parts cover its complete mesh (cuts add triangles, not area)."""
    directory = ASSET_ROOT / "meshes" / side
    parts = sorted(directory.glob(f"{stem}__*.STL"))
    assert parts
    assert sum(_area(part) for part in parts) == pytest.approx(_area(directory / f"{stem}.STL"), rel=1e-6)


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("with_mount", [False, True])
def test_slave_usd_carries_the_materials(side, with_mount):
    stage = Usd.Stage.Open(str(get_usd_path(side=side, with_mount=with_mount)))
    materials = {
        prim.GetName(): prim
        for prim in stage.Traverse()
        if prim.GetTypeName() == "Material"
    }
    assert set(materials) == set(SLAVE_EXPECTED)
    for name, (rgb, metallic, roughness) in SLAVE_EXPECTED.items():
        shader = stage.GetPrimAtPath(f"/TacCap/Looks/{name}/Shader")
        assert shader.GetAttribute("info:id").Get() == "UsdPreviewSurface"
        np.testing.assert_allclose(
            tuple(shader.GetAttribute("inputs:diffuseColor").Get()), rgb, atol=1e-6
        )
        assert shader.GetAttribute("inputs:metallic").Get() == pytest.approx(
            metallic, abs=1e-6
        )
        assert shader.GetAttribute("inputs:roughness").Get() == pytest.approx(
            roughness, abs=1e-6
        )
    # Every visual binds exactly one material; yellow is carried by the yellow parts.
    urdf = ET.parse(get_urdf_path(side=side, with_mount=with_mount)).getroot()
    expected_yellow = [
        visual.get("name")
        for visual in urdf.findall(".//visual")
        if visual.find("material").get("name") == "taccap_yellow"
    ]
    yellow = []
    for prim in stage.Traverse():
        if prim.GetTypeName() != "Mesh" or prim.GetName().endswith("_collision"):
            continue
        binding = UsdShade.MaterialBindingAPI(prim).GetDirectBinding().GetMaterialPath()
        assert binding, prim.GetPath()
        if binding.name == "taccap_yellow":
            yellow.append(prim.GetPath().name)
    assert sorted(yellow) == sorted(expected_yellow)
    assert len(yellow) == 4  # camera collar, cable cover on the motor, both fingertips


@pytest.mark.parametrize("side, stem", FINGER_MESHES)
def test_shipped_fingertip_nub_is_black(side, stem):
    """The small TPU nub at the very end of every fingertip ships black on all
    sides: nothing yellow reaches it, and it is still present. It starts past
    147 mm on the RS00 fingertip."""
    root, axis = _finger_dir(side), AXIS
    start = 0.147
    yellow = _read(root / f"{stem}__yellow.STL")
    assert yellow.mean(axis=1)[:, axis].max() < start
    black = _read(root / f"{stem}__black.STL")
    assert (black.mean(axis=1)[:, axis] > start).sum() > 50


@pytest.mark.parametrize("side, stem", FINGER_MESHES)
def test_shipped_pad_plane_has_no_yellow(side, stem):
    """The fingertip's inner pad plane (x > 100 mm, facing inwards, |n_y| > 0.99)
    carries no yellow on any finger: gel on the follower, black rubber on the
    leader. Inwards is away from the silkscreen, which sits on the outer face."""
    root, axis = _finger_dir(side), AXIS
    yellow = _read(root / f"{stem}__yellow.STL")
    inwards = -np.sign(_read(root / f"{stem}_silkscreen.STL").reshape(-1, 3)[:, 1].mean())
    normals = np.cross(yellow[:, 1] - yellow[:, 0], yellow[:, 2] - yellow[:, 0])
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    centres = yellow.mean(axis=1)
    on_pad_plane = (
        (centres[:, axis] > 0.1)  # the fingertip, not the leader's sync button
        & (normals[:, 1] * inwards > 0.99)
        & (centres[:, 1] * inwards > 0.005)
    )
    assert not on_pad_plane.any(), yellow.mean(axis=1)[on_pad_plane] * 1e3


@pytest.mark.parametrize("side, stem", FINGER_MESHES)
def test_silkscreen_sits_on_the_cap_outer_facet(side, stem):
    """The "XENSE" print lies just outside the cap's large outer facet (0.02 to
    0.07 mm off it), within the facet, on the side away from the gel pad, and
    in the band next to the connector edge (112.3-118.9 mm along the finger)."""
    root, axis = _finger_dir(side), AXIS
    records = _read(root / f"{stem}_silkscreen.STL")
    print_ = records.reshape(-1, 3)
    yellow = _read(root / f"{stem}__yellow.STL")

    def unit_normals(t):
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        return n / np.linalg.norm(n, axis=1, keepdims=True), np.linalg.norm(n, axis=1) / 2

    # The print's flat faces (top and bottom, +-n) give its plane; the yellow
    # faces parallel to it are the facet, and their winding gives the outward n.
    print_normals, print_area = unit_normals(records)
    keys, inverse = np.unique(np.round(print_normals, 3), axis=0, return_inverse=True)
    direction = keys[np.argmax(np.bincount(inverse.ravel(), weights=print_area))]
    top = print_normals @ direction > 0.99
    direction = np.average(print_normals[top], axis=0, weights=print_area[top])
    direction /= np.linalg.norm(direction)
    yellow_normals, _ = unit_normals(yellow)
    # Exactly parallel: the cap's tapered faces next to the facet are 2 deg off.
    parallel = np.abs(yellow_normals @ direction) > 0.99999
    # Of the parallel yellow planes, the facet is the one the print sits on.
    offsets = yellow[parallel][:, 0] @ direction
    nearest = np.abs(offsets - np.median(print_ @ direction)) < 0.2e-3
    facet = yellow[parallel][nearest]
    assert len(facet)
    normal = yellow_normals[parallel][nearest][0]
    height = (print_ - facet[0, 0]) @ normal
    assert height.min() > 0.015e-3 and height.max() < 0.075e-3
    # Inside the facet: every print vertex projects onto one of its triangles.
    projected = print_ - np.outer(height, normal)
    a, b, c = facet[:, 0], facet[:, 1], facet[:, 2]
    inside = np.zeros(len(projected), dtype=bool)
    for i in range(len(facet)):
        v0, v1 = b[i] - a[i], c[i] - a[i]
        w = projected - a[i]
        d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1
        d20, d21 = w @ v0, w @ v1
        denom = d00 * d11 - d01 * d01
        s = (d11 * d20 - d01 * d21) / denom
        t = (d00 * d21 - d01 * d20) / denom
        inside |= (s >= -1e-6) & (t >= -1e-6) & (s + t <= 1 + 1e-6)
    assert inside.all()
    assert 0.1123 < print_[:, axis].min() and print_[:, axis].max() < 0.1189
    # Outer side: the facet faces away from the cap's centre (and so from the pad).
    cap_centre = yellow[yellow.mean(axis=1)[:, axis] > 0.1].reshape(-1, 3).mean(axis=0)
    assert normal @ (print_.mean(axis=0) - cap_centre) > 0


@pytest.mark.parametrize("side, stem", FINGER_MESHES)
def test_silkscreen_ships_in_every_format(side, stem):
    """URDF, MJCF and USD all carry the print visual, in black."""
    name = f"{stem}_silkscreen"
    urdf, mjcf, usd = (f(side=side) for f in (get_urdf_path, slave.get_mjcf_path, get_usd_path))
    visuals = [
        v for v in ET.parse(urdf).getroot().iter("visual")
        if v.find("geometry/mesh").get("filename").endswith(f"{name}.STL")
    ]
    assert len(visuals) == 1
    assert visuals[0].find("material").get("name").endswith("black")
    assert name in mjcf.read_text()
    assert f"{name}.usdc" in usd.read_text()


@pytest.mark.parametrize("side", SIDES)
def test_shipped_slave_light_window_is_translucent(side):
    """The status-LED window on the slave body ships as the light material: one
    compact patch on the camera side of the shell, about 6.5 x 13.5 mm."""
    light = _read(ASSET_ROOT / "meshes" / side / "body_link__light.STL").reshape(-1, 3)
    extent = np.ptp(light, axis=0)
    assert extent.max() < 0.015 and light[:, 0].max() < -0.04
    root = ET.parse(get_urdf_path(side=side)).getroot()
    rgba = np.fromstring(root.find("material[@name='taccap_light']/color").get("rgba"), sep=" ")
    assert 0 < rgba[3] < 1


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("stem", ["left_link", "right_link"])
def test_shipped_slave_fingertip_has_no_grey(side, stem):
    """The fingertip TPU solid ships only yellow cap, dark gel and black rubber."""
    tips = _solid_materials(ASSET_ROOT / "meshes" / side, stem, 7258)
    assert len(tips) == 1
    assert set(tips[0]) == {"yellow", "gel", "black"}, tips[0]


@pytest.mark.parametrize("side", SIDES)
def test_shipped_slave_fingers_match_each_other(side):
    """Both fingers of a slave ship the same materials on their common solids."""
    def table(stem):
        return sorted(
            (faces, tuple(sorted(m)))
            for faces in (296, 1136, 7258)
            for m in _solid_materials(ASSET_ROOT / "meshes" / side, stem, faces)
        )
    assert table("left_link") == table("right_link")


@pytest.mark.parametrize("side", SIDES)
def test_shipped_slave_camera_window_matches_the_hardware(side):
    """RS00 camera module: glass plus black barrel only. Body yellow is the
    collar ring around the window (r <= 14 mm about the camera axis) and nothing else."""
    directory = ASSET_ROOT / "meshes" / side
    assert {p.stem.split("__")[1] for p in directory.glob("camera_link__*.STL")} == {"lens", "black"}
    model = json.loads(slave.get_config_path(side=side).read_text())
    axis = np.array(model["urdf_frames"]["camera"]["base_to_camera_xyz_m"])
    yellow = _read(directory / "body_link__yellow.STL").mean(axis=1)
    radius = np.hypot(yellow[:, 0] - axis[0], yellow[:, 1] - axis[1])
    assert len(yellow) and radius.max() < 0.014 and radius.min() > 0.008
    # The lens sits on the same axis, inside the collar.
    lens = _read(directory / "camera_link__lens.STL").reshape(-1, 3)
    np.testing.assert_allclose(lens[:, :2].mean(axis=0), axis[:2], atol=2e-4)
