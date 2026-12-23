"""Render the public MJCF and USD grippers for the README galleries."""

import argparse
import math
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image
from pxr import Gf, Usd, UsdGeom, UsdPhysics, UsdShade

from taccap_description import master, slave, slave_rs00
from taccap_description.mujoco_preview import set_opening


OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "readme"
WIDTH, HEIGHT = 360, 310
FPS = 10


def studio(spec):
    spec.add_texture(
        type=mujoco.mjtTexture.mjTEXTURE_SKYBOX,
        builtin=mujoco.mjtBuiltin.mjBUILTIN_GRADIENT,
        rgb1=[0.52, 0.60, 0.69],
        rgb2=[0.21, 0.27, 0.35],
        width=128,
        height=128,
    )
    spec.visual.headlight.ambient = [0.40, 0.40, 0.42]
    spec.visual.headlight.diffuse = [0.55, 0.55, 0.55]
    spec.visual.headlight.specular = [0.24, 0.24, 0.24]
    return spec.compile()


def loadMjcf(path, isMaster):
    model = studio(mujoco.MjSpec.from_file(str(path)))
    if isMaster:
        return model, lambda data, opening: set_opening(model, data, opening)

    fingers = [model.joint(f"taccap_{side}_finger_joint") for side in ("left", "right")]

    def pose(data, opening):
        for finger in fingers:
            data.qpos[finger.qposadr[0]] = opening * max(finger.range, key=abs)
        mujoco.mj_forward(model, data)

    return model, pose


def jointFrame(position, rotation):
    return Gf.Matrix4d().SetRotate(Gf.Quatd(rotation)).SetTranslateOnly(Gf.Vec3d(position))


def usdFingerMotion(stage):
    """Read the two slave hinges to pose the USD visuals in joint space."""
    cache = UsdGeom.XformCache()
    hinges = {}
    axes = {"X": Gf.Vec3d.XAxis(), "Y": Gf.Vec3d.YAxis(), "Z": Gf.Vec3d.ZAxis()}
    for prim in stage.Traverse():
        if not prim.IsA(UsdPhysics.RevoluteJoint):
            continue
        joint = UsdPhysics.RevoluteJoint(prim)
        (parent,) = joint.GetBody0Rel().GetTargets()
        (child,) = joint.GetBody1Rel().GetTargets()
        parentPose = cache.GetLocalToWorldTransform(stage.GetPrimAtPath(parent))
        parentFrame = jointFrame(joint.GetLocalPos0Attr().Get(), joint.GetLocalRot0Attr().Get())
        childFrame = jointFrame(joint.GetLocalPos1Attr().Get(), joint.GetLocalRot1Attr().Get())
        limits = (joint.GetLowerLimitAttr().Get(), joint.GetUpperLimitAttr().Get())
        hinges[child] = (
            childFrame.GetInverse(),
            axes[joint.GetAxisAttr().Get()],
            max(limits, key=abs),
            parentFrame * parentPose,
        )
    if len(hinges) != 2:
        raise ValueError("Expected two USD slave finger hinges")
    return hinges


