import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    params = os.path.join(
        get_package_share_directory('jetbot_motors'),
        'config', 'motor_params.yaml',
    )

    return LaunchDescription([
        Node(
            package='jetbot_motors',
            executable='motors',
            name='jetbot_motors',
            output='screen',
            parameters=[params],
        ),
    ])