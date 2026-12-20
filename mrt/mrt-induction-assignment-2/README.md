Dhruv Mishra completed Assignment 2 using ROS 2 Jazzy and Gazebo Harmonic. The results and video links are in REPORT.md.

Open mrt/mrt-induction-assignment-2 and run source /opt/ros/jazzy/setup.bash && colcon build once. In each terminal, open the same folder and run source install/setup.bash before starting. Use a separate ROS domain from any hardware and stop each task before starting the next.

For Task 1, run ros2 launch rover_basics bringup.launch.py in one terminal. In another, switch to manual mode with ros2 service call /set_mode rover_interfaces/srv/SetMode "{mode: MANUAL}" and check it with ros2 topic echo /mode --once. Run ros2 param set /battery_node drain_rate 5.0 and watch the battery level with ros2 topic echo /battery.

For Task 2, run ros2 launch rover_gazebo display.launch.py to view the rover in RViz. Close RViz and stop the launch before driving.

Start Gazebo with ros2 launch rover_gazebo simulation.launch.py render_engine:=ogre and wait for the rover to appear. In another terminal, run ros2 run teleop_twist_keyboard teleop_twist_keyboard and press i to drive forward or k to stop.

For C1 and C2, run ros2 run rover_brain health_node in one terminal and ros2 run rover_brain mode_server in another. With the server in IDLE, run python3 rover_brain/checks/safety.py in a third terminal. The nine checks end in SAFE. Restart just the mode server, then request autonomous mode with ros2 service call /set_mode rover_interfaces/srv/SetMode "{mode: AUTONOMOUS}" to test the health check.

For C3, run unshare -Urn bash rover_brain/checks/loss.sh on Linux with Fast DDS, iproute2 and user namespaces enabled. The script applies 10% packet loss only inside a temporary network.

For C4, follow rover_power_guard/README.md to check how the rover slows down as the battery drains.

For C5, start a fresh simulation with ros2 launch rover_gazebo simulation.launch.py render_engine:=ogre pose_odom:=true and wait for the rover to appear. In another terminal, run ros2 run rover_brain waypoint_driver to drive a square.

To run the package tests and see the results, use colcon test && colcon test-result --verbose.
