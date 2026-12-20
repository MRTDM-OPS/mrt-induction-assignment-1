# rover_power_guard

`rover_power_guard` is a small ROS 2 package that implements a
**battery-aware speed limiter** for a rover. A simulated battery drains over
time, a monitor turns the battery level into a health status, and a limiter
slows the rover down (and finally stops it) as the status gets worse.

**The package does not behave as described below.** Your job is to find out
why, and to make it behave as specified.

---

## Build and run


```bash
# 1. Put the package in your workspace
cd src/
git clone https://github.com/omeganebula4/rover_power_guard.git
cd ..

# 2. Build (in workspace directory)
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install

# 3. Run
source install/setup.bash
ros2 launch rover_power_guard bringup.launch.py
```

Remember to `source install/setup.bash` in every new terminal you use for
inspection.

---

## Intended behaviour (the specification)

### Nodes

| Node             | What it does                                                                                              | Topics                                                   | Parameters (default)                         |
|------------------|-----------------------------------------------------------------------------------------------------------|----------------------------------------------------------|----------------------------------------------|
| `battery_sensor` | Publishes a draining battery percentage at 2 Hz, starting at 100.                                         | publishes `/battery` (`std_msgs/Float32`)                | `drain_rate` = 2.0 (% per second)            |
| `health_monitor` | Remembers the latest battery value (initially 100.0). Once per second it publishes `OK`, `WARN` or `CRITICAL`. | subscribes `/battery`; publishes `/health_status` (`std_msgs/String`) | `warn_level` = 30, `critical_level` = 15     |
| `fake_operator`  | Pretends to be a driver: publishes a constant forward command at 10 Hz (`linear.x = 0.4`).                | publishes `/cmd_vel_raw` (`geometry_msgs/Twist`)         | none                                         |
| `speed_limiter`  | Scales every incoming command by the latest status: `OK` ×1.0, `WARN` ×0.5, `CRITICAL` ×0.0. Until a status has arrived it outputs 0.0 (fail-safe). | subscribes `/cmd_vel_raw`, `/health_status`; publishes `/cmd_vel` (`geometry_msgs/Twist`) | none |

### Expected timeline

Times are counted from the moment the nodes start, and are approximate
(about ±1 s).

| Time    | Battery  | `/health_status` | `/cmd_vel` `linear.x` |
|---------|----------|------------------|-----------------------|
| 0 s     | 100      | `OK`             | 0.4                   |
| ~36 s   | below 30 | `WARN`           | 0.2                   |
| ~43 s   | below 15 | `CRITICAL`       | 0.0                   |

---

## Your task

1. Launch the package and compare what you observe with the specification
   above.
2. Find **every** reason why the behaviour does not match.
3. Change the package so that it matches the specification.

You may edit any file in the package. Do not change the intended behaviour,
the topic names, or the default parameter values listed above.
