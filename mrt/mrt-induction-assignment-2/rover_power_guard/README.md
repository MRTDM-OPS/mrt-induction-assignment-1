For C4, use the copy of omeganebula4/rover_power_guard in this folder. It simulates the battery drain, so you can check the speed limit without Gazebo.

Build Assignment 2 as described in the main README. Open two terminals in mrt/mrt-induction-assignment-2 and run source install/setup.bash in both.

Run python3 rover_brain/checks/guard.py in the first terminal, then immediately run ros2 launch rover_power_guard bringup.launch.py in the second.

Watch the first terminal for the battery level, status and speed. The speed starts at 0.4 m/s. Below 30% battery, the status changes to WARN and the speed drops to 0.2 m/s. Below 15%, the status changes to CRITICAL and the rover stops.

When the check finishes, press Ctrl+C in the second terminal to stop the simulation.
