import os
import subprocess
import tempfile

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction,
                            TimerAction)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('pose_odom', default_value='false'),
        OpaqueFunction(function=simulation),
    ])


def simulation(context):

    description_pkg = get_package_share_directory('rover_description')
    gazebo_pkg = get_package_share_directory('rover_gazebo')
    ros_gz_pkg = get_package_share_directory('ros_gz_sim')

    xacro_file = os.path.join(description_pkg, 'urdf', 'rover.xacro')
    world_file = os.path.join(gazebo_pkg, 'worlds', 'mars.sdf')
    urdf_file = os.path.join(tempfile.gettempdir(), 'mrt_rover.urdf')

    subprocess.run(
        ['xacro', xacro_file, '-o', urdf_file,
         'pose_odom:=' + LaunchConfiguration('pose_odom').perform(context)],
        check=True
    )

    with open(urdf_file, 'r') as f:
        robot_description = f.read()

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_pkg, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={
            'gz_args': [
                '-r --render-engine ', LaunchConfiguration('render_engine'), ' ', world_file
            ]
        }.items()
    )

    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-world', 'mars',
            '-file', urdf_file,
            '-name', 'mrt_rover',
            '-z', '0.18'
        ],
        output='screen'
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'
        ],
        output='screen'
    )

    state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True
        }],
        output='screen'
    )

    return [
        DeclareLaunchArgument('render_engine', default_value='ogre2'),
        gazebo,
        bridge,
        state_publisher,
        TimerAction(period=3.0, actions=[spawn_robot])
    ]
