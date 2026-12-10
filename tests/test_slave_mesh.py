"""The imported CAD-derived geometry and measured physics remain traceable."""

import hashlib
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from taccap_description import slave
ASSET_ROOT = slave.ASSET_ROOT
get_urdf_path = slave.get_urdf_path

REPOSITORY = Path(__file__).resolve().parents[1]
VENDOR = REPOSITORY / "vendor/taccap_slave"


def test_snapshot_and_shipped_meshes_match_upstream_lock():
    lock = json.loads((VENDOR / "upstream.json").read_text())
    assert json.loads((ASSET_ROOT / "config/upstream.json").read_text()) == lock
    actual = {
        str(p.relative_to(VENDOR / "source")): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (VENDOR / "source").rglob("*") if p.is_file()
    }
    assert actual == lock["files_sha256"]
    assert lock["version"] == "slave-v2026.10.23"
    # Public package: the lock names the model release only, not where it is authored.
    assert not {"repository", "path", "revision"} & set(lock)
    for relative, digest in actual.items():
        if relative.startswith("meshes/"):
            assert hashlib.sha256((ASSET_ROOT / relative).read_bytes()).hexdigest() == digest
    subprocess.run([sys.executable, str(REPOSITORY / "scripts/import_slave.py"), "--check"], check=True)


@pytest.mark.parametrize("with_mount", [False, True])
def test_six_part_model_mass_and_camera_com(with_mount):
    root = ET.parse(get_urdf_path(with_mount=with_mount)).getroot()
    masses = {link.get("name"): float(link.find("inertial/mass").get("value"))
              for link in root.findall("link") if link.find("inertial") is not None}
    expected = {"taccap_base_link": .153, "taccap_motor_link": .299,
                "taccap_left_finger_link": .140, "taccap_right_finger_link": .140,
                "taccap_camera_body_link": .018}
    if with_mount:
        expected["taccap_mount_link"] = .035
    assert masses == expected
    assert sum(masses.values()) == pytest.approx(.785 if with_mount else .750)
    camera = root.find("link[@name='taccap_camera_body_link']")
    com = [float(v) for v in camera.find("inertial/origin").get("xyz").split()]
    assert com == pytest.approx([-.02305604, .00009135, .06677412], abs=1e-14)
    for name in ("taccap_eef_link", "taccap_camera_link", "taccap_camera_optical_link"):
        assert not list(root.find(f"link[@name='{name}']"))
    base = root.find("link[@name='taccap_base_link']")
    # Visuals are the body's per-material parts; collision keeps the imported mesh.
    visuals = [v.find("geometry/mesh").get("filename") for v in base.findall("visual")]
    assert visuals and all(name.startswith("../meshes/body_link__") for name in visuals)
    assert base.find("collision/geometry/mesh").get("filename") == "../meshes/collision/body_link.stl"
    assert len(root.findall("joint[@name='taccap_mount_joint']")) == int(with_mount)


@pytest.mark.parametrize("vendor", ["taccap_slave", "taccap_slave_rs00"])
def test_vendored_urdfs_carry_no_authoring_comments(vendor):
    """Snapshot URDFs ship model data only; authoring comments are stripped on import."""
    urdfs = sorted((Path(__file__).resolve().parents[1] / "vendor" / vendor / "source" / "urdf").glob("*.urdf"))
    assert urdfs
    for path in urdfs:
        assert "<!--" not in path.read_text(), path.name
