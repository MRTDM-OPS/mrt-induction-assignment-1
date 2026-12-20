"""Bring-up launch file: starts every node of the rover_power_guard package."""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    """Describe the four nodes that make up the package."""
    # Simulated battery that drains over time.
    battery_sensor = Node(
        package='rover_power_guard',
        executable='battery_sensor',
        name='battery_sensor',
        output='screen',
    )

    # Converts the battery level into an OK / WARN / CRITICAL status.
    health_monitor = Node(
        package='rover_power_guard',
        executable='health_monitor',
        name='health_monitor',
        output='screen',
    )

    # Pretend driver that always asks to drive forward.
    fake_operator = Node(
        package='rover_power_guard',
        executable='fake_operator',
        name='fake_operator',
        output='screen',
    )

    # Scales the driver's commands according to the health status.
    speed_limiter = Node(
        package='rover_power_guard',
        executable='speed_limiter',
        name='speed_limiter',
        output='screen',
    )

    return LaunchDescription([
        battery_sensor,
        health_monitor,
        fake_operator,
        speed_limiter,
    ])
