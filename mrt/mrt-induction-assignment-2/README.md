I’m Dhruv Mishra. I used ROS 2 Jazzy and Gazebo Harmonic. I’ve included the test results and links to both videos in REPORT.md.

From mrt/mrt-induction-assignment-2, run source /opt/ros/jazzy/setup.bash && colcon build once. Run source install/setup.bash in that folder in every terminal, including the one used for the build. Use the same ROS domain in all terminals and keep it separate from any hardware. Stop each task before starting the next.

For Task 1, run ros2 launch rover_basics bringup.launch.py in one terminal. In another, switch to manual mode with ros2 service call /set_mode rover_interfaces/srv/SetMode "{mode: MANUAL}" and check it with ros2 topic echo /mode --once. Run ros2 param set /battery_node drain_rate 5.0 and watch the battery level with ros2 topic echo /battery.

For Task 2, run ros2 launch rover_gazebo display.launch.py to view the rover in RViz. Close RViz and stop the launch before driving.

Start Gazebo with ros2 launch rover_gazebo simulation.launch.py render_engine:=ogre and wait for the rover to appear. In another terminal, run ros2 run teleop_twist_keyboard teleop_twist_keyboard and press i to drive forward or k to stop.

For C1 and C2, make sure the Task 1 nodes have stopped. Start the health node with ros2 run rover_brain health_node in one terminal and the mode server with ros2 run rover_brain mode_server in another.

Test C2 first while the server is in IDLE. In a third terminal, run python3 rover_brain/checks/safety.py to check all nine cases. The last test leaves the server in SAFE.

For C1, restart only the mode server so it starts in IDLE again. In the third terminal, request autonomous mode with ros2 service call /set_mode rover_interfaces/srv/SetMode "{mode: AUTONOMOUS}" and check that the response says success=True.

For C3, run unshare -Urn bash rover_brain/checks/loss.sh on Linux with Fast DDS, iproute2 and user namespaces enabled. The script applies 10% packet loss only inside a temporary network.

For C4, follow rover_power_guard/README.md to check how the speed limit changes as the battery drains.

For C5, start a fresh simulation with ros2 launch rover_gazebo simulation.launch.py render_engine:=ogre pose_odom:=true and wait for the rover to appear. In another terminal, run ros2 run rover_brain waypoint_driver to drive a square.

To run the package tests and see the results, use colcon test && colcon test-result --verbose.
