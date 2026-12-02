import os
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    nodes = []

    if os.path.exists('/dev/input/js0'):
        nodes.append(
            Node(
                package='joy',
                executable='joy_node',
                name='joy_stage_1',
                output='log',
                parameters=[{
                    'device_id': 0,
                    'deadzone': 0.05,
                    'autorepeat_rate': 20.0,
                }],
                remappings=[('/joy', '/stage_1/joy')],
            )
        )

    if os.path.exists('/dev/input/js1'):
        nodes.append(
            Node(
                package='joy',
                executable='joy_node',
                name='joy_stage_2',
                output='log',
                parameters=[{
                    'device_id': 1,
                    'deadzone': 0.05,
                    'autorepeat_rate': 20.0,
                }],
                remappings=[('/joy', '/stage_2/joy')],
            )
        )

    nodes.append(
        Node(
            package='carmy_joystick_mapper',
            executable='joystick_mapper_node',
            name='dual_joystick_mapper',
            output={'stdout': 'log', 'stderr': 'screen'},
        )
    )
    
    nodes.append(
        Node(
            package='carmy_arm_controller',
            executable='arm_controller_node',
            name='dual_arm_controller',
            output={'stdout': 'log', 'stderr': 'screen'},
        )
    )
    
    nodes.append(
        Node(
            package='carmy_motor_controller',
            executable='rs_motor_ros2_node',
            name='dual_motor_controller',
            output={'stdout': 'log', 'stderr': 'screen'},
        )
    )

    return LaunchDescription(nodes)