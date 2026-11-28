#pragma once

#include <string>
#include <vector>

#include <fcl/narrowphase/collision.h>
#include <fcl/narrowphase/distance.h>

#include "mplib/collision_detection/fcl/types.h"
#include "mplib/macros/class_forward.h"
#include "mplib/types.h"
#include "mplib/utils/pose.h"

namespace mplib::collision_detection::fcl {

// FCLObjectPtr
MPLIB_STRUCT_TEMPLATE_FORWARD(FCLObject);

/**
 * A general high-level object which consists of multiple FCLCollisionObjects.
 * It is the top level data structure which is used in the collision checking process.
 *
 * Mimicking MoveIt2's ``collision_detection::FCLObject`` and
 * ``collision_detection::World::Object``
 *
 * https://moveit.picknik.ai/main/api/html/structcollision__detection_1_1FCLObject.html
 * https://moveit.picknik.ai/main/api/html/structcollision__detection_1_1World_1_1Object.html
 */
template <typename S>
struct FCLObject {
  /**
   * Construct a new FCLObject with the given name
   *
   * @param name: name of this FCLObject
   */
  FCLObject(const std::string &name) : name(name), pose(Isometry3<S>::Identity()) {}

  /**
   * Construct a new FCLObject with the given name and shapes
   *
   * @param name: name of this FCLObject
   * @param pose: pose of this FCLObject. All shapes are relative to this pose
   * @param shapes: all collision shapes as a vector of ``fcl::CollisionObjectPtr``
   * @param shape_poses: relative poses from this FCLObject to each collision shape
   */
  FCLObject(const std::string &name_, const Pose<S> &pose_,
            const std::vector<fcl::CollisionObjectPtr<S>> &shapes_,
            const std::vector<Pose<S>> &shape_poses_);

  std::string name;   ///< Name of this FCLObject
  Isometry3<S> pose;  ///< Pose of this FCLObject. All shapes are relative to this pose
  /// All collision shapes (``fcl::CollisionObjectPtr``) making up this FCLObject
  std::vector<fcl::CollisionObjectPtr<S>> shapes;
  /// Relative poses from this FCLObject to each collision shape
  std::vector<Isometry3<S>> shape_poses;
};

/**
 * Collision function between two ``FCLObject``
 *
 * @param[in] obj1: the first object
 * @param[in] obj2: the second object
 * @param[in] request: ``fcl::CollisionRequest``
 * @param[out] result: ``fcl::CollisionResult``
 * @return: number of contacts generated between the two objects
 */
template <typename S>
size_t collide(const FCLObjectPtr<S> &obj1, const FCLObjectPtr<S> &obj2,
               const fcl::CollisionRequest<S> &request,
               fcl::CollisionResult<S> &result);

/**
 * Distance function between two ``FCLObject``
 *
 * @param[in] obj1: the first object
 * @param[in] obj2: the second object
 * @param[in] request: ``fcl::DistanceRequest``
 * @param[out] result: ``fcl::DistanceResult``
 * @return: minimum distance generated between the two objects
 */
template <typename S>
S distance(const FCLObjectPtr<S> &obj1, const FCLObjectPtr<S> &obj2,
           const fcl::DistanceRequest<S> &request, fcl::DistanceResult<S> &result);

namespace detail {

/**
 * Work around an FCL 0.7.0 libccd narrowphase segfault when computing distance
 * involving unbounded Plane or Halfspace geometries by falling back to GST_INDEP
 * for those pairs while preserving the caller's solver for all other shapes.
 */
template <typename S>
inline ::fcl::DistanceRequest<S> sanitizeDistanceRequest(
    const ::fcl::CollisionObject<S> *obj1, const ::fcl::CollisionObject<S> *obj2,
    const ::fcl::DistanceRequest<S> &request) {
  if (request.gjk_solver_type == ::fcl::GST_LIBCCD && obj1 && obj2) {
    const auto g1 = obj1->collisionGeometry();
    const auto g2 = obj2->collisionGeometry();
    if (g1 && g2) {
      const auto t1 = g1->getNodeType();
      const auto t2 = g2->getNodeType();
      if (t1 == ::fcl::GEOM_PLANE || t1 == ::fcl::GEOM_HALFSPACE ||
          t2 == ::fcl::GEOM_PLANE || t2 == ::fcl::GEOM_HALFSPACE) {
        auto safe_request = request;
        safe_request.gjk_solver_type = ::fcl::GST_INDEP;
        return safe_request;
      }
    }
  }
  return request;
}

}  // namespace detail

// Explicit Template Instantiation Declaration =========================================
#define DECLARE_TEMPLATE_FCL_COMMON(S)                                           \
  extern template struct FCLObject<S>;                                           \
  extern template size_t collide<S>(                                             \
      const FCLObjectPtr<S> &obj1, const FCLObjectPtr<S> &obj2,                  \
      const fcl::CollisionRequest<S> &request, fcl::CollisionResult<S> &result); \
  extern template S distance<S>(                                                 \
      const FCLObjectPtr<S> &obj1, const FCLObjectPtr<S> &obj2,                  \
      const fcl::DistanceRequest<S> &request, fcl::DistanceResult<S> &result)

DECLARE_TEMPLATE_FCL_COMMON(float);
DECLARE_TEMPLATE_FCL_COMMON(double);

}  // namespace mplib::collision_detection::fcl
