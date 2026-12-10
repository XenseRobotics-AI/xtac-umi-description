"""Static checks for the ROS 2 display entry points.

No ROS is available here, so these verify what can be verified offline: the
launch files parse, the RViz presets are valid YAML, and every frame and file
they name exists in the model they display. Running `ros2 launch` remains a
manual step on a machine with ROS 2.
"""

import ast
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
import xacro
import yaml
from taccap_description import master, slave, slave_rs00
MASTER_ROOT = master.ASSET_ROOT
SLAVE_ROOT = slave.ASSET_ROOT
RS00_ROOT = slave_rs00.ASSET_ROOT


# launch/ and rviz/ install into the ROS share and ship in the sdist, but are
# excluded from the Python wheel, so they are absent from ASSET_ROOT under a
# non-editable install. Read them from the repository instead, like the
# generator regressions do.
REPOSITORY = Path(__file__).resolve().parents[1]
SLAVE_SOURCE = REPOSITORY / "ros" / "taccap_slave_description"
MASTER_SOURCE = REPOSITORY / "ros" / "taccap_master_description"
RS00_SOURCE = REPOSITORY / "ros" / "taccap_slave_rs00_description"

LAUNCH_FILES = [
    SLAVE_SOURCE / "launch" / "display.launch.py",
    MASTER_SOURCE / "launch" / "display.launch.py",
    RS00_SOURCE / "launch" / "display.launch.py",
]
PRESETS = [
    (SLAVE_SOURCE / "rviz" / "taccap_g1_slave.rviz", "taccap_base_link"),
    (RS00_SOURCE / "rviz" / "taccap_g1_slave_rs00.rviz", "taccap_base_link"),
    (MASTER_SOURCE / "rviz" / "left.rviz", "left_base_link"),
    (MASTER_SOURCE / "rviz" / "right.rviz", "right_base_link"),
]


@pytest.mark.parametrize("path", LAUNCH_FILES, ids=lambda p: p.parents[2].name)
def test_launch_file_parses_and_declares_entry_point(path):
    module = ast.parse(path.read_text())
    functions = {
        node.name for node in module.body if isinstance(node, ast.FunctionDef)
    }
    assert {"launch_setup", "generate_launch_description"} <= functions


@pytest.mark.parametrize("path,frame", PRESETS, ids=lambda value: str(value)[-40:])
def test_rviz_preset_is_valid_and_targets_a_real_frame(path, frame):
    preset = yaml.safe_load(path.read_text())
    manager = preset["Visualization Manager"]
    assert manager["Global Options"]["Fixed Frame"] == frame
    classes = {display["Class"] for display in manager["Displays"]}
    assert "rviz_default_plugins/RobotModel" in classes
    model = next(
        display
        for display in manager["Displays"]
        if display["Class"] == "rviz_default_plugins/RobotModel"
    )
    assert model["Description Topic"]["Value"] == "robot_description"


def links(document):
    return {link.get("name") for link in document.findall("link")}


def test_slave_rviz_frame_exists_in_both_variants():
    _, frame = PRESETS[0]
    for with_mount in ("false", "true"):
        document = ET.fromstring(
            xacro.process_file(
                str(SLAVE_ROOT / "urdf" / "taccap_g1_slave.urdf.xacro"),
                mappings={"with_mount": with_mount},
            ).toxml()
        )
        assert frame in links(document)


@pytest.mark.parametrize("side", ("left", "right"))
def test_master_display_wrapper_is_standalone_and_uses_package_meshes(side):
    document = ET.fromstring(
        xacro.process_file(
            str(MASTER_ROOT / "urdf" / f"display_{side}.urdf.xacro")
        ).toxml()
    )
    assert document.get("name") == f"taccap_master_{side}"
    # The RViz preset for this side fixes on base_link.
    assert f"{side}_base_link" in links(document)
    meshes = {mesh.get("filename") for mesh in document.findall(".//mesh")}
    assert meshes
    for filename in meshes:
        assert filename.startswith(
            f"package://taccap_master_description/meshes/{side}/"
        )


