# Contributing to MPlib2

Thanks for your interest in contributing to MPlib2.

## Development Setup & Tests

[Pixi](https://pixi.sh/) is the recommended way to develop locally. It installs the full C++ and Python toolchain (Python 3.10–3.14, NumPy 2, Pinocchio 3, OMPL, FCL, Boost, Orocos-KDL, URDFDOM, Assimp) from `conda-forge` and builds an editable install of `mplib2`.

```bash
# Install dependencies and build editable extension
pixi install

# Run the Python test suite (alias: pixi run test)
pixi run pytest tests

# Run the C++ smoke test (expects build/ as cwd for ../data/...)
(cd build && pixi run ./test_articulated_model)
```

When iterating on C++ (`src/`, `include/`, `pybind/`):

```bash
# Fast incremental rebuild
pixi run cmake --build build -j4
cp build/pymp*.so mplib/

# Or full editable reinstall
pixi run pip install --no-build-isolation -e .
```

### Build Cache & Non-Relocatable Artifacts
- `setup.py` caches CMake artifacts in `build/` (using Ninja) and copies `pymp*.so` into `mplib/` during editable installs.
- `pixi.lock` is git-ignored. Neither `build/CMakeCache.txt` nor `.pixi/` is relocatable—if you move/rename the repo directory or switch Python minor versions, clean local build artifacts before rebuilding:
  ```bash
  rm -rf build .pixi *.egg-info mplib/pymp*.so
  pixi install && pixi run pytest tests
  ```

## Code Style, Stubs & Tests

- **Python**: Follow the Ruff configuration in `pyproject.toml` (`line-length = 88`):
  ```bash
  ruff check .
  ruff format --check .
  ```
- **C++**: Format modified files under `include/`, `src/`, and `pybind/` (excluding generated `pybind/docstring/`) with `.clang-format`:
  ```bash
  find ./include/ ./pybind/ ./src/ ! -path "*docstring*" \( -name "*.h" -o -name "*.cpp" -o -name "*.hpp" \) -exec clang-format -i {} +
  ```
- **Type stubs**: When changing `pybind/` signatures, update the corresponding `.pyi` stubs under `mplib/pymp/`.
- **Optional simulator tests**: Guard `sapien` imports in tests with `pytest.importorskip("sapien")` so the default test suite passes without `sapien` installed.

## Key C++ & CMake Invariants

Keep these constraints in mind when modifying build files or C++ code:

- **pybind11 >= 2.13**: `CMakeLists.txt` must resolve system/conda `pybind11` before `third_party/pybind11`; the vendored v2.12 submodule segfaults under NumPy 2 on Eigen conversions.
- **Pinocchio 3.x**: Pinned to `>=3,<4`. Use `.parentJoint` / `.parentFrame` and parse URDFs into `ModelTpl<double>` before `.cast<float>()` when `S == float`.
- **Modern Boost (1.88+)**: Use `libboost-devel` (not `boost-cpp`) in conda/Pixi, keep `BOOST_MPL_CFG_NO_PREPROCESSED_HEADERS` on target `mp`, and link `Boost::system` only when present (`if(TARGET Boost::system)`).
- **URDF headers**: Include `"mplib/utils/urdf_types.h"` (compatible with `urdfdom_headers` 1.x and 2.x) instead of deprecated `<urdf_world/types.h>`.

## Commits & Pull Requests

- Use concise [Conventional Commits](https://www.conventionalcommits.org/) in English (e.g., `fix(planner): ...`, `docs: ...`, `test: ...`).
- Keep pull requests focused on a single topic and include regression tests for bug fixes.
- See [dev/README.md](dev/README.md) for wheel building, Docker images, and release workflow details.
