import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger


class HealthNode(Node):
    def __init__(self):
        super().__init__('health_node')
        self.create_service(Trigger, '/self_check', self.on_check)

    def on_check(self, request, response):
        self.get_logger().info('Self check passed')
        response.success = True
        response.message = 'all systems ok'
        return response


def main():
    rclpy.init()
    node = HealthNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
