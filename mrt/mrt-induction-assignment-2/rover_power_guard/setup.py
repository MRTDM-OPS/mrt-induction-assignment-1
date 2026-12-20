"""Build/installation script for the rover_power_guard ament_python package."""

import os
from glob import glob

from setuptools import find_packages, setup

package_name = 'rover_power_guard'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        # Register the package with the ament index so ROS can find it.
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Install all launch files so `ros2 launch` can see them.
        (os.path.join('share', package_name, 'launch'),
         glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Course Staff',
    maintainer_email='staff@example.com',
    description='Battery-aware speed limiter used for the C4 bug-hunt exercise.',
    license='Apache-2.0',
    entry_points={
        # Each line becomes an executable: `ros2 run rover_power_guard <name>`.
        'console_scripts': [
            'battery_sensor = rover_power_guard.battery_sensor:main',
            'health_monitor = rover_power_guard.health_monitor:main',
            'fake_operator = rover_power_guard.fake_operator:main',
            'speed_limiter = rover_power_guard.speed_limiter:main',
        ],
    },
)
