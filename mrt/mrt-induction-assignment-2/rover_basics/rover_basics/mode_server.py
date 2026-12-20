import sys

import rclpy
from rclpy.duration import Duration
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import QoSDurabilityPolicy, QoSProfile
from rclpy.utilities import remove_ros_args
from rover_interfaces.srv import SetMode
from std_msgs.msg import String


class MyServer(Node):

    def __init__(self, mode='IDLE'):
        super().__init__('my_server')
        self.mode = mode
        self.declare_parameter('rover_coolness', 2.0)
        self.server_ = self.create_service(SetMode, '/set_mode', self.mode_callback)
        qos = QoSProfile(
            depth=10,
            durability=QoSDurabilityPolicy.TRANSIENT_LOCAL,
            lifespan=Duration(seconds=3.0),
            liveliness_lease_duration=Duration(seconds=100.0),
        )
        self.publisher_ = self.create_publisher(String, 'mode', qos)
        self.mode_timer = self.create_timer(1.0, self.publish_mode)

    def mode_callback(self, request, response):
        self.mode = request.mode
        response.success = True
        response.message = f'mode changed to {self.mode}'
        self.get_logger().info(response.message)
        self.publish_mode()
        return response

    def publish_mode(self):
        self.publisher_.publish(String(data=self.mode))


def main(args=None):
    rclpy.init(args=args)
    positional = remove_ros_args(args=sys.argv if args is None else ['mode', *args])
    state = positional[1] if len(positional) > 1 else 'IDLE'
    node = MyServer(state)
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
