"""RS00 slave (arm-mounted, follower) gripper assets, one model per arm side.

The RS00 slaves for the left and right arm are distinct CAD models, so every
path takes ``side``. The files ship in the ROS package
``taccap_slave_rs00_description``; in a pip install they live under
``taccap_description/share/slave_rs00``. The EL05 slave is
:mod:`taccap_description.slave`.
"""

from taccap_description.share.slave_rs00 import ASSET_ROOT

__all__ = ["ASSET_ROOT", "SIDES", "get_urdf_path", "get_xacro_path", "get_mjcf_path", "get_usd_path", "get_config_path"]

SIDES = ("left", "right")


def _stem(side, with_mount):
    if side not in SIDES:
        raise ValueError("RS00 slave side must be 'left' or 'right'")
    return f"taccap_g1_slave_rs00_{side}" + ("_with_mount" if with_mount else "")


def get_urdf_path(*, side, with_mount=False):
    """Portable URDF of the left or right RS00 slave, optionally with the adapter."""
    return ASSET_ROOT / "urdf" / f"{_stem(side, with_mount)}.urdf"


def get_xacro_path():
    """Prefixable macro ``taccap_g1_slave_rs00`` for both sides; pass ``side`` to it."""
    return ASSET_ROOT / "urdf" / "taccap_g1_slave_rs00_macro.xacro"


def get_mjcf_path(*, side, with_mount=False):
    """MJCF model with the finger actuator and mimic equality."""
    return ASSET_ROOT / "mjcf" / f"{_stem(side, with_mount)}.xml"


def get_usd_path(*, side, with_mount=False):
    """Fixed-base USD with a PhysX mimic-joint constraint."""
    return ASSET_ROOT / "usd" / f"{_stem(side, with_mount)}.usda"


def get_config_path(*, side):
    """Model metadata: frames, motor, parameter notes, USD conversion settings."""
    _stem(side, False)
    return ASSET_ROOT / "config" / side / "model.json"
