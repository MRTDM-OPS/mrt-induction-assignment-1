I called /set_mode with MANUAL. The service replied with success=True and “mode changed to MANUAL”. /mode published MANUAL.

The battery level first dropped from 100% to 99%. Over the next 10 seconds I received 20 readings of 99.0 on /battery. I set drain_rate to 5.0 on /battery_node while it was running and the next drop was from 99% to 94%.

![task1](media/task1.png)

I used one Xacro wheel macro four times. The body is 0.6 m long and 0.4 m wide, and each wheel has a radius of 0.1 m. I checked the model in RViz with base_link as the fixed frame.

I then ran simulation.launch.py with render_engine:=ogre. This started the Mars world with three boulders, spawned the same rover and connected the ROS topics to Gazebo. The default renderer crashed on the virtual display, so I used Ogre for this run.

![rviz](media/rviz.png)

![gazebo](media/gazebo.png)

When I pressed i, /odom showed a forward speed of 0.50 m/s. I used u to turn towards a boulder, then k to stop. I backed up with the comma key at −0.50 m/s and turned right with l. After the final stop both speeds were zero. The last odometry reading was x = 2.559 m and y = −0.203 m.

[Watch the Gazebo driving video](https://drive.google.com/file/d/1HdRd9fPAwDRj154EwahM-yzzH9haMEQY/view?usp=drivesdk)

When I press i, teleop_twist_keyboard publishes a geometry_msgs/msg/Twist on /cmd_vel. The ros_gz_bridge node runs parameter_bridge and sends a gz.msgs.Twist on Gazebo’s /cmd_vel. The gz::sim::systems::DiffDrive plugin listens there. For straight motion it drives both left joints and both right joints at the same speed.

![task2](media/task2.png)

/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist

The ] sends the velocity command from ROS to Gazebo on /cmd_vel.

/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry

