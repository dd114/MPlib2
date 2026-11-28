# AGENTS.md — MPlib2 Developer & Agent Guide

## Project Identity & Architecture
- **Repository**: `dd114/MPlib2` — standalone, actively maintained fork of `haosulab/MPlib`.
- **Packaging**: PyPI distribution name is `mplib2` (`pyproject.toml`, `pixi.toml`), while the Python import module remains `mplib` (drop-in replacement). `mplib/__init__.py` resolves `__version__` via `importlib.metadata.version("mplib2")`.
- **Codebase layout**:
  - `include/mplib/` & `src/`: C++17 core library (`mp` static target — Pinocchio, KDL, FCL/Coal, OMPL, Assimp, URDFDOM).
  - `pybind/`: pybind11 bindings compiled into `mplib/pymp*.so`.
  - `mplib/`: Python API (`planner.py`, `urdf_utils.py`, `sapien_utils/`) and `.pyi` type stubs under `mplib/pymp/`.
  - `tests/`: pytest/unittest suites (`test_planner.py`, `test_pinocchio.py`, `test_fcl_model.py`, `test_articulation.py`, `test_sapien_conversion.py`, `test_functional_validation.py`, `test_audit_edge_cases.py`, `test_advanced_validation.py`) plus C++ `test_articulated_model.cpp`.

## Verified Pixi Build & Test Workflows
Pixi manages the full C++ + Python 3.10–3.12 + NumPy 2 toolchain from `conda-forge` (`pixi.toml`).

```bash
# Install / sync environment and build editable mplib2
pixi install

# Run the full Python test suite (also available via `pixi run test`)
pixi run pytest tests

# Recompile C++ extension and refresh editable install after C++/pybind edits
pixi run pip install --no-build-isolation -e .

# Fast incremental C++ rebuild (when iterating on src/ or pybind/)
pixi run cmake --build build -j4
cp build/pymp*.so mplib/

# Run standalone C++ smoke binary (expects `build/` as cwd for `../data/...`)
(cd build && pixi run ./test_articulated_model)

# Verify NumPy 2 + package metadata import
pixi run python -c "import numpy as np, mplib; print(mplib.__version__, np.__version__, mplib.__file__)"
```

### Build Cache & Directory-Move Caveat
- `setup.py` caches CMake artifacts persistently in `<repo>/build/` (with Ninja) and copies `pymp*.so` into `mplib/` on editable install.
- Neither `build/CMakeCache.txt` nor `.pixi/` is relocatable. If you move/rename the repo directory or switch Python minor versions, wipe stale local artifacts before rebuilding:
  ```bash
  rm -rf build .pixi *.egg-info mplib/pymp*.so
  pixi install && pixi run pytest tests
  ```

## Critical C++ / CMake / Dependency Invariants
Do not regress these fixes when updating `CMakeLists.txt`, `pixi.toml`, or C++ sources:

1. **Pixi dependency pins**: Use `libboost-devel` (not `boost-cpp`, which conflicts with modern Pinocchio/eigenpy) and `pinocchio = ">=3,<4"` (unbounded pulls Pinocchio 4.x conflicts).
2. **CMake Boost isolation**: Keep `CMP0144`/`CMP0167` set to `NEW`, `Boost_NO_SYSTEM_PATHS ON`, `BOOST_ROOT` defaulted to `$ENV{CONDA_PREFIX}`, and `Boost::system` linked only `if(TARGET Boost::system)` (header-only/removed as a separate component in Boost 1.88+).
3. **Boost.MPL preprocessed headers**: Keep `BOOST_MPL_CFG_NO_PREPROCESSED_HEADERS` (and `COAL_DISABLE_HPP_FCL_WARNINGS`) on target `mp`. Pinocchio exports MPL list/vector limits of 30; without this macro, Boost 1.88+ breaks `boost::property_tree` / `boost::multi_index` in `fcl_model.cpp`.
4. **System/conda `pybind11` before vendored submodule**: Keep `find_package(pybind11 CONFIG QUIET)` ahead of `third_party/pybind11`. The vendored v2.12.0-dev1 `pybind11` segfaults (`SIGSEGV` in `PyArray_CopyInto_`) under NumPy 2.x on Eigen conversions.
5. **Pinocchio 3.x URDF visitor & frames**: `pinocchio::urdf::details::UrdfVisitorBase` is non-templated (`double`). Parse URDFs into `ModelTpl<double>` and `.cast<float>()` when `S == float`. Use `.parentJoint` and `.parentFrame` (not deprecated `.parent` / `.previousFrame`).
6. **URDF headers**: Include `"mplib/utils/urdf_types.h"` (which wraps `<urdf_model/types.h>` and declares `urdf::ModelInterfaceSharedPtr` for `urdfdom_headers < 2.0`) rather than deprecated `<urdf_world/types.h>`. (`urdfdom_headers 1.x` declared `ModelInterfaceSharedPtr` only in `<urdf_world/types.h>`, whereas `2.x` moved it to `<urdf_model/types.h>` and added a `#warning` to `<urdf_world/types.h>`.)

## Runtime, Stub & Style Conventions
- `Pose.q` returns a **read-only** NumPy array to prevent silently discarded mutations; assign a new array to update orientation.
- `AttachedBody` transforms account for articulation base pose (`ArticulatedModel.get_link_global_pose`).
- Optional simulator tests (`sapien`) must guard imports with `pytest.importorskip("sapien")`.
- When changing `pybind/` signatures, update the corresponding `.pyi` stubs in `mplib/pymp/`.
- Follow Ruff rules in `pyproject.toml` (`line-length = 88`), `.clang-format` for C++, and concise Conventional Commits in English.
