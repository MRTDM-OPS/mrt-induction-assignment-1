"""health_monitor: turns the battery level into a health status.

Subscribes:
    /battery (std_msgs/Float32)

Publishes:
    /health_status (std_msgs/String)  "OK", "WARN" or "CRITICAL", at 1 Hz

Parameters:
    warn_level      (float, default 30.0)  below this level -> WARN
    critical_level  (float, default 15.0)  below this level -> CRITICAL
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import Float32, String

STATUS_PERIOD_S = 1.0  # 1 Hz


class HealthMonitor(Node):
    """Remembers the latest battery value and reports a health status."""

    def __init__(self):
        """Create the publishers, subscribers, timers and parameters."""
        super().__init__('health_monitor')

        # Parameters.
        self.declare_parameter('warn_level', 30.0)
        self.declare_parameter('critical_level', 15.0)

        # Latest battery value; assume a full battery until told otherwise.
        self.battery = 100.0

        self.sub = self.create_subscription(
            Float32, 'battery', self.on_battery, qos_profile_sensor_data)
        self.pub = self.create_publisher(String, 'health_status', 10)

        # Publish the status on a fixed 1 Hz timer.
        self.timer = self.create_timer(STATUS_PERIOD_S, self.publish_status)

    def on_battery(self, msg):
        """Store the newest battery reading."""
        self.battery = msg.data

    def classify(self):
        """Map the stored battery value to a status string."""
        warn_level = self.get_parameter('warn_level').value
        critical_level = self.get_parameter('critical_level').value

        if self.battery < critical_level:
            return 'CRITICAL'
        if self.battery < warn_level:
            return 'WARN'
        return 'OK'

    def publish_status(self):
        """Publish the current health status."""
        msg = String()
        msg.data = self.classify()
        self.pub.publish(msg)


def main(args=None):
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init(args=args)
    node = HealthMonitor()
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