@pytest.mark.parametrize("side", ("left", "right"))
def test_master_display_wrapper_accepts_a_prefix(side):
    document = ET.fromstring(
        xacro.process_file(
            str(MASTER_ROOT / "urdf" / f"display_{side}.urdf.xacro"),
            mappings={"prefix": "arm_"},
        ).toxml()
    )
    assert all(name.startswith("arm_") for name in links(document))


@pytest.mark.parametrize("side", ("left", "right"))
def test_rs00_rviz_frame_exists_and_meshes_use_the_rs00_package(side):
    for with_mount in ("false", "true"):
        document = ET.fromstring(
            xacro.process_file(
                str(RS00_ROOT / "urdf" / "taccap_g1_slave_rs00.urdf.xacro"),
                mappings={"side": side, "with_mount": with_mount},
            ).toxml()
        )
        assert "taccap_base_link" in links(document)
        meshes = {mesh.get("filename") for mesh in document.findall(".//mesh")}
        assert meshes and all(
            m.startswith(f"package://taccap_slave_rs00_description/meshes/{side}/") for m in meshes
        )


def test_rs00_launch_requires_a_side():
    """The RS00 launch file declares side with left/right choices and no default."""
    path = RS00_SOURCE / "launch" / "display.launch.py"
    module = ast.parse(path.read_text())
    declared = {
        node.args[0].value: {k.arg: k.value for k in node.keywords}
        for node in ast.walk(module)
        if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "DeclareLaunchArgument"
    }
    assert "default_value" not in declared["side"]
    assert [c.value for c in declared["side"]["choices"].elts] == ["left", "right"]
    text = path.read_text()
    assert "side:=" in text and '"taccap_slave_rs00_description"' in text


def _launch_helper(path):
    """Source of one_visual_per_link() in a launch file, and the function itself."""
    tree = ast.parse(path.read_text())
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "one_visual_per_link")
    namespace = {"ET": ET}
    exec(compile(ast.Module([node], []), str(path), "exec"), namespace)
    return ast.unparse(node), namespace["one_visual_per_link"]


DISPLAY_MODELS = [
    SLAVE_ROOT / "urdf" / "taccap_g1_slave_with_mount.urdf",
    MASTER_ROOT / "urdf" / "taccap_g1_master_left.urdf",
    *(RS00_ROOT / "urdf" / f"taccap_g1_slave_rs00_{side}_with_mount.urdf" for side in ("left", "right")),
]


def test_launch_files_share_the_rviz_visual_split():
    assert len({_launch_helper(path)[0] for path in LAUNCH_FILES}) == 1


@pytest.mark.parametrize("path", DISPLAY_MODELS, ids=lambda p: p.stem)
def test_rviz_visual_split_keeps_every_visual_one_per_link(path):
    """RViz2 colours a link's visuals with its first material; the launch gives each its own link."""
    split = _launch_helper(LAUNCH_FILES[0])[1]
    before = ET.parse(path).getroot()
    after = ET.fromstring(split(ET.tostring(before, encoding="unicode")))
    assert all(len(link.findall("visual")) <= 1 for link in after.findall("link"))
    canon = lambda root: sorted(ET.tostring(v) for v in root.iter("visual"))
    assert canon(after) == canon(before)
    # Original links and joints are untouched; each added link hangs, unoffset, on its owner.
    names = {link.get("name") for link in before.findall("link")}
    assert names <= {link.get("name") for link in after.findall("link")}
    for joint in after.findall("joint"):
        child = joint.find("child").get("link")
        if child in names:
            continue
        owner = joint.find("parent").get("link")
        assert joint.get("type") == "fixed" and joint.find("origin") is None
        assert child.startswith(owner + "__visual") and owner in names
    assert len(after.findall("link")) - len(names) == sum(
        max(len(link.findall("visual")) - 1, 0) for link in before.findall("link")
    )
