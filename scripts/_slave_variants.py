"""The slave model variants that generate_models.py and generate_usd.py build.

Two slave packages ship side by side:

- ``taccap_slave_description``: the RobStride EL05 slave, one model, bare or
  with the adapter (``taccap_g1_slave[_with_mount]``).
- ``taccap_slave_rs00_description``: the RS00 slave, a distinct model per arm
  side (``taccap_g1_slave_rs00_<side>[_with_mount]``).
"""

from dataclasses import dataclass
from pathlib import Path

from _appearance import MATERIALS, RS00_MATERIALS

ROOT = Path(__file__).resolve().parents[1]
EL05 = ROOT / "ros" / "taccap_slave_description"
RS00 = ROOT / "ros" / "taccap_slave_rs00_description"
SIDES = ("left", "right")


@dataclass(frozen=True)
class Variant:
    assets: Path
    xacro: str  # standalone Xacro under urdf/
    stem: str  # output file stem and robot name
    side: str | None
    with_mount: bool

    @property
    def mappings(self):
        mappings = {"with_mount": str(self.with_mount).lower(), "mesh_root": "../meshes"}
        if self.side:
            mappings["side"] = self.side
        return mappings


@dataclass(frozen=True)
class Config:
    """A model.json whose ``usd`` and ``mesh_sha256`` blocks one model's variants fill."""

    assets: Path
    path: Path
    bare: Variant
    mounted: Variant
    mesh_dir: str  # meshes/<mesh_dir>, "" for the whole meshes/ tree
    materials: dict


def _pair(assets, xacro, stem, side):
    return tuple(Variant(assets, xacro, stem + ("_with_mount" if m else ""), side, m) for m in (False, True))


def configs():
    el05 = _pair(EL05, "taccap_g1_slave.urdf.xacro", "taccap_g1_slave", None)
    result = [Config(EL05, EL05 / "config" / "model.json", *el05, "", MATERIALS)]
    for side in SIDES:
        pair = _pair(RS00, "taccap_g1_slave_rs00.urdf.xacro", f"taccap_g1_slave_rs00_{side}", side)
        result.append(Config(RS00, RS00 / "config" / side / "model.json", *pair, side, RS00_MATERIALS))
    return result


def variants():
    return [v for c in configs() for v in (c.bare, c.mounted)]
