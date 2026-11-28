FROM quay.io/pypa/manylinux_2_28_x86_64

LABEL org.opencontainers.image.source="https://github.com/dd114/MPlib2" \
      org.opencontainers.image.description="manylinux_2_28 x86_64 wheel build image for MPlib2 (Pinocchio 3 / OMPL 1.7 / FCL 0.7 / Boost 1.88)" \
      org.opencontainers.image.licenses="MIT"

# Build tools and system libraries
RUN dnf install -y \
      bzip2 \
      git \
      ninja-build \
      wget \
      zlib-devel && \
    dnf clean all

# Ensure /usr/local/{lib,lib64} are always indexed by ldconfig and pkg-config
RUN printf "/usr/local/lib\n/usr/local/lib64\n" > /etc/ld.so.conf.d/usr-local.conf && \
    ldconfig

ENV PKG_CONFIG_PATH="/usr/local/lib/pkgconfig:/usr/local/lib64/pkgconfig" \
    CMAKE_PREFIX_PATH="/usr/local"

WORKDIR /tmp/build-deps

# -------------------------------------------------------------------------- #
# Eigen 3.4.0
# -------------------------------------------------------------------------- #
RUN git clone --single-branch -b 3.4.0 --depth 1 https://gitlab.com/libeigen/eigen.git && \
    cmake -S eigen -B eigen/build -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DBUILD_TESTING=OFF && \
    cmake --build eigen/build -j$(nproc) && \
    cmake --install eigen/build && \
    rm -rf eigen

# -------------------------------------------------------------------------- #
# Boost 1.88.0 (C++ libraries required by OMPL, Pinocchio, and MPlib2)
# -------------------------------------------------------------------------- #
RUN wget -q https://archives.boost.io/release/1.88.0/source/boost_1_88_0.tar.bz2 && \
    tar -xjf boost_1_88_0.tar.bz2 && \
    rm boost_1_88_0.tar.bz2 && \
    cd boost_1_88_0 && \
    ./bootstrap.sh \
      --prefix=/usr/local \
      --with-libraries=atomic,chrono,date_time,filesystem,graph,program_options,regex,serialization,system,thread && \
    ./b2 -j$(nproc) variant=release link=shared threading=multi cxxflags="-fPIC" install && \
    cd /tmp/build-deps && \
    rm -rf boost_1_88_0 && \
    ldconfig

# -------------------------------------------------------------------------- #
# Collision Detection: libccd, OctoMap, FCL 0.7.0 (upstream, matching Pixi)
# -------------------------------------------------------------------------- #
# manylinux_2_28 ships CMake 4.x, which removed compatibility with projects
# declaring cmake_minimum_required(< 3.5) such as libccd and older ROS deps.
# Using ARG applies the policy floor to build-time RUN steps without leaking
# it into the final container environment.
ARG CMAKE_POLICY_VERSION_MINIMUM=3.5

RUN git clone --single-branch -b v2.1 --depth 1 https://github.com/danfis/libccd.git && \
    cmake -S libccd -B libccd/build -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_INSTALL_LIBDIR=lib \
      -DBUILD_SHARED_LIBS=ON \
      -DENABLE_DOUBLE_PRECISION=ON && \
    cmake --build libccd/build -j$(nproc) && \
    cmake --install libccd/build && \
    rm -rf libccd && \
    ldconfig

RUN git clone --single-branch -b v1.10.0 --depth 1 https://github.com/OctoMap/octomap.git && \
    cmake -S octomap/octomap -B octomap/octomap/build -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_INSTALL_LIBDIR=lib \
      -DBUILD_TESTING=OFF && \
    cmake --build octomap/octomap/build -j$(nproc) && \
    cmake --install octomap/octomap/build && \
    rm -rf octomap && \
    ldconfig

RUN git clone --single-branch -b 0.7.0 --depth 1 https://github.com/flexible-collision-library/fcl.git && \
    cmake -S fcl -B fcl/build -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_INSTALL_LIBDIR=lib \
      -DFCL_BUILD_TESTS=OFF \
      -DBUILD_TESTING=OFF && \
    cmake --build fcl/build -j$(nproc) && \
    cmake --install fcl/build && \
    rm -rf fcl && \
    ldconfig

# -------------------------------------------------------------------------- #
# Motion Planning: OMPL 1.7.0
# -------------------------------------------------------------------------- #
RUN git clone --single-branch -b 1.7.0 --depth 1 --recurse-submodules https://github.com/ompl/ompl.git && \
    cmake -S ompl -B ompl/build -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_INSTALL_LIBDIR=lib \
      -DOMPL_BUILD_PYBINDINGS=OFF \
      -DOMPL_BUILD_DEMOS=OFF \
      -DOMPL_BUILD_TESTS=OFF \
      -DOMPL_REGISTRATION=OFF && \
    cmake --build ompl/build -j$(nproc) && \
    cmake --install ompl/build && \
    rm -rf ompl && \
    ldconfig

