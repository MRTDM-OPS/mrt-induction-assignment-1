import time
import rclpy
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32, String
from rclpy.qos import qos_profile_sensor_data

rclpy.init()
n = rclpy.create_node('guard_observer')
latest = {}
for topic, typ in [('battery', Float32), ('health_status', String), ('cmd_vel', Twist)]:
    n.create_subscription(typ, topic, lambda msg, t=topic: latest.update({t: msg}),
                          qos_profile_sensor_data)
start = time.monotonic()
seen = []
while time.monotonic() - start < 53:
    rclpy.spin_once(n, timeout_sec=0.1)
    if len(latest) != 3:
        continue
    status = latest['health_status'].data
    speed = latest['cmd_vel'].linear.x
    if speed == {'OK': 0.4, 'WARN': 0.2, 'CRITICAL': 0.0}[status] and status not in seen:
        print(round(time.monotonic()-start, 2), latest['battery'].data, status, speed, flush=True)
        seen.append(status)
        if status == 'CRITICAL':
            break
assert seen == ['OK', 'WARN', 'CRITICAL']
n.destroy_node()
rclpy.shutdown()
