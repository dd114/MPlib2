#!/usr/bin/env python3
"""Zero-clone Franka Panda obstacle-avoidance demo using MPlib2 + MuJoCo.

Install dependencies:
    pip install mplib2 robot_descriptions mujoco imageio

Run headless (writes an animated GIF):
    python examples/mujoco_panda_planning.py --output panda_plan.gif

Run with the interactive MuJoCo viewer (requires a desktop display):
    python examples/mujoco_panda_planning.py --viewer
"""

from __future__ import annotations

import argparse
import ctypes.util
import os
import sys
from pathlib import Path

import numpy as np

import mplib
from mplib.collision_detection import fcl


def configure_headless_gl() -> None:
    """Choose a headless OpenGL backend on Linux before importing MuJoCo."""
    if sys.platform != "linux" or "MUJOCO_GL" in os.environ:
        return
    if os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
        return
    if os.path.exists("/dev/nvidia0"):
        os.environ["MUJOCO_GL"] = "egl"
    elif ctypes.util.find_library("OSMesa"):
        os.environ["MUJOCO_GL"] = "osmesa"
    else:
        os.environ["MUJOCO_GL"] = "egl"


def build_planner(
    obs_pos: np.ndarray,
    obs_size: np.ndarray,
) -> mplib.Planner:
    """Load Franka Panda from robot_descriptions and register a box obstacle."""
    from robot_descriptions import panda_description

    # MPlib's FCLModel joins mesh paths relative to the URDF directory, so
    # replace `package://` with a relative prefix rather than an absolute path.
    rel_prefix = (
        os.path.relpath(
            Path(panda_description.REPOSITORY_PATH).parent,
            Path(panda_description.URDF_PATH).parent,
        )
        + "/"
    )

    obstacle = fcl.FCLObject(
        "wall",
        mplib.Pose(obs_pos),
        [fcl.CollisionObject(fcl.Box(obs_size))],
        [mplib.Pose()],
    )

    return mplib.Planner(
        urdf=panda_description.URDF_PATH,
        srdf=panda_description.SRDF_PATH,
        move_group="panda_hand",
        new_package_keyword=rel_prefix,
        objects=[obstacle],
    )


def plan_around_obstacle(
    planner: mplib.Planner,
    pose_left: mplib.Pose,
    pose_right: mplib.Pose,
    time_step: float = 1 / 30,
) -> tuple[np.ndarray, float]:
    """Plan a two-leg collision-free trajectory around the wall obstacle."""
    q_init = np.array([0.0, -0.785, 0.0, -2.356, 0.0, 1.571, 0.785, 0.04, 0.04])

    leg1 = planner.plan_pose(pose_left, q_init, time_step=time_step)
    if leg1["status"] != "Success":
        raise RuntimeError(f"Leg 1 planning failed: {leg1['status']}")

    q_left = planner.pad_move_group_qpos(leg1["position"][-1])
    leg2 = planner.plan_pose(pose_right, q_left, time_step=time_step)
    if leg2["status"] != "Success":
        raise RuntimeError(f"Leg 2 planning failed: {leg2['status']}")

    trajectory = np.vstack([leg1["position"], leg2["position"]])
    duration = float(leg1["duration"] + leg2["duration"])

    collisions = sum(
        len(planner.check_for_self_collision(q))
        + len(planner.check_for_env_collision(q))
        for q in trajectory
    )
    if collisions != 0:
        raise RuntimeError(f"Expected 0 collisions, found {collisions}")

    return trajectory, duration


