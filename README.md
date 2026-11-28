# MPlib2: a Lightweight Motion Planning Library

<p align="center">
  <img src="https://raw.githubusercontent.com/dd114/MPlib2/main/docs/demo.gif">
</p>

[![PyPI](https://img.shields.io/pypi/v/mplib2)](https://pypi.org/project/mplib2/)
[![CI](https://github.com/dd114/MPlib2/actions/workflows/ci.yml/badge.svg)](https://github.com/dd114/MPlib2/actions/workflows/ci.yml)
[![Python](https://img.shields.io/pypi/pyversions/mplib2)](https://pypi.org/project/mplib2/)
[![License](https://img.shields.io/github/license/dd114/MPlib2)](https://github.com/dd114/MPlib2/blob/main/LICENSE)
[![Upstream MPlib](https://img.shields.io/badge/fork%20of-haosulab%2FMPlib-lightgrey)](https://github.com/haosulab/MPlib)

MPlib2 is an actively maintained standalone fork of [MPlib](https://github.com/haosulab/MPlib) — a lightweight Python motion planning library decoupled from ROS. It brings modern dependency compatibility (Python 3.10–3.12, NumPy 2, Pinocchio 3, Boost 1.88+, modern `pybind11`) and stability fixes while remaining a drop-in `import mplib` replacement for existing ManiSkill, SAPIEN, and MPlib codebases.

## MPlib vs MPlib2

| | Upstream `mplib` (`haosulab/MPlib`) | `mplib2` (`dd114/MPlib2`) |
|---|---|---|
| PyPI package / import | `mplib` / `import mplib` | `mplib2` / `import mplib` |
| Python & NumPy | Python >= 3.8, legacy NumPy 1.x wheels | Python >= 3.10, NumPy 1.26 & 2.x |
| C++ dependency stack | Pinocchio 2, older Boost / vendored `pybind11` | Pinocchio 3 (`>=3,<4`), Boost 1.88+, `pybind11 >= 2.13` |
| Prebuilt wheels | `manylinux2014` (`x86_64`) | `manylinux_2_28` (`x86_64`, CPython 3.10–3.12) |
| Notable fixes | — | Read-only `Pose.q`, base-pose `AttachedBody`, OMPL/planner/IK fixes, scaled SAPIEN meshes |

See [CHANGELOG.md](CHANGELOG.md) for the full list of behavior changes and fixes when migrating from upstream `mplib`.

## Installation

### Standard Pip Installation

The PyPI distribution name is `mplib2`, while the Python import module remains `mplib`:

```bash
pip install mplib2
```

**Supported platforms:** Prebuilt wheels are published for Linux `x86_64` (`manylinux_2_28`, Python 3.10–3.12). On other platforms or Python versions, build from source using the instructions below.

> **Note (migrating from upstream `mplib`)**: Because `mplib2` provides the `mplib` Python module as a drop-in replacement, it cannot coexist with upstream `mplib` in the same environment. Uninstall upstream `mplib` first to avoid package shadowing:
> ```bash
> pip uninstall -y mplib && pip install mplib2
> ```

### Building from Source & Editable Installation

#### Prerequisites

Building MPlib2 from source requires Python >= 3.10, a C++17 compiler (`g++` or `clang++`), CMake (>= 3.12), Ninja, `pybind11` (>= 2.13, required for NumPy 2 compatibility), and C++ dependency libraries:
- Eigen3 (>= 3.4.0)
- Pinocchio (>= 3.0, < 4.0)
- FCL / Coal
- OMPL (>= 1.5)
- Boost (>= 1.70: `filesystem`; `system` linked conditionally if present)
- Orocos-KDL
- URDFDOM
- Assimp

#### Option A: Managed Environment with Pixi (Recommended)

[Pixi](https://pixi.sh/) automatically installs required C++ libraries and Python toolchains (Python >= 3.10, < 3.13):

```bash
# Clone the repository
git clone https://github.com/dd114/MPlib2.git
cd MPlib2

# Install development environment and execute test suite
pixi run pytest tests
```

#### Option B: Editable Installation via Pip (Python 3.10–3.12)

Within an existing Conda or system environment providing the prerequisite C++ libraries:

```bash
# Install runtime Python dependencies
pip install "numpy>=1.26" "toppra>=0.6.3" "transforms3d>=0.3.1"

# Build C++ pybind11 extension in-place and install editable package
pip install -e . --no-build-isolation
```

## Quickstart

> **Note on sample assets:** The snippet below uses the Franka Panda URDF, SRDF, and meshes under `data/panda/` in this repository (not bundled in the PyPI wheel). Run it from a cloned copy of the repository, or replace `urdf` and `srdf` with your own robot files.

```python
import numpy as np
import mplib

# Initialize planner for Franka Emika Panda arm
planner = mplib.Planner(
    urdf="data/panda/panda.urdf",
    srdf="data/panda/panda.srdf",
    move_group="panda_hand",
)

# Set initial joint configuration (7 arm joints + 2 gripper fingers)
start_qpos = np.array([0.0, 0.2, 0.0, -2.6, 0.0, 2.9, 0.8, 0.02, 0.02])
planner.robot.set_qpos(start_qpos, full=True)

# Forward Kinematics: compute end-effector pose
planner.pinocchio_model.compute_forward_kinematics(start_qpos)
ee_idx = planner.link_name_2_idx["panda_hand"]
target_pose = planner.pinocchio_model.get_link_pose(ee_idx)

# Inverse Kinematics: solve for joint angles matching target pose
status, ik_qpos = planner.IK(target_pose, start_qpos, return_closest=True)
if status == "Success":
    print("IK Solution found:", ik_qpos[:7])

# Motion Planning: plan collision-free trajectory to target pose
target_pose.p[0] += 0.1  # Translate 10 cm in X
result = planner.plan_pose(target_pose, start_qpos)

if result["status"] == "Success":
    print(f"Planned trajectory duration: {result['duration']:.2f} s")
    print(f"Waypoints: {len(result['position'])}")
```

## Documentation, Contributing & Attribution

- **Changelog & migration notes:** [CHANGELOG.md](CHANGELOG.md)
- **Contributing guide:** [CONTRIBUTING.md](CONTRIBUTING.md)
- **Upstream API reference and tutorials** (applicable to the `mplib` Python API): [motion-planning-lib.readthedocs.io](https://motion-planning-lib.readthedocs.io/latest/tutorials/getting_started.html)
- **Attribution & Citing:** MPlib was originally created by Hao Su's Lab, UC San Diego ([haosulab/MPlib](https://github.com/haosulab/MPlib)); MPlib2 is maintained at [dd114/MPlib2](https://github.com/dd114/MPlib2) under the MIT License. If you use this software in research, please cite the original MPlib authors (see [CITATION.cff](CITATION.cff)) and optionally mention the MPlib2 fork.
