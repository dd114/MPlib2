import os
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path

from setuptools import Extension, find_namespace_packages, setup
from setuptools.command.build_ext import build_ext


# A CMakeExtension needs a sourcedir instead of a file list.
# The name must be the _single_ output extension from the CMake build.
# If you need multiple extensions, see scikit-build.
class CMakeExtension(Extension):
    def __init__(self, name: str, sourcedir: str = "") -> None:
        super().__init__(name, sources=[])
        self.sourcedir = os.fspath(Path(sourcedir).resolve())


class CMakeBuild(build_ext):
    def build_extension(self, ext: CMakeExtension) -> None:
        # Must be in this form due to bug in .resolve() only fixed in Python 3.10+
        ext_fullpath = Path.cwd() / self.get_ext_fullpath(ext.name)
        extdir = ext_fullpath.parent.resolve()

        debug = int(os.environ.get("DEBUG", 0)) if self.debug is None else self.debug
        cfg = "Debug" if debug else "Release"

        # CMake lets you override the generator - we need to check this.
        # Can be set with Conda-Build, for example.
        cmake_generator = os.environ.get("CMAKE_GENERATOR", "")

        is_editable = bool(getattr(self, "editable_mode", False) or self.inplace)
        build_temp = (
            Path(ext.sourcedir) / "build"
            if is_editable
            else Path(self.build_temp).resolve()
        )
        if not build_temp.exists():
            build_temp.mkdir(parents=True)

        # Set Python_EXECUTABLE instead if you use PYBIND11_FINDPYTHON
        cmake_args = [
            f"-DCMAKE_LIBRARY_OUTPUT_DIRECTORY={build_temp}{os.sep}",
            f"-DPYTHON_EXECUTABLE={sys.executable}",
            f"-DCMAKE_BUILD_TYPE={cfg}",  # not used on MSVC, but no harm
        ]
        if not is_editable:
            cmake_args.append("-DBUILD_CPP_TESTS=OFF")

        # Ensure active Python/conda environment prefix and pybind11 CMake dir
        # are in CMAKE_PREFIX_PATH so CMake finds pybind11 (>=2.13), Pinocchio,
        # OMPL, FCL, etc.
        prefix_paths = [sys.prefix]
        if (
            "CONDA_PREFIX" in os.environ
            and os.environ["CONDA_PREFIX"] not in prefix_paths
        ):
            prefix_paths.append(os.environ["CONDA_PREFIX"])
        try:
            import pybind11

            pybind11_cmake_dir = pybind11.get_cmake_dir()
            if pybind11_cmake_dir not in prefix_paths:
                prefix_paths.append(pybind11_cmake_dir)
        except ImportError:
            pass
        if "CMAKE_PREFIX_PATH" in os.environ:
            for p in os.environ["CMAKE_PREFIX_PATH"].split(os.pathsep):
                if p and p not in prefix_paths:
                    prefix_paths.append(p)
        cmake_args.append(f"-DCMAKE_PREFIX_PATH={';'.join(prefix_paths)}")

        build_args = []
        # Adding CMake arguments set as environment variable
        # (needed e.g. to build for ARM OSx on conda-forge)
        if "CMAKE_ARGS" in os.environ:
            cmake_args += [item for item in os.environ["CMAKE_ARGS"].split(" ") if item]

        if not cmake_generator and shutil.which("ninja"):
            cmake_args += ["-GNinja"]

        # Set CMAKE_BUILD_PARALLEL_LEVEL to control the parallel build level
        # across all generators.
        # self.parallel is a Python 3 only way to set parallel jobs by hand
        # using -j in the build_ext call, not supported by pip or PyPA-build.
        self.parallel = min(4, os.cpu_count() or 1)
        if (
            "CMAKE_BUILD_PARALLEL_LEVEL" not in os.environ
            and hasattr(self, "parallel")
            and self.parallel
        ):
            # CMake 3.12+ only.
            build_args += [f"-j{self.parallel}"]

        print(cmake_args, build_args)

        subprocess.run(
            ["cmake", ext.sourcedir, *cmake_args], cwd=build_temp, check=True
        )
        subprocess.run(
            ["cmake", "--build", ".", *build_args], cwd=build_temp, check=True
        )

        extdir.mkdir(parents=True, exist_ok=True)
        pkg_dir = Path(ext.sourcedir) / "mplib"
        built_ext = build_temp / ext_fullpath.name
        if not built_ext.is_file():
            ext_suffix = sysconfig.get_config_var("EXT_SUFFIX") or ".so"
            candidates = [
                p for p in build_temp.glob(f"pymp*{ext_suffix}") if p.is_file()
            ]
            if not candidates:
                raise FileNotFoundError(
                    f"Built extension not found in {build_temp} "
                    f"(expected {ext_fullpath.name})"
                )
            built_ext = candidates[0]

        dest_ext = extdir / built_ext.name
        if built_ext.resolve() != dest_ext.resolve():
            shutil.copy2(built_ext, dest_ext)
        if is_editable:
            dest_pkg = pkg_dir / built_ext.name
            if built_ext.resolve() != dest_pkg.resolve():
                shutil.copy2(built_ext, dest_pkg)


setup(
    packages=find_namespace_packages(include=["mplib*"]),
    package_data={"": ["**/*.pyi"], "mplib": ["py.typed"]},
    ext_modules=[CMakeExtension("mplib.pymp")],
    cmdclass={"build_ext": CMakeBuild},
    zip_safe=False,
)
