"""battery_sensor: publishes a simulated, steadily draining battery level.

Publishes:
    /battery (std_msgs/Float32)  charge in percent, at 2 Hz, starting at 100

Parameters:
    drain_rate (float, default 2.0)  battery drain in percent per second
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import Float32

PUBLISH_PERIOD_S = 0.5  # 2 Hz


class BatterySensor(Node):
    """Simulated battery that loses charge at a constant rate."""

    def __init__(self):
        """Create the publishers, subscribers, timers and parameters."""
        super().__init__('battery_sensor')

        # Parameters
        self.declare_parameter('drain_rate', 2.0)

        # Current charge in percent; a full battery at start-up.
        self.level = 100.0

        # Battery readings are a sensor stream, so use the sensor-data profile.
        self.pub = self.create_publisher(
            Float32, 'battery', qos_profile_sensor_data)

        # Publish a reading every PUBLISH_PERIOD_S seconds.
        self.timer = self.create_timer(PUBLISH_PERIOD_S, self.publish_level)

    def publish_level(self):
        """Publish the current level, then drain the battery a little."""
        msg = Float32()
        msg.data = self.level
        self.pub.publish(msg)

        drain_rate = self.get_parameter('drain_rate').value
        self.level = max(0.0, self.level - drain_rate * PUBLISH_PERIOD_S)


def main(args=None):
    """Start the node and keep it running until Ctrl+C."""
    rclpy.init(args=args)
    node = BatterySensor()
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
