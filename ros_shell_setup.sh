echo "Loading ROS shell setup..."
source /opt/ros/jazzy/setup.bash
source /workspace/install/setup.bash
export ROS_DOMAIN_ID=0

echo "alias concol='colcon build --symlink-install --cmake-args -DCMAKE_EXPORT_COMPILE_COMMANDS=ON' && source install/setup.bash" >> ~/.bashrc

echo "ROS environment ready"
