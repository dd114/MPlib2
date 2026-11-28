import os
import unittest

import numpy as np
from transforms3d.quaternions import mat2quat

from mplib import Pose
from mplib.collision_detection.fcl import (
    Box,
    CollisionObject,
    Convex,
    DistanceRequest,
    FCLModel,
    FCLObject,
    GJKSolverType,
    Halfspace,
    Plane,
    distance,
)
from mplib.kinematics.pinocchio import PinocchioModel

FILE_ABS_DIR = os.path.dirname(os.path.abspath(__file__))

PANDA_SPEC = {
    "urdf": f"{FILE_ABS_DIR}/../data/panda/panda.urdf",
    "srdf": f"{FILE_ABS_DIR}/../data/panda/panda.srdf",
    "move_group": "panda_hand",
}


class TestFCLModel(unittest.TestCase):
    def setUp(self):
        # Create a FCLModel instance for testing
        self.model = FCLModel(PANDA_SPEC["urdf"], verbose=False)
        self.pinocchio_model = PinocchioModel(PANDA_SPEC["urdf"], verbose=False)
        self.collision_link_names = [
            "panda_link0",
            "panda_link1",
            "panda_link2",
            "panda_link3",
            "panda_link4",
            "panda_link5",
            "panda_link6",
            "panda_link7",
            "panda_hand",
            "panda_leftfinger",
            "panda_rightfinger",
        ]

        qpos = np.zeros(len(self.pinocchio_model.get_joint_names()))
        self.pinocchio_model.compute_forward_kinematics(qpos)
        for i, link_name in enumerate(self.collision_link_names):
            link_idx = self.pinocchio_model.get_link_names().index(link_name)
            link_pose = self.pinocchio_model.get_link_pose(link_idx)
            self.model.get_collision_objects()[i].shapes[0].set_pose(link_pose)

    def test_get_collision_objects(self):
        self.assertEqual(
            self.model.get_collision_link_names(), self.collision_link_names
        )
        for i, link_name in enumerate(self.collision_link_names):
            pinocchio_idx = self.pinocchio_model.get_link_names().index(link_name)
            fcl_pose = self.model.get_collision_objects()[i].shapes[0].get_pose()
            pinocchio_pose = self.pinocchio_model.get_link_pose(pinocchio_idx)
            self.assertAlmostEqual(fcl_pose.distance(pinocchio_pose), 0, places=3)

    def test_remove_collision_pairs_from_srdf(self):
        old_collision_pairs = self.model.get_collision_pairs()
        self.model.remove_collision_pairs_from_srdf(PANDA_SPEC["srdf"])
        new_collision_pairs = self.model.get_collision_pairs()
        for pair in new_collision_pairs:
            self.assertIn(pair, old_collision_pairs)

    def test_collision(self):
        collisions = self.model.check_self_collision()
        self.assertGreater(len(collisions), 0)
        self.model.remove_collision_pairs_from_srdf(PANDA_SPEC["srdf"])
        collisions = self.model.check_self_collision()
        self.assertEqual(len(collisions), 0)

    def test_distance_plane_and_halfspace(self):
        """
        Verify distance queries with Plane and Halfspace do not segfault under
        the default GST_LIBCCD request in fcl.distance() and FCLModel.distance_with().
        """
        box_obj = CollisionObject(Box(1, 1, 1), Pose([0, 0, 5.5], [1, 0, 0, 0]))
        plane_obj = CollisionObject(Plane([0, 0, 1], 0), Pose([0, 0, 0], [1, 0, 0, 0]))
        halfspace_obj = CollisionObject(
            Halfspace([0, 0, 1], 0), Pose([0, 0, 0], [1, 0, 0, 0])
        )

        self.assertAlmostEqual(
            distance(plane_obj, box_obj, DistanceRequest()).min_distance, 5.0, places=5
        )
        self.assertAlmostEqual(
            distance(box_obj, plane_obj, DistanceRequest()).min_distance, 5.0, places=5
        )
        self.assertAlmostEqual(
            distance(halfspace_obj, box_obj, DistanceRequest()).min_distance,
            5.0,
            places=5,
        )

        ground = FCLObject(
            "ground",
            Pose([0, 0, -2.0], [1, 0, 0, 0]),
            [CollisionObject(Plane([0, 0, 1], 0))],
            [Pose()],
        )
        res = self.model.distance_with(ground)
        self.assertGreater(res.min_distance, 1.0)

    def test_signed_distance_preserved_for_overlapping_convex(self):
        """
        Verify GST_LIBCCD remains intact for bounded shapes so signed distance on
        overlapping Convex geometries returns a proper negative penetration distance.
        """
        vertices = np.array([
            [0.0, 0.0, 0.0],
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
        ])
        faces = np.array(
            [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]], dtype=np.int32
        )
        obj1 = CollisionObject(Convex(vertices, faces), Pose([0, 0, 0], [1, 0, 0, 0]))
        obj2 = CollisionObject(
            Convex(vertices, faces), Pose([0.1, 0.1, 0.1], [1, 0, 0, 0])
        )
        req = DistanceRequest(
            enable_nearest_points=True,
            enable_signed_distance=True,
            gjk_solver_type=GJKSolverType.GST_LIBCCD,
        )
        res = distance(obj1, obj2, req)
        self.assertLess(res.min_distance, -0.1)


if __name__ == "__main__":
    unittest.main()
