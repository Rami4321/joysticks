FROM osrf/ros:jazzy-desktop 
RUN apt-get update && apt-get install -y \
 ros-jazzy-joy \
  jstest-gtk \ 
  net-tools \ 
  kmod  \
  iproute2

WORKDIR /workspace

SHELL ["/bin/bash", "-c"]

COPY ros_shell_setup.sh ./

RUN cat /workspace/ros_shell_setup.sh >> /root/.bashrc