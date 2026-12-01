FROM osrf/ros:jazzy-desktop 
RUN apt-get update && apt-get install -y \
 ros-jazzy-joy \
  jstest-gtk \ 
  net-tools \ 
  kmod  \
  iproute2

WORKDIR /workspace

COPY Carmy_Controller_Stack ./
COPY ros_shell_setup.sh ./

SHELL ["/bin/bash", "-c"]

RUN source /opt/ros/jazzy/setup.bash && \
    colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release

RUN cat /workspace/ros_shell_setup.sh >> /root/.bashrc
