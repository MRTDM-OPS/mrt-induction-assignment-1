from setuptools import setup

name = 'rover_brain'
setup(
    name=name, version='0.1.0', packages=[name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + name]),
        ('share/' + name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    entry_points={'console_scripts': [
        f'{node} = rover_brain.{node}:main' for node in
        ('health_node', 'mode_server', 'counter_pub', 'counter_sub', 'waypoint_driver')
    ]},
)
