For C4, I fixed the supplied omeganebula4/rover_power_guard package. You can test it here without Gazebo or a separate download.

Build Assignment 2 as described in the main README. Open two terminals in mrt/mrt-induction-assignment-2 and run source install/setup.bash in both.

Run python3 rover_brain/checks/guard.py in the first terminal, then immediately run ros2 launch rover_power_guard bringup.launch.py in the second.

The first terminal prints the elapsed time, battery percentage, status and forward speed requested on /cmd_vel. Look for OK at 0.4 m/s, WARN below 30% at 0.2 m/s and CRITICAL below 15% at 0 m/s.

When the check finishes, press Ctrl+C in the second terminal to stop the four nodes.
