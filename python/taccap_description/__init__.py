"""Resource paths for the XTac-UMI G1 (TacCap) gripper descriptions.

Importing this package needs no robotics framework.

    from taccap_description import slave, slave_rs00, master
    slave.get_urdf_path(with_mount=True)                   # EL05 slave
    slave_rs00.get_urdf_path(side="left", with_mount=True)  # RS00 slave, per arm side
    master.get_urdf_path(side="left")
"""

from taccap_description import master, slave, slave_rs00

__version__ = "0.4.0"
__all__ = ["master", "slave", "slave_rs00", "__version__"]
