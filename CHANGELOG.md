# Changelog

All notable changes to MPlib2 are documented in this file.

## [Unreleased]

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

[Unreleased]: https://github.com/dd114/MPlib2/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/dd114/MPlib2/compare/5225ea5...v0.3.0
