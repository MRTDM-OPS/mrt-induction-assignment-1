from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    coolness = ParameterValue(LaunchConfiguration('robo_cool_scale'), value_type=float)
    return LaunchDescription([
        DeclareLaunchArgument('robo_cool_scale', default_value='2.0'),
        DeclareLaunchArgument('battery_enable', default_value='true'),
        DeclareLaunchArgument('mode_server_enable', default_value='true'),
        Node(
            package='rover_basics',
            executable='battery',
            condition=IfCondition(LaunchConfiguration('battery_enable')),
            output='screen',
        ),
        Node(
            package='rover_basics',
            executable='mode',
            name='mode_server',
            parameters=[{'rover_coolness': coolness}],
            condition=IfCondition(LaunchConfiguration('mode_server_enable')),
            output='screen',
        ),
    ])
