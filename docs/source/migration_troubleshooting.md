---
myst:
  html_meta:
    description: >-
      Migrate from upstream mplib (haosulab/MPlib) to mplib2 to get Python
      3.13/3.14 wheels, NumPy 2 support, and Pinocchio 3 / Boost 1.88+ builds.
---

# Migrating from `mplib` to `mplib2`

`mplib2` keeps the `import mplib` API, so most code runs unchanged. Because both distributions provide the `mplib` module, uninstall upstream first:

```bash
pip uninstall -y mplib
pip install mplib2
python -c "import mplib; print(mplib.__version__)"
```

## Upstream problems this fixes

| Symptom with upstream `mplib` 0.2.1 | `mplib2` |
|---|---|
| Python 3.13/3.14: no wheel, so pip falls back to the sdist and the C++ build fails (missing Pinocchio, OMPL, FCL, …) | `manylinux_2_28` `x86_64` wheels for CPython 3.10–3.14 |
| NumPy 2: upstream requires `numpy<2.0`, so pip downgrades NumPy or reports a resolver conflict with packages that need NumPy 2 | Supports NumPy 1.26 (Python 3.10–3.12) and NumPy 2.x |
| Source builds fail against Pinocchio 3, Boost 1.88+, or `urdfdom_headers` 2.x; the vendored `pybind11` 2.12 segfaults on Eigen conversions under NumPy 2 | Builds against these versions with `pybind11 >= 2.13` |

`mplib2` also fixes several runtime bugs, including a SIGSEGV in FCL `distance()` with `Plane`/`Halfspace` geometry, `plan_pose`/`plan_qpos` errors with move-group-sized `current_qpos`, and `AttachedBody` poses ignoring the robot base pose. See the [CHANGELOG](https://github.com/dd114/MPlib2/blob/main/CHANGELOG.md) for the full list.

## Behavior changes to check

1. **`Pose.q` is read-only.** In-place writes such as `pose.q[0] = 1.0` used to fail silently and now raise `ValueError`. Assign a new array instead: `pose.q = np.array([1.0, 0.0, 0.0, 0.0])`.
2. **`Planner.TOPP` sampling** uses `max(2, ceil(duration / step) + 1)` samples, so short trajectories are never empty and always include the endpoint.
3. **Stricter validation.** Empty goal lists, out-of-range fixed-joint indices, missing URDF files, and `None` passed to C++ bindings raise exceptions instead of crashing.
4. **Minimum versions:** Python 3.10 and NumPy 1.26.

Prebuilt wheels are Linux `x86_64` only; on other platforms, build from source (see {doc}`index`). Report regressions on [GitHub Issues](https://github.com/dd114/MPlib2/issues).
