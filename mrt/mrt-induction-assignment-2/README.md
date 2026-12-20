# MRT ROS 2 assignment

Dhruv Mishra · ROS 2 Jazzy and Gazebo Harmonic

Run from the assignment directory. Source the setup scripts in every new terminal.
Each block below uses separate terminals for long-running processes. Stop the
previous exercise first, especially other publishers on /cmd_vel and /battery.

```bash
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
colcon test
colcon test-result --verbose
```

## Tasks 1 and 2

```bash
ros2 launch rover_basics bringup.launch.py
ros2 service call /set_mode rover_interfaces/srv/SetMode "{mode: MANUAL}"
ros2 param set /battery_node drain_rate 5.0
ros2 topic echo /battery
ros2 topic echo /mode
```

```bash
ros2 launch rover_gazebo display.launch.py
ros2 launch rover_gazebo simulation.launch.py render_engine:=ogre
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

## C1 and C2

```bash
ros2 run rover_brain health_node
ros2 run rover_brain mode_server
ros2 service call /set_mode rover_interfaces/srv/SetMode "{mode: AUTONOMOUS}"
```

Restart the mode server in IDLE before the nine checks. Keep the health node
running. The test supplies battery and velocity input. Use a separate ROS domain
from any actual hardware. Do not run the Task 1 battery or mode server.

```bash
python3 rover_brain/checks/safety.py
```

## C3

This Linux test needs iproute2, Fast DDS and user namespaces. It runs netem
only on the private loopback device. The subscriber uses a separate temporary
shared-memory mount. The script removes packet loss before the mismatch run.

```bash
unshare -Urn bash rover_brain/checks/loss.sh
```

## C4

The supplied [power guard](https://github.com/omeganebula4/rover_power_guard/tree/c44bcce76387190a9f4e0370fe0cf5b3fc2629cf)
is included as a separate corrected ROS package. Start the observer just before launch.

```bash
python3 rover_brain/checks/guard.py
ros2 launch rover_power_guard bringup.launch.py
```

## C5

Start a fresh simulation. Wait for entity creation before starting the driver.
The pose option uses Gazebo model odometry on /odom and leaves the wheel
estimate on Gazebo /wheel_odom. Without the option, Task 2 uses wheel odometry.

```bash
ros2 launch rover_gazebo simulation.launch.py render_engine:=ogre pose_odom:=true
ros2 run rover_brain waypoint_driver
```

Results and recordings are linked in [REPORT.md](REPORT.md).
