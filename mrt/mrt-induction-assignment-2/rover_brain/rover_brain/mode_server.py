import time


from geometry_msgs.msg import Twist
import rclpy
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rover_interfaces.srv import SetMode
from std_msgs.msg import Float32, String
from std_srvs.srv import Trigger


class ModeServer(Node):
    def __init__(self):
        super().__init__('mode_server')
        self.mode = 'IDLE'
        self.battery = None
        self.last_command = 0.0
        self.mode_pub = self.create_publisher(String, '/mode', 10)
        self.stop_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_subscription(Float32, '/battery', self.on_battery, 10)
        self.create_subscription(Twist, '/cmd_vel', self.on_velocity, 10)
        self.create_timer(0.005, self.watchdog)
        self.create_timer(0.2, self.publish_mode)
        # A service may wait for health without blocking its reply or the watchdog.
        self.requests = MutuallyExclusiveCallbackGroup()
        self.replies = MutuallyExclusiveCallbackGroup()
        self.check = self.create_client(Trigger, '/self_check', callback_group=self.replies)
        self.create_service(SetMode, '/set_mode', self.set_mode, callback_group=self.requests)

    def publish_mode(self):
        self.mode_pub.publish(String(data=self.mode))

    def change(self, target):
        self.mode = target
        if target == 'MANUAL':
            self.last_command = time.monotonic()
        if target == 'SAFE':
            self.stop_pub.publish(Twist())
        self.publish_mode()

    def on_battery(self, msg):
        self.battery = msg.data
        if self.battery < 10 and self.mode != 'SAFE':
            self.change('SAFE')

    def on_velocity(self, msg):
        self.last_command = time.monotonic()

    def watchdog(self):
        if self.mode == 'MANUAL' and time.monotonic() - self.last_command >= 0.49:  # 10 ms for timer and transport latency
            self.change('SAFE')

    def allowed(self, target):
        if target == 'SAFE':
            return True
        if self.mode == 'SAFE':
            return target == 'IDLE' and self.battery is not None and self.battery > 15
        return target in {'IDLE': ('MANUAL', 'AUTONOMOUS'),
                          'MANUAL': ('AUTONOMOUS',), 'AUTONOMOUS': ('MANUAL',)}[self.mode]

    async def set_mode(self, req, res):
        target = req.mode
        if not self.allowed(target):
            res.message = f'Rejected {self.mode} to {target}'
            return res
        if target == 'AUTONOMOUS':
            result = None
            if self.check.service_is_ready():
                pending = self.check.call_async(Trigger.Request())
                timeout = self.create_timer(2.0, pending.cancel)
                try:
                    await pending
                    if not pending.cancelled():
                        result = pending.result()
                finally:
                    self.destroy_timer(timeout)
            if result is None or not result.success:
                res.message = 'self check failed or timed out'
                return res
        # Battery or driver state may have changed during the health call.
        if not self.allowed(target):
            res.message = f'Cannot leave {self.mode}'
            return res
        self.change(target)
        res.success = True
        res.message = f'mode is now {target}'
        return res


def main():
    rclpy.init()
    node = ModeServer()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
