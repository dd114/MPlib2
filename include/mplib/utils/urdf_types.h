#pragma once

#include <memory>

#include <urdf_model/types.h>

namespace urdf {

// urdfdom_headers < 2.0 declared ModelInterfaceSharedPtr in <urdf_world/types.h>
// rather than <urdf_model/types.h>, while urdfdom_headers >= 2.0 moved it to
// <urdf_model/types.h> and deprecated <urdf_world/types.h> with a #warning.
// Declaring the identical typedef here supports both 1.x and 2.x cleanly.
#ifdef URDF_TYPEDEF_CLASS_POINTER
URDF_TYPEDEF_CLASS_POINTER(ModelInterface);
#else
class ModelInterface;
typedef std::shared_ptr<ModelInterface> ModelInterfaceSharedPtr;
typedef std::shared_ptr<const ModelInterface> ModelInterfaceConstSharedPtr;
typedef std::weak_ptr<ModelInterface> ModelInterfaceWeakPtr;
#endif

}  // namespace urdf
