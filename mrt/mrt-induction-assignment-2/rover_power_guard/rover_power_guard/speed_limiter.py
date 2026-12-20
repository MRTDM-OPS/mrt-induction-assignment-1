"""speed_limiter: scales velocity commands according to the health status.

Subscribes:
    /cmd_vel_raw   (geometry_msgs/Twist)  the operator's requested velocity
    /health_status (std_msgs/String)      "OK", "WARN" or "CRITICAL"

Publishes:
    /cmd_vel (geometry_msgs/Twist)  the limited velocity

Scaling: OK -> x1.0, WARN -> x0.5, CRITICAL -> x0.0.
Fail-safe: until a status has been received, the output is zero.
"""

from geometry_msgs.msg import Twist
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

# Speed multiplier for each health status.
SCALE_BY_STATUS = {
    'OK': 1.0,
    'WARN': 0.5,
    'CRITICAL': 0.0,
}


class SpeedLimiter(Node):
    """Forwards operator commands, slowed down according to battery health."""

    def __init__(self):
        """Subscribe to commands and health updates and publish limited commands."""
        super().__init__('speed_limiter')

        # No status received yet -> None (treated as fail-safe stop).
        self.status = None

        self.cmd_sub = self.create_subscription(
            Twist, 'cmd_vel_raw', self.on_command, 10)
        self.status_sub = self.create_subscription(
            String, 'health_status', self.on_status, 10)
        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)

    def on_status(self, msg):
        """Store the newest health status."""
        self.status = msg.data

    def current_scale(self):
        """Return the speed multiplier for the latest status (0.0 if unknown)."""
        if self.status is None:
            return 0.0
        return SCALE_BY_STATUS.get(self.status, 0.0)

    def on_command(self, msg):
        """Scale an incoming command and republish it."""
        scale = self.current_scale()

        limited = Twist()
        limited.linear.x = msg.linear.x * scale
        limited.linear.y = msg.linear.y * scale
        limited.linear.z = msg.linear.z * scale
        limited.angular.x = msg.angular.x * scale
        limited.angular.y = msg.angular.y * scale
        limited.angular.z = msg.angular.z * scale
        self.cmd_pub.publish(limited)


def main(args=None):
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init(args=args)
    node = SpeedLimiter()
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
