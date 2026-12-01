cmake_minimum_required(VERSION 3.8)
project(carmy_msgs)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)

file(GLOB MSG_FILES CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/msg/*.msg")

set(ROSIDL_MSG_FILES)
foreach(MSG_FILE IN LISTS MSG_FILES)
  get_filename_component(MSG_NAME "${MSG_FILE}" NAME)
  list(APPEND ROSIDL_MSG_FILES "msg/${MSG_NAME}")
endforeach()

rosidl_generate_interfaces(${PROJECT_NAME}
  ${ROSIDL_MSG_FILES}
  DEPENDENCIES std_msgs
)

ament_package()
