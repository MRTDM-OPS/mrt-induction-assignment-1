# MRT induction assignment 2

Dhruv Mishra · ROS 2 Jazzy · Gazebo Harmonic

[Report and test results](REPORT.md) · [Keyboard drive](https://drive.google.com/file/d/1HdRd9fPAwDRj154EwahM-yzzH9haMEQY/view) · [Autonomous square](https://drive.google.com/file/d/19P82xj9yXFIaUDK4BoprDXE08kCVjICl/view)

Run these from `mrt/mrt-induction-assignment-2`. Build once with `source /opt/ros/jazzy/setup.bash && colcon build`.

In each terminal, run `source install/setup.bash`. Use a separate ROS domain from any hardware. Stop the previous task before starting the next one.

## Battery and mode

```bash
ros2 launch rover_basics bringup.launch.py
```

In another terminal, change the mode and battery drain rate.

```bash
ros2 service call /set_mode rover_interfaces/srv/SetMode "{mode: MANUAL}"
ros2 topic echo /mode --once
ros2 param set /battery_node drain_rate 5.0
ros2 topic echo /battery
```

## Rover

To see the model in RViz, run `ros2 launch rover_gazebo display.launch.py`.

For the keyboard drive, run one command per terminal. Wait for the rover to spawn before driving. Press `i` to go forward and `k` to stop.

```bash
ros2 launch rover_gazebo simulation.launch.py render_engine:=ogre
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

## Task 3

<details>
<summary>C1 and C2 · Health check and safety modes</summary>

Start these in separate terminals.

```bash
ros2 run rover_brain health_node
ros2 run rover_brain mode_server
```

In a third terminal, run the nine safety checks first so the server starts in IDLE.

```bash
python3 rover_brain/checks/safety.py
```

The checks finish in SAFE. Restart just the mode server before testing the health check.

```bash
ros2 service call /set_mode rover_interfaces/srv/SetMode "{mode: AUTONOMOUS}"
```

</details>

<details>
<summary>C3 · Packet loss</summary>

This uses Fast DDS, iproute2 and Linux user namespaces. The 10% loss applies only inside the temporary network namespace.

```bash
unshare -Urn bash rover_brain/checks/loss.sh
```

</details>

<details>
<summary>C4 · Battery speed limiter</summary>

Start the observer and immediately launch the [power guard](rover_power_guard/) in another terminal. The speed should drop from 0.4 to 0.2 m/s and then to zero.

```bash
python3 rover_brain/checks/guard.py
ros2 launch rover_power_guard bringup.launch.py
```

</details>

<details>
<summary>C5 · Autonomous square</summary>

Start a fresh simulation. Once the rover appears, run the driver in another terminal. The driver uses Gazebo pose feedback on `/odom` because the wheels slip during turns.

```bash
ros2 launch rover_gazebo simulation.launch.py render_engine:=ogre pose_odom:=true
ros2 run rover_brain waypoint_driver
```

</details>

For the package tests, run `colcon test && colcon test-result --verbose`.
