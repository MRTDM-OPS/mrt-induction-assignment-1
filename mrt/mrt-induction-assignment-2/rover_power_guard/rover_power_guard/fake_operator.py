"""fake_operator: stands in for a human driver.

Publishes:
    /cmd_vel_raw (geometry_msgs/Twist)  constant forward command at 10 Hz
"""

from geometry_msgs.msg import Twist
import rclpy
from rclpy.node import Node

PUBLISH_PERIOD_S = 0.1  # 10 Hz
FORWARD_SPEED = 0.4     # m/s


class FakeOperator(Node):
    """Keeps requesting the same forward speed, forever."""

    def __init__(self):
        """Create the publishers, subscribers, timers and parameters."""
        super().__init__('fake_operator')
        self.pub = self.create_publisher(Twist, 'cmd_vel_raw', 10)
        self.timer = self.create_timer(PUBLISH_PERIOD_S, self.publish_command)

    def publish_command(self):
        """Publish one forward velocity command."""
        msg = Twist()
        msg.linear.x = FORWARD_SPEED
        self.pub.publish(msg)


def main(args=None):
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init(args=args)
    node = FakeOperator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
