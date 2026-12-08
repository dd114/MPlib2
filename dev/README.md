# Developer Notes

This document covers wheel building, Docker images, CI/CD, and release workflows for MPlib2. For day-to-day local development with Pixi, testing, and code style, see [CONTRIBUTING.md](../CONTRIBUTING.md).

## Wheel Build Image & Local Wheel Builds

Prebuilt Linux wheels are built using the Docker image [`ghcr.io/dd114/mplib2-build:manylinux_2_28_x86_64`](https://github.com/dd114/MPlib2/pkgs/container/mplib2-build), defined in [docker/Dockerfile](../docker/Dockerfile) on top of `quay.io/pypa/manylinux_2_28_x86_64` (Eigen 3.4, Boost 1.88, libccd 2.1, OctoMap 1.10, FCL 0.7, OMPL 1.7, Pinocchio 3.9, Assimp 5.4, Orocos-KDL 1.5, URDFDOM 4.0).

To build wheels locally with Docker:

```bash
# Build a single Python version (310, 311, 312, 313, or 314)
./dev/build_wheels.sh --py 312

# Or build all supported Python versions (310, 311, 312, 313, 314)
./dev/build_wheels.sh --py all
```

Repaired wheels are written to `wheelhouse/`. Set `MPLIB_BUILD_IMAGE` to override the default Docker image tag.

## Versioning & Release Process

Package versions are derived automatically via [`setuptools-git-versioning`](https://setuptools-git-versioning.readthedocs.io/) from `v*` git tags and the fallback [VERSION](../VERSION) file (see `[tool.setuptools-git-versioning]` in [pyproject.toml](../pyproject.toml)).

### Cutting a Release
1. Ensure `main` passes CI and update [VERSION](../VERSION) and [CHANGELOG.md](../CHANGELOG.md).
2. Create and push an annotated tag on `main` (never tag non-`main` branches):
   ```bash
   git tag -a v0.3.1 -m "Release v0.3.1"
   git push origin v0.3.1
   ```
3. Pushing a `v*` tag triggers [`.github/workflows/build_and_publish.yml`](../.github/workflows/build_and_publish.yml):
   - Validates the tag against PEP 440 (`vX.Y.Z[.postN]` for **PyPI**, `vX.Y.Z{a|b|rc}N` or `vX.Y.Z.devN` for **TestPyPI**; unrecognized tags fail fast).
   - Builds `cp310`–`cp314` `manylinux_2_28` `x86_64` wheels with `cibuildwheel` and runs `pytest` inside the build container.
   - Builds and validates the source distribution (`sdist`) with `twine check`.
   - Smoke-tests every built wheel in clean `python:3.10-slim`–`3.14-slim` containers (`numpy>=1.26,<2` on 3.10–3.12 and `numpy>=2` on 3.10–3.14) plus an `ubuntu:22.04` sanity check.
   - Publishes via PyPI Trusted Publishing.
   - You can also trigger the workflow manually via `workflow_dispatch` with `publish_target: none` or `testpypi`.

## GitHub Actions Workflows

- **[`ci.yml`](../.github/workflows/ci.yml)** (push/PR to `main`): runs Ruff lint/format checks, builds and validates the `sdist`, and runs the Pixi test matrix (`py310`–`py314` on NumPy 2 plus `py310-np1` on NumPy 1.26) along with the C++ `test_articulated_model` binary.
- **[`build_docker.yml`](../.github/workflows/build_docker.yml)** (changes to `docker/Dockerfile` or manual dispatch): builds and pushes `ghcr.io/dd114/mplib2-build:manylinux_2_28_x86_64` to GHCR on `main` (build-only on pull requests).
- **[`build_and_publish.yml`](../.github/workflows/build_and_publish.yml)** (`v*` tags or manual dispatch): builds, verifies, and publishes wheels and `sdist`.
- **[`docs.yml`](../.github/workflows/docs.yml)** (docs/API changes on `main`, PRs, or manual dispatch): builds the Sphinx docs with Pixi and deploys them to GitHub Pages (`https://dd114.github.io/MPlib2/`). Build locally with `pixi run python -m pip install -r docs/requirements.txt && pixi run sphinx-build -b html docs/source docs/build/html`.

## Editor Setup

Generate `build/compile_commands.json` for `clangd` or VS Code (`C/C++`, `CMake`):

```bash
CMAKE_EXPORT_COMPILE_COMMANDS=ON pixi run pip install --no-build-isolation -e .
```

## Docstring Generation from C++ Comments

`GENERATE_DOCSTRINGS` is `OFF` by default in [CMakeLists.txt](../CMakeLists.txt), so `libclang` is not required for normal builds. If you need to regenerate `pybind/docstring/*.h` from Doxygen comments in `include/mplib/*.h`:

1. Install `libclang` matching your local LLVM version (`pip install libclang==<ver>`).
2. Configure CMake with `-DGENERATE_DOCSTRINGS=ON` or run `./dev/mkdoc.sh`.

## Legacy Scripts

`dev/generate_stubs.sh` and `dev/docker_setup.sh` are carried over from upstream MPlib and still reference the legacy `kolinguo/mplib-build` Docker image. Update or override their image configuration before using them.

## Code Formatting

- **C++**:
  ```bash
  find ./include/ ./pybind/ ./src/ ! -path "*docstring*" \( -name "*.h" -o -name "*.cpp" -o -name "*.hpp" \) -exec clang-format -i {} +
  ```
- **Python**:
  ```bash
  ruff check --select I --fix . && ruff format .
  ```
