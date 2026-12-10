"""The RS00 per-side config files describe the assets actually shipped."""

import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

import mujoco
import numpy as np
import pytest
from taccap_description import slave_rs00 as slave

ROOT = slave.ASSET_ROOT


def document(side):
    return json.loads(slave.get_config_path(side=side).read_text())


@pytest.mark.parametrize("side", slave.SIDES)
def test_usd_block_hashes_match_the_shipped_layers(side):
    shipped = document(side)["usd"]["shipped_layers_sha256"]
    assert shipped
    for relative, digest in shipped.items():
        assert hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() == digest


def test_usd_blocks_together_cover_every_shipped_layer():
    """Each side hashes its own entry layers and meshes; together they cover usd/."""
    left, right = (set(document(s)["usd"]["shipped_layers_sha256"]) for s in slave.SIDES)
    assert not left & right
    on_disk = {str(p.relative_to(ROOT)) for p in (ROOT / "usd").rglob("*") if p.is_file()}
    assert left | right == on_disk


@pytest.mark.parametrize("side", slave.SIDES)
def test_usd_block_entry_points_and_units(side):
    config = document(side)
    block = config["usd"]
    assert config["side"] == side
    assert config["units"] == {"length": "m", "angle": "rad", "mass": "kg"}
    assert block["angular_unit"] == "degree" and block["up_axis"] == "Z"
    assert block["entry_points"] == [
        str(slave.get_usd_path(side=side, with_mount=m).relative_to(ROOT)) for m in (False, True)
    ]


@pytest.mark.parametrize("side", slave.SIDES)
def test_usd_drive_matches_the_mujoco_overlay(side):
    block = document(side)["usd"]
    model = mujoco.MjModel.from_xml_path(str(slave.get_mjcf_path(side=side)))
    index = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, "gripper")
    assert block["drive"]["stiffness_nm_per_degree"] == pytest.approx(model.actuator_gainprm[index][0] * np.pi / 180)
    assert block["drive"]["max_force_nm"] == pytest.approx(model.actuator_forcerange[index][1])
    assert block["articulation"]["driven_joint"] == "taccap_right_finger_joint"
    assert block["articulation"]["mimic_gearing"] == 1.0


@pytest.mark.parametrize("side", slave.SIDES)
def test_metadata_references_all_mesh_layers_and_real_camera_links(side):
    config = document(side)
    declared = {str(p.relative_to(ROOT)) for p in ROOT.glob(config["usd"]["mesh_layers"])}
    assert declared == {str(p.relative_to(ROOT)) for p in (ROOT / "usd/meshes" / side).rglob("*.usdc")}
    for with_mount in (False, True):
        root = ET.parse(slave.get_urdf_path(side=side, with_mount=with_mount)).getroot()
        referenced = {
            "usd/meshes/" + str(Path(m.get("filename")).relative_to("../meshes").with_suffix(".usdc"))
            for m in root.iter("mesh")
        }
        assert referenced <= declared
        for name in config["urdf_frames"]["camera"]["links"]:
            assert root.find(f"link[@name='{name}']") is not None


def test_version_matches_the_python_package():
    import taccap_description

    assert ET.parse(ROOT / "package.xml").findtext("version") == taccap_description.__version__
