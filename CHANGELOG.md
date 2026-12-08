# Changelog

All notable changes to MPlib2 are documented in this file.

## [Unreleased]

## [0.3.2] - 2026-12-08

Documentation, onboarding, and packaging polish release making `mplib2` easy to try without SAPIEN or cloning the repository, and publishing official GitHub Pages documentation.

### Documentation & examples
- **GitHub Pages documentation:** Added Sphinx HTML build and GitHub Pages deployment workflow ([`dd114.github.io/MPlib2`](https://dd114.github.io/MPlib2/)) with Furo theme, copy buttons, OpenGraph metadata, `sitemap.xml`, and a dedicated [Migration & Troubleshooting Guide](https://dd114.github.io/MPlib2/migration_troubleshooting.html) for upgrading from upstream `mplib`.
- **Zero-clone MuJoCo + `robot_descriptions` example:** Added `examples/mujoco_panda_planning.py` and the [MuJoCo Quickstart tutorial](https://dd114.github.io/MPlib2/tutorials/mujoco_quickstart.html) demonstrating Franka Panda obstacle-avoidance planning and headless/interactive MuJoCo rendering without SAPIEN or cloning the repository.
- **1-click Google Colab quickstart:** Added `examples/colab_quickstart.ipynb` and an **Open in Colab** badge so macOS and Windows users can try prebuilt Linux `x86_64` wheels directly in the browser.
- **README & asset polish:** Compressed `docs/demo.gif` from 11.4 MB to 1.8 MB (15 fps, 480×360), replaced the repo-clone Panda snippet in `README.md` with a zero-clone `robot_descriptions` snippet, and switched README links to full URLs for PyPI rendering.

### Packaging & metadata
- Updated `pyproject.toml` description, keywords (including `mujoco`), and project URLs (`Documentation`, `Changelog`, `Issues`, `Upstream`), and updated `CITATION.cff` attribution notes.

## [0.3.1] - 2026-11-29

Maintenance release adding Python 3.13 and 3.14 support, targeted bug fixes, CI/release workflow hardening, and an out-of-the-box README quickstart.

### Bug fixes
- **`Planner.plan_pose`:** Pad move-group-sized `current_qpos` before clipping against full-robot joint limits when `fix_joint_limits=True` (matching `plan_qpos`), preventing NumPy broadcast `ValueError` mismatches.
- **FCL `distance()` with `Plane`/`Halfspace`:** Guard FCL 0.7.0 `GST_LIBCCD` distance queries involving unbounded `Plane` or `Halfspace` geometries with a targeted fallback to `GST_INDEP` across both Python `fcl.distance()` and C++ `FCLModel`/`PlanningWorld` distance methods, fixing a `SIGSEGV` while preserving `GST_LIBCCD` signed-distance behavior for overlapping bounded shapes.
- **Tests & lint config:** Replaced the skipped SAPIEN scaled-mesh stub test with mock-based unit tests directly exercising `SapienPlanningWorld.convert_physx_component` for scaled convex and triangle meshes, and fixed `ruff` `per-file-ignores` paths for `mplib/pymp/planning/ompl.pyi` and `mplib/pymp/kinematics/pinocchio.pyi`.

### Packaging, CI, and documentation
- **Python 3.13 & 3.14:** Added `cp313` and `cp314` `manylinux_2_28` `x86_64` wheels (excluding free-threaded `cp*t-*` builds) and `py313`/`py314` Pixi CI environments.
- **Release & CI hygiene:** Replaced substring prerelease checks in `build_and_publish.yml` with strict PEP 440 tag classification, switched untagged dev versions to PEP 440 `.post0.dev<timestamp>` so dev builds sort above the latest release, expanded wheel smoke tests to cover all built CPython versions (`python:3.10-slim`–`3.14-slim` plus `ubuntu:22.04`), and upgraded GitHub Actions to Node 24 releases.
- **Documentation:** Updated the README Quickstart to a self-contained primitive-geometry 6-DoF arm example that runs immediately after `pip install mplib2` (retaining the Franka Panda repo example below).

## [0.3.0] - 2026-11-28

First release of **MPlib2**, a maintained fork of [haosulab/MPlib](https://github.com/haosulab/MPlib) branched from upstream `main` (`5225ea5`). The PyPI distribution is `mplib2`, while the Python import remains `mplib`.

Prebuilt wheels are published for Linux `x86_64` (`manylinux_2_28`, Python 3.10–3.12). Other platforms must build from source.

### Breaking and notable changes
- **Package & runtime requirements:** Renamed distribution to `mplib2` (import `mplib`; cannot coexist with upstream `mplib`). Requires Python >= 3.10 and NumPy >= 1.26 (both NumPy 1.26 and 2.x are supported).
- **Read-only `Pose.q`:** `Pose.q` and `Pose.get_q()` now return read-only NumPy arrays. In-place writes (`pose.q[0] = ...`), which previously failed silently, now raise `ValueError`; assign a new array instead.
- **`Planner.TOPP` sampling:** Trajectory sample count is now `max(2, ceil(duration / step) + 1)` instead of `int(duration / step)`, ensuring short or zero-duration paths are never empty and always include the endpoint.
- **`AttachedBody` transforms:** Attached object poses now account for the articulation's base pose. Added `ArticulatedModel.get_link_global_pose`.
- **Stricter validation:** Empty goal lists (`plan_qpos`, `OMPLPlanner.plan`), out-of-range fixed-joint indices, invalid/missing URDF files, and `None` passed to C++ collision/planning bindings now raise exceptions instead of crashing.

### Bug fixes
- **Planner:** Fixed `pad_move_group_qpos` indexing for non-prefix move groups, `plan_qpos` clip-before-pad ordering and 1D single-goal input, fixed-joint index mapping, and move-group-sized IK `mask` arguments.
- **`plan_screw`:** Fixed division by zero on zero-displacement targets and premature failure on sub-millimeter moves.
- **OMPL:** Fixed 32-bit integer overflow in goal-state enumeration (now enumerates ±2π variants only for multi-turn revolute joints, capped at 8) and deferred constrained ambient space initialization so robots with continuous joints can use unconstrained planning.
- **Kinematics:** Fixed an upper joint-limit clamp typo in `PinocchioModel.compute_IK_CLIK_JL`.
- **SAPIEN conversion:** `SapienPlanningWorld` now rescales vertices for non-unit-scale convex and triangle collision meshes instead of asserting unit scale.

### Packaging and compatibility
- Supports NumPy 2.x, Pinocchio 3.x (`>=3,<4`), Boost 1.88+, `pybind11 >= 2.13`, and `urdfdom_headers` 1.x/2.x.
- `libclang` is no longer required when building from source.
- Type stubs (`mplib.pymp`) are included in wheels and source distributions.

[Unreleased]: https://github.com/dd114/MPlib2/compare/v0.3.2...HEAD
[0.3.2]: https://github.com/dd114/MPlib2/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/dd114/MPlib2/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/dd114/MPlib2/compare/5225ea5...v0.3.0