def build_mujoco_scene(
    urdf_path: Path,
    obs_pos: np.ndarray,
    obs_size: np.ndarray,
    pose_left: mplib.Pose,
    pose_right: mplib.Pose,
):
    """Build a MuJoCo model directly from MPlib's resolved URDF."""
    import mujoco

    spec = mujoco.MjSpec.from_file(str(urdf_path))
    spec.visual.headlight.diffuse = [0.6, 0.6, 0.6]
    spec.visual.headlight.ambient = [0.35, 0.35, 0.35]
    for geom in spec.geoms:
        geom.rgba = [0.88, 0.90, 0.92, 1.0]

    spec.worldbody.add_light(
        pos=[0.0, 0.0, 2.5],
        dir=[0.0, 0.0, -1.0],
        diffuse=[0.8, 0.8, 0.8],
    )
    spec.worldbody.add_geom(
        name="floor",
        type=mujoco.mjtGeom.mjGEOM_PLANE,
        size=[0.0, 0.0, 0.05],
        rgba=[0.88, 0.88, 0.88, 1.0],
    )
    spec.worldbody.add_geom(
        name="wall",
        type=mujoco.mjtGeom.mjGEOM_BOX,
        pos=obs_pos,
        size=obs_size / 2.0,  # MuJoCo boxes use half-extents
        rgba=[0.85, 0.22, 0.22, 1.0],
    )
    for name, pos, rgba in (
        ("waypoint_a", pose_left.p, [0.2, 0.55, 0.9, 0.85]),
        ("waypoint_b", pose_right.p, [0.2, 0.78, 0.35, 0.85]),
    ):
        spec.worldbody.add_geom(
            name=name,
            type=mujoco.mjtGeom.mjGEOM_SPHERE,
            pos=pos,
            size=[0.03],
            rgba=rgba,
            contype=0,
            conaffinity=0,
        )

    return spec.compile()


def render_gif(model, trajectory: np.ndarray, output_path: Path, fps: int = 15) -> None:
    """Render the planned trajectory to an animated GIF using MuJoCo."""
    import imageio.v2 as imageio
    import mujoco

    data = mujoco.MjData(model)
    cam = mujoco.MjvCamera()
    cam.lookat[:] = [0.28, 0.0, 0.32]
    cam.distance = 1.55
    cam.azimuth = 135.0
    cam.elevation = -24.0

    stride = max(1, round(30 / fps))
    frames = []
    with mujoco.Renderer(model, height=360, width=480) as renderer:
        for q in trajectory[::stride]:
            data.qpos[: len(q)] = q
            data.qpos[len(q) :] = 0.04
            mujoco.mj_forward(model, data)
            renderer.update_scene(data, camera=cam)
            frames.append(renderer.render())

    output_path.parent.mkdir(parents=True, exist_ok=True)
    imageio.mimsave(output_path, frames, fps=fps, loop=0)
    print(f"Saved {len(frames)} frames to {output_path}")


def launch_viewer(model, trajectory: np.ndarray, time_step: float = 1 / 30) -> None:
    """Play back the planned trajectory in MuJoCo's interactive viewer."""
    import time

    import mujoco
    import mujoco.viewer

    data = mujoco.MjData(model)
    with mujoco.viewer.launch_passive(model, data) as viewer:
        while viewer.is_running():
            for q in trajectory:
                if not viewer.is_running():
                    break
                data.qpos[: len(q)] = q
                data.qpos[len(q) :] = 0.04
                mujoco.mj_forward(model, data)
                viewer.sync()
                time.sleep(time_step)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Franka Panda obstacle-avoidance demo with MPlib2 and MuJoCo."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("panda_plan.gif"),
        help="Path to save the rendered GIF (default: panda_plan.gif).",
    )
    parser.add_argument(
        "--viewer",
        action="store_true",
        help="Open the interactive MuJoCo viewer instead of saving a GIF.",
    )
    parser.add_argument(
        "--no-render",
        action="store_true",
        help="Run planning and collision verification without MuJoCo rendering.",
    )
    args = parser.parse_args()

    obs_pos = np.array([0.45, 0.0, 0.25])
    obs_size = np.array([0.08, 0.06, 0.50])  # full side lengths (x, y, z)
    pose_left = mplib.Pose([0.45, 0.30, 0.25], [0, 1, 0, 0])
    pose_right = mplib.Pose([0.45, -0.30, 0.25], [0, 1, 0, 0])

    planner = build_planner(obs_pos, obs_size)
    trajectory, duration = plan_around_obstacle(planner, pose_left, pose_right)
    print(
        f"Planned {len(trajectory)} collision-free waypoints "
        f"(duration: {duration:.2f} s, 0 collisions)"
    )

    if args.no_render:
        return

    if not args.viewer:
        configure_headless_gl()

    model = build_mujoco_scene(
        Path(planner.urdf), obs_pos, obs_size, pose_left, pose_right
    )
    if args.viewer:
        launch_viewer(model, trajectory)
    else:
        render_gif(model, trajectory, args.output)


if __name__ == "__main__":
    main()