# -------------------------------------------------------------------------- #
# URDF & Kinematics: console_bridge, urdfdom, tinyxml2, Pinocchio 3.9.0
# -------------------------------------------------------------------------- #
RUN git clone --single-branch -b 1.0.2 --depth 1 https://github.com/ros/console_bridge.git && \
    cmake -S console_bridge -B console_bridge/build -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_INSTALL_LIBDIR=lib \
      -DBUILD_TESTING=OFF && \
    cmake --build console_bridge/build -j$(nproc) && \
    cmake --install console_bridge/build && \
    rm -rf console_bridge && \
    ldconfig

RUN git clone --single-branch -b 1.1.2 --depth 1 https://github.com/ros/urdfdom_headers.git && \
    cmake -S urdfdom_headers -B urdfdom_headers/build -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_INSTALL_LIBDIR=lib && \
    cmake --build urdfdom_headers/build -j$(nproc) && \
    cmake --install urdfdom_headers/build && \
    rm -rf urdfdom_headers

RUN git clone --single-branch -b 10.0.0 --depth 1 https://github.com/leethomason/tinyxml2.git && \
    cmake -S tinyxml2 -B tinyxml2/build -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_INSTALL_LIBDIR=lib \
      -DBUILD_SHARED_LIBS=ON \
      -DCMAKE_POSITION_INDEPENDENT_CODE=ON \
      -DBUILD_TESTING=OFF && \
    cmake --build tinyxml2/build -j$(nproc) && \
    cmake --install tinyxml2/build && \
    rm -rf tinyxml2 && \
    ldconfig

RUN git clone --single-branch -b 4.0.1 --depth 1 https://github.com/ros/urdfdom.git && \
    cmake -S urdfdom -B urdfdom/build -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_INSTALL_LIBDIR=lib \
      -DBUILD_TESTING=OFF && \
    cmake --build urdfdom/build -j$(nproc) && \
    cmake --install urdfdom/build && \
    rm -rf urdfdom && \
    ldconfig

# MPlib2 only uses Pinocchio core kinematics and URDF parsing; disabling
# collision, SDF, autodiff, and Python bindings keeps wheels lean and avoids
# pulling Coal, Qhull, CppAD, SDFormat, and Gazebo into auditwheel repair.
RUN git clone --single-branch -b v3.9.0 --depth 1 --recurse-submodules https://github.com/stack-of-tasks/pinocchio.git && \
    cmake -S pinocchio -B pinocchio/build -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_INSTALL_LIBDIR=lib \
      -DCMAKE_CXX_FLAGS="-DBOOST_MPL_CFG_NO_PREPROCESSED_HEADERS" \
      -DBUILD_TESTING=OFF \
      -DBUILD_BENCHMARK=OFF \
      -DBUILD_PYTHON_INTERFACE=OFF \
      -DBUILD_WITH_COLLISION_SUPPORT=OFF \
      -DBUILD_WITH_SDF_SUPPORT=OFF \
      -DBUILD_WITH_AUTODIFF_SUPPORT=OFF \
      -DBUILD_WITH_CASADI_SUPPORT=OFF \
      -DBUILD_WITH_URDF_SUPPORT=ON && \
    cmake --build pinocchio/build -j$(nproc) && \
    cmake --install pinocchio/build && \
    rm -rf pinocchio && \
    ldconfig

# -------------------------------------------------------------------------- #
# Mesh Loading & KDL: Assimp 5.4.3, Orocos-KDL 1.5.3
# -------------------------------------------------------------------------- #
RUN git clone --single-branch -b v5.4.3 --depth 1 https://github.com/assimp/assimp.git && \
    cmake -S assimp -B assimp/build -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_INSTALL_LIBDIR=lib \
      -DASSIMP_BUILD_TESTS=OFF \
      -DASSIMP_WARNINGS_AS_ERRORS=OFF \
      -DASSIMP_INSTALL=ON && \
    cmake --build assimp/build -j$(nproc) && \
    cmake --install assimp/build && \
    rm -rf assimp && \
    ldconfig

RUN git clone --single-branch -b 1.5.3 --depth 1 https://github.com/orocos/orocos_kinematics_dynamics.git && \
    cmake -S orocos_kinematics_dynamics/orocos_kdl -B orocos_kinematics_dynamics/orocos_kdl/build -GNinja \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_INSTALL_PREFIX=/usr/local \
      -DCMAKE_INSTALL_LIBDIR=lib \
      -DENABLE_TESTS=OFF && \
    cmake --build orocos_kinematics_dynamics/orocos_kdl/build -j$(nproc) && \
    cmake --install orocos_kinematics_dynamics/orocos_kdl/build && \
    rm -rf orocos_kinematics_dynamics && \
    ldconfig

RUN rm -rf /tmp/build-deps

ARG WORKDIR="/workspace"
WORKDIR ${WORKDIR}
