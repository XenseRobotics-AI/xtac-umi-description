"""Show a TacCap master gripper in RViz with an interactive joint slider.

taccap_g1_master_left.urdf.xacro and taccap_g1_master_right.urdf.xacro define macros rather than robots, so this
launch expands the hand-written display_{side}.urdf.xacro wrappers, whose
mesh_root defaults to package://taccap_master_description. These are
visual/kinematic models: they carry no mass, inertia or collision data.
"""

import os
import xml.etree.ElementTree as ET

import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def one_visual_per_link(urdf):
    """Move every visual after a link's first onto its own fixed child link.

    RViz2's RobotModel colours all visuals of a link with the first visual's
    material, so the per-material mesh parts would show in a single colour.
    Only this display copy is changed; the shipped models are not.
    """
    root = ET.fromstring(urdf)
    for link in list(root.findall("link")):
        for index, visual in enumerate(link.findall("visual")[1:], start=1):
            link.remove(visual)
            name = f"{link.get('name')}__visual{index}"
            ET.SubElement(root, "link", name=name).append(visual)
            joint = ET.SubElement(root, "joint", name=f"{name}_joint", type="fixed")
            ET.SubElement(joint, "parent", link=link.get("name"))
            ET.SubElement(joint, "child", link=name)
    return ET.tostring(root, encoding="unicode")


def launch_setup(context):
    share = get_package_share_directory("taccap_master_description")
    side = LaunchConfiguration("side").perform(context)
    prefix = LaunchConfiguration("prefix").perform(context)
    use_sim_time = LaunchConfiguration("use_sim_time")

    xacro_file = os.path.join(share, "urdf", f"display_{side}.urdf.xacro")
    mappings = {"prefix": prefix} if prefix else {}
    robot_description = one_visual_per_link(
        xacro.process_file(xacro_file, mappings=mappings).toxml()
    )

    return [
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            name="robot_state_publisher",
            output="screen",
            parameters=[
                {"use_sim_time": use_sim_time, "robot_description": robot_description}
            ],
        ),
        Node(
            package="joint_state_publisher_gui",
            executable="joint_state_publisher_gui",
            name="joint_state_publisher_gui",
        ),
        Node(
            package="rviz2",
            executable="rviz2",
            name="rviz2",
            output="screen",
            arguments=["-d", os.path.join(share, "rviz", f"{side}.rviz")],
        ),
    ]


def generate_launch_description():
    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "side",
                default_value="left",
                choices=["left", "right"],
                description="Which master gripper to display",
            ),
            DeclareLaunchArgument(
                "prefix",
                default_value="",
                description="Prefix applied to links, joints and materials",
            ),
            DeclareLaunchArgument("use_sim_time", default_value="false"),
            OpaqueFunction(function=launch_setup),
        ]
    )