def loadUsd(path, isMaster):
    # MuJoCo draws both galleries under the same lighting. This render-only
    # scene takes its USD geometry, colours, and poses directly from OpenUSD.
    stage = Usd.Stage.Open(str(path))
    spec = mujoco.MjSpec()
    spec.compiler.inertiafromgeom = mujoco.mjtInertiaFromGeom.mjINERTIAFROMGEOM_FALSE
    meshes = []
    for prim in stage.Traverse():
        if not prim.IsA(UsdGeom.Mesh):
            continue
        mesh = UsdGeom.Mesh(prim)
        if (
            mesh.ComputePurpose() == UsdGeom.Tokens.guide
            or mesh.ComputeVisibility() == UsdGeom.Tokens.invisible
        ):
            continue
        if not np.all(np.asarray(mesh.GetFaceVertexCountsAttr().Get()) == 3):
            raise ValueError(f"Expected a triangular USD mesh at {prim.GetPath()}")
        points = np.asarray(mesh.GetPointsAttr().Get())
        faces = np.asarray(mesh.GetFaceVertexIndicesAttr().Get()).reshape(-1, 3)
        if mesh.GetOrientationAttr().Get() == UsdGeom.Tokens.leftHanded:
            faces = faces[:, ::-1]
        name = f"mesh-{len(meshes)}"
        spec.add_mesh(name=name, uservert=points.ravel(), userface=faces.ravel())
        material, _ = UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial()
        shader, _, _ = material.ComputeSurfaceSource()
        color = shader.GetInput("diffuseColor").Get()
        opacity = shader.GetInput("opacity").Get()
        spec.worldbody.add_body(name=name, mocap=True).add_geom(
            type=mujoco.mjtGeom.mjGEOM_MESH, meshname=name, rgba=[*color, opacity],
            group=1, contype=0, conaffinity=0, mass=0,
        )
        meshes.append((name, prim))

    model = studio(spec)
    bindings = [(model.body(name).mocapid[0], prim.GetPath()) for name, prim in meshes]
    hinges = {} if isMaster else usdFingerMotion(stage)

    def pose(data, opening):
        # The opening half of the authored master clip spans start to midpoint.
        time = Usd.TimeCode.Default()
        if isMaster:
            start, end = stage.GetStartTimeCode(), stage.GetEndTimeCode()
            time = Usd.TimeCode(start + (end - start) * opening / 2)
        cache = UsdGeom.XformCache(time)
        for mocap, path in bindings:
            prim = stage.GetPrimAtPath(path)
            transform = cache.GetLocalToWorldTransform(prim)
            parent = prim.GetParent()
            hinge = hinges.get(parent.GetPath())
            if hinge is not None:
                inverseChildFrame, axis, limit, jointToWorld = hinge
                rotation = Gf.Matrix4d().SetRotate(Gf.Rotation(axis, limit * opening))
                meshToParent = transform * cache.GetLocalToWorldTransform(parent).GetInverse()
                transform = meshToParent * inverseChildFrame * rotation * jointToWorld
            data.mocap_pos[mocap] = transform.ExtractTranslation()
            quat = transform.ExtractRotationQuat()
            data.mocap_quat[mocap] = [quat.GetReal(), *quat.GetImaginary()]
        mujoco.mj_forward(model, data)

    return model, pose


def render(path, load, isMaster):
    print(f"Rendering {path.name}", flush=True)
    model, pose = load(path, isMaster)
    data = mujoco.MjData(model)
    camera = mujoco.MjvCamera()
    camera.lookat[:] = [0.012, 0, 0.093 if isMaster else 0.109]
    camera.distance = 0.34 if isMaster else 0.35
    camera.elevation = -11
    options = mujoco.MjvOption()
    options.geomgroup[:] = 0
    options.geomgroup[1] = 1
    options.sitegroup[:] = 0

    frames = []
    with mujoco.Renderer(model, height=HEIGHT, width=WIDTH) as renderer:
        for index in range(6 * FPS):
            seconds = index / FPS
            # Hold the front and back views for finger travel, then turn while closed.
            camera.azimuth = 335 + np.interp(
                seconds, [0, 1, 2.5, 3.5, 5, 6], [0, 0, 180, 180, 360, 360]
            )
            phase = np.interp(
                seconds, [0, 1, 2.5, 3.5, 5, 6], [0.5, 1, 1, 2, 2, 2.5]
            )
            pose(data, math.sin(math.pi * phase) ** 2)
            renderer.update_scene(data, camera=camera, scene_option=options)
            frames.append(Image.fromarray(renderer.render()))
    return frames


def saveGif(path, frames):
    samples = frames[::FPS // 2]
    strip = Image.new("RGB", (WIDTH, HEIGHT * len(samples)))
    for index, frame in enumerate(samples):
        strip.paste(frame, (0, HEIGHT * index))
    palette = strip.quantize()
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    indexed[0].save(
        path, save_all=True, append_images=indexed[1:],
        duration=1000 // FPS, loop=0, optimize=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--format", choices=("mjcf", "usd"), help="Render only this format")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    variants = [
        (f"master-{side}", master.get_mjcf_path(side=side), master.get_usd_path(side=side, animated=True))
        for side in master.SIDES
    ] + [
        (
            f"slave-rs00-{side}-with-mount",
            slave_rs00.get_mjcf_path(side=side, with_mount=True),
            slave_rs00.get_usd_path(side=side, with_mount=True),
        )
        for side in slave_rs00.SIDES
    ] + [
        (name, slave.get_mjcf_path(with_mount=withMount), slave.get_usd_path(with_mount=withMount))
        for name, withMount in (("slave-bare", False), ("slave-with-mount", True))
    ]
    for name, mjcf, usd in variants:
        for formatName, path, load in (("mjcf", mjcf, loadMjcf), ("usd", usd, loadUsd)):
            if args.format is not None and args.format != formatName:
                continue
            frames = render(path, load, name.startswith("master-"))
            saveGif(args.output / f"{name}-{formatName}.gif", frames)


if __name__ == "__main__":
    main()
