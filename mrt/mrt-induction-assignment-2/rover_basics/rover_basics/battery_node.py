from rcl_interfaces.msg import SetParametersResult
import rclpy
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.duration import Duration
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
from rclpy.parameter import Parameter
from rclpy.qos import QoSDurabilityPolicy, QoSProfile
from std_msgs.msg import Float32


class BatteryEmpty(Exception):
    pass


class BatteryNode(Node):

    def __init__(self):
        super().__init__('battery_node')
        self.add_on_set_parameters_callback(self.parameter_callback)
        self.declare_parameter('drain_rate', 1.0)
        self.battery = 100.0
        qos = QoSProfile(
            depth=10,
            durability=QoSDurabilityPolicy.TRANSIENT_LOCAL,
            lifespan=Duration(seconds=3.0),
            liveliness_lease_duration=Duration(seconds=100.0),
        )
        self.publisher_ = self.create_publisher(Float32, 'battery', qos)
        self.group = ReentrantCallbackGroup()
        self.pub_timer = self.create_timer(0.5, self.timer_callback, self.group)
        self.drain_timer = self.create_timer(10.0, self.drain_battery, self.group)

    def timer_callback(self):
        self.publisher_.publish(Float32(data=self.battery))

    def drain_battery(self):
        self.battery -= self.get_parameter('drain_rate').value
        if self.battery <= 0.0:
            self.battery = 0.0
            self.timer_callback()
            raise BatteryEmpty()

    def parameter_callback(self, params):
        for param in params:
            if param.name == 'drain_rate' and (
                param.type_ != Parameter.Type.DOUBLE or not 0.0 < param.value <= 5.0
            ):
                return SetParametersResult(
                    successful=False, reason='drain_rate must be a double in (0, 5]'
                )
        return SetParametersResult(successful=True)


def main(args=None):
    rclpy.init(args=args)
    executor = MultiThreadedExecutor(num_threads=2)
    node = BatteryNode()
    executor.add_node(node)
    try:
        executor.spin()
    except BatteryEmpty:
        node.get_logger().info('Battery empty')
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        executor.shutdown()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
