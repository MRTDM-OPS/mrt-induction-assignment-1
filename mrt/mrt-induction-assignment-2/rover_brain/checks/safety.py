import time
import rclpy
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32, String
from rover_interfaces.srv import SetMode

rclpy.init()
n = rclpy.create_node('safety_checks')
battery = n.create_publisher(Float32, '/battery', 10)
cmd = n.create_publisher(Twist, '/cmd_vel', 10)
client = n.create_client(SetMode, '/set_mode')
modes, stops, failures = [], [], []
clock = time.monotonic
n.create_subscription(String, '/mode', lambda msg: modes.append(msg.data), 10)
n.create_subscription(Twist, '/cmd_vel', lambda msg: stops.append(clock()) if msg == Twist() else None, 10)
drive = False
level = 50.0
velocity = Twist()
velocity.linear.x = 0.2
last = 0.0


def step():
    global last
    if drive:
        last = clock()
        cmd.publish(velocity)
    battery.publish(Float32(data=level))


def spin(seconds):
    end = clock() + seconds
    while clock() < end:
        rclpy.spin_once(n, timeout_sec=0.005)


def request(mode):
    f = client.call_async(SetMode.Request(mode=mode))
    rclpy.spin_until_future_complete(n, f, timeout_sec=5)
    if not f.done():
        raise SystemExit(f'/set_mode timed out requesting {mode}')
    spin(0.12)
    return f.result().success


def check(test, mode, ok, extra=''):
    observed = modes[-1] if modes else "no mode received"
    passed = observed == mode and ok
    if not passed:
        failures.append(test)
    print(test, 'PASS' if passed else 'FAIL', '/mode =', observed, extra, flush=True)


if not client.wait_for_service(timeout_sec=8):
    raise SystemExit('/set_mode unavailable')
n.create_timer(0.1, step)
spin(1)
drive = True
check('T1', 'MANUAL', request('MANUAL'), 'IDLE -> MANUAL')
check('T2', 'MANUAL', not request('IDLE'), 'IDLE rejected')
check('T3', 'MANUAL', not request('FLY'), 'FLY rejected')
drive = False
spin(0.8)
delay = stops[0] - last if stops else float('inf')
check('T4', 'SAFE', len(stops) == 1 and delay <= 0.5,
      f'{len(stops)} zero Twist, {delay*1000:.2f} ms from last send')
if not request('IDLE') or not request('AUTONOMOUS'):
    raise SystemExit('Could not enter AUTONOMOUS for T5')
spin(5)
check('T5', 'AUTONOMOUS', True, '5 s without velocity')
level = 8.0
spin(0.4)
check('T6', 'SAFE', True, 'battery 8%')
level = 12.0
spin(0.4)
check('T7', 'SAFE', not request('IDLE'), 'battery 12%, IDLE rejected')
level = 50.0
spin(0.4)
check('T8', 'IDLE', request('IDLE'), 'battery 50%, IDLE accepted')
if not request('SAFE'):
    raise SystemExit('Could not enter SAFE for T9')
check('T9', 'SAFE', not request('MANUAL'), 'MANUAL rejected')
n.destroy_node()
rclpy.shutdown()
if failures:
    raise SystemExit('Failed checks: ' + ', '.join(failures))