The [ sends the rover’s position, orientation and speed from Gazebo to ROS on /odom.

/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock

The [ sends simulation time from Gazebo to ROS on /clock.

robot_state_publisher reads the URDF and publishes fixed transforms on /tf_static. For the wheels it uses /joint_states to update /tf. Without those transforms RViz wouldn’t know where the wheels sit relative to the body.

If I pause Gazebo, my laptop clock keeps ticking. With use_sim_time enabled, robot_state_publisher follows /clock instead. Otherwise the timestamps can disagree and RViz might ask for a transform that’s too old or hasn’t happened yet.

Only /clock, /cmd_vel and /odom showed up on both sides. Those were the three topics I bridged. The Mars world topics stayed in Gazebo and /robot_description stayed in ROS.

```text
ros2 topic list           gz topic -l
/clock                    /clock
/cmd_vel                  /cmd_vel
/joint_states             /gazebo/resource_paths
/odom                     /model/mrt_rover/tf
/parameter_events         /odom
/robot_description        /stats
/rosout                   /world/mars/clock
/tf                       /world/mars/dynamic_pose/info
/tf_static                /world/mars/pose/info
                          /world/mars/scene/deletion
                          /world/mars/scene/info
                          /world/mars/state
                          /world/mars/stats
                          /model/mrt_rover/enable
                          /world/mars/light_config
                          /world/mars/material_color
```

[Battery and mode output](media/basics.txt) · [Bridge and odometry output](media/drive.txt)

For C1, I called /set_mode with AUTONOMOUS. The health node printed “Self check passed” but my terminal was still waiting when the five-second timeout ended the call. The delay was in the mode server.

The only executor thread was inside the service callback waiting for the reply. That same thread had to process the reply before the callback could finish. I used call_async and awaited the future, with the client and service in different callback groups. With that change, the same request returned success=True after the health check passed.

![c1](media/c1.png)

[c1-before](media/c1-before.txt) · [c1-after](media/c1-after.txt)

For C2, I started in IDLE with a fake battery at 50%. I sent velocity commands at 10 Hz for the manual tests. Any mode can enter SAFE and a battery reading below 10% forces it. Getting back to IDLE from SAFE needs more than 15%.

![c2-states](media/c2-states.png)

My first T4 run produced two zero Twist messages. The first arrived after 516.82 ms, outside the 500 ms limit. I had started the C1 and C2 servers in the same domain without confirming the first had exited. With one server I saw commands being processed in bursts and a stop took 661.77 ms. I replaced the threaded wait with an asynchronous check and made the watchdog run every 5 ms. I set the trigger to 490 ms of silence to leave 10 ms for scheduling and delivery. On the final run I saw one zero Twist 492.18 ms after the last command. The rover switched to SAFE and all nine checks passed.

| Test | Observation | Result |
|---|---|---|
| T1 IDLE to MANUAL|Accepted, MANUAL | Pass |
| T2 MANUAL to IDLE|Rejected, still MANUAL | Pass |
| T3 Request FLY|Rejected, still MANUAL | Pass |
| T4 Stop velocity commands|SAFE, one zero Twist after 492.18 ms | Pass |
| T5 No commands for 5 s in AUTONOMOUS|Stayed AUTONOMOUS | Pass |
| T6 Battery 8% in AUTONOMOUS|Switched to SAFE | Pass |
| T7 SAFE to IDLE at 12%|Rejected, still SAFE | Pass |
| T8 SAFE to IDLE at 50%|Accepted, IDLE | Pass |
| T9 SAFE to MANUAL|Rejected, still SAFE | Pass |

![c2](media/c2.png)

[First watchdog screenshot](media/c2-first.png) · [c2](media/c2.txt) · [c2-first](media/c2-first.txt) · [c2-trace](media/c2-trace.txt) · [c2-nodes](media/c2-nodes.txt)

For C3, I expected 3,000 messages at 100 Hz over 30 seconds. My guess was around 300 missing for BEST_EFFORT and close to zero for RELIABLE, because it retries.

With 10% loss enabled, both runs still received all 3,000 messages. I checked tc -s qdisc show dev lo and the drop count had gone up from 201 to 429 during the BEST_EFFORT run. The drop count was for the whole interface, so it didn’t tell me whether any of those packets carried /counter messages. [First run](media/c3-first.txt)

Both nodes were on the same laptop. Fast DDS can pass messages through shared memory, which would skip the loopback interface where I’d set up packet loss. That would explain why the counter showed no gaps.

After I separated the shared memory mounts, the subscriber received no messages. I switched Fast DDS to UDP, disabled data sharing and set discovery to SUBNET. I ran both nodes in a private network namespace with only the loopback interface active. I counted gaps 30 seconds after the first message arrived.

| QoS | Sent | Received at 30 s | Missing at 30 s |
|---|---:|---:|---:|
| RELIABLE | 3000 | 2718 | 282 |
| BEST_EFFORT | 3000 | 2680 | 320 |

The first gaps in BEST_EFFORT were at 12, 35 and 38. RELIABLE had no gaps up to 2,718, but nothing after that had arrived by the deadline. That looked like a backlog, so I repeated the reliable test and left time for retries after taking the 30-second reading.

On the repeat, RELIABLE had 2,928 samples at 30 s and 2,999 after up to 12 s for recovery. So 71 arrived late and one was still missing. Retries helped but didn’t guarantee delivery by the deadline.

When I paired a BEST_EFFORT publisher with a RELIABLE subscriber, I got no data. ros2 topic info /counter -v showed the incompatible reliability settings. The publisher couldn’t give the guarantee the subscriber requested.

[c3-prediction](media/c3-prediction.txt) · [c3-isolated](media/c3-isolated.txt) · [c3-loopback](media/c3-loopback.txt) · [c3-recovery](media/c3-recovery.txt)

For C4, I ran ros2 launch rover_power_guard bringup.launch.py. The battery was publishing but there was no speed output on /cmd_vel. I checked the battery, the clock and the topic names.

1. ros2 topic info /battery -v showed BEST_EFFORT on the sensor and RELIABLE on the monitor. This meant the monitor never got a new battery value. I used qos_profile_sensor_data for its subscription too.

2. ros2 topic echo /health_status gave nothing for three seconds. ros2 param get /health_monitor use_sim_time returned True and ros2 topic info /clock showed zero publishers. The timer was waiting on a clock that wasn’t running. I removed the simulation time override from the launch file.

3. ros2 node list showed /rover/speed_limiter. ros2 node info /rover/speed_limiter showed that even its inputs were under /rover, while ros2 topic list showed the real inputs at the root. I removed the extra namespace so the limiter received /cmd_vel_raw and /health_status and published on /cmd_vel.

I timed the test from the moment I started the observer. At 1.28 s, the battery was at 99%, the status was OK and /cmd_vel requested 0.4 m/s. At 36.28 s, I saw WARN at 29% and the command dropped to 0.2 m/s. At 44.28 s, I saw CRITICAL at 13% and the command dropped to zero.

[c4-before](media/c4-before.txt) · [c4-after](media/c4-after.txt)

For C5, I subtracted the current /odom position from the next target. I got yaw from the quaternion and used atan2(dy, dx) for the direction I wanted. Wrapping the difference with atan2(sin(error), cos(error)) keeps the turn between −π and π.

If the point is behind the rover, driving ahead makes the distance grow. I kept the forward speed at zero until the absolute heading error was below 0.25 rad. I multiplied the signed heading error by 2.5 and limited the turn rate to ±1 rad/s. Once aligned, I used 1.5 times the remaining distance for forward speed, capped at 0.5 m/s. That slowed the rover down near each corner.

The first run looked fine in the wheel odometry log but the rover was visibly off course. The wheels skid during turns. I used pose_odom:=true so Gazebo publishes the model’s pose on /odom and keeps wheel odometry on the Gazebo topic /wheel_odom. I only bridged /odom for position feedback. The existing boulders were clear of the route.

The four targets and the actual readings in metres were (2, 0) → (1.883, 0.000), (2, 2) → (2.005, 1.884), (0, 2) → (0.118, 2.005) and (0, 0) → (−0.004, 0.118). The largest error was 0.118 m, within the 0.2 m limit. After braking the rover stopped at (−0.004, 0.115), about 11.5 cm from the start.

[c5-wheel](media/c5-wheel.txt) · [c5](media/c5.txt)

[Watch the full autonomous square run](https://drive.google.com/file/d/19P82xj9yXFIaUDK4BoprDXE08kCVjICl/view?usp=drivesdk)
