.. _mujoco_quickstart:

Zero-Clone Quickstart with MuJoCo
=================================

.. highlight:: python

Because ``mplib2`` is simulator-agnostic, you can pair it with `MuJoCo <https://mujoco.org/>`_ and `robot_descriptions <https://github.com/robot-descriptions/robot_descriptions.py>`_ without installing SAPIEN or cloning this repository.

To try this directly in the browser on Google Colab's Linux ``x86_64`` runtime (useful on macOS or Windows without building from source), open `examples/colab_quickstart.ipynb <https://colab.research.google.com/github/dd114/MPlib2/blob/main/examples/colab_quickstart.ipynb>`_.

Setup
-----

Install ``mplib2`` alongside ``robot_descriptions``, ``mujoco``, and ``imageio``:

.. code:: bash

    pip install mplib2 robot_descriptions mujoco imageio

Then run the standalone example script (:download:`mujoco_panda_planning.py <../../../examples/mujoco_panda_planning.py>`):

.. code:: bash

    # Headless render to an animated GIF (default: panda_plan.gif)
    python examples/mujoco_panda_planning.py --output panda_plan.gif

    # Interactive MuJoCo viewer (requires a desktop display)
    python examples/mujoco_panda_planning.py --viewer

    # Planning and collision verification only (no MuJoCo rendering)
    python examples/mujoco_panda_planning.py --no-render

Key Details
-----------

- **Reuse the bundled SRDF:** ``panda_description`` already includes ``SRDF_PATH`` with MoveIt ``disable_collisions`` pairs, so ``Planner`` initializes in milliseconds instead of running the one-time ``generate_srdf`` sampling pass.
- **Resolve ``package://`` with a relative prefix:** MPlib's ``FCLModel`` resolves mesh filenames relative to the URDF directory, so pass a relative ``new_package_keyword`` (via ``os.path.relpath``) rather than an absolute path.
- **Reuse MPlib's resolved URDF in MuJoCo:** Loading ``planner.urdf`` directly via ``mujoco.MjSpec.from_file`` keeps joint ordering and kinematics identical to ``mplib`` and avoids downloading the separate ~2 GB ``mujoco_menagerie`` repository.
- **Headless OpenGL on Linux:** When running without a display, set ``MUJOCO_GL=egl`` (with GPU/EGL support) or ``MUJOCO_GL=osmesa`` (CPU software rendering with ``libosmesa6`` installed). The example script auto-selects a headless backend when ``DISPLAY`` and ``WAYLAND_DISPLAY`` are unset.

Full Script
-----------

.. literalinclude:: ../../../examples/mujoco_panda_planning.py
   :language: python
   :linenos:
