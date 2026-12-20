from setuptools import find_packages, setup

package_name = 'rover_basics'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/bringup.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='dhruv-mishra',
    maintainer_email='26b3928@iitb.ac.in',
    description='Battery publisher and mode service for the rover',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'battery = rover_basics.battery_node:main',
            'mode = rover_basics.mode_server:main',
        ],
    },
)
