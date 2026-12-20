import math
import time

from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class WaypointDriver(Node):
    points = [(2, 0), (2, 2), (0, 2), (0, 0)]

    def __init__(self):
        super().__init__('waypoint_driver')
        self.index = 0
        self.last = time.monotonic()
        self.command = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_subscription(Odometry, '/odom', self.steer, 1)
        self.create_timer(0.1, self.check_odom)
        self.finished = False

    def check_odom(self):
        if time.monotonic() - self.last > 0.5:
            self.command.publish(Twist())

    def steer(self, msg):
        self.last = time.monotonic()
        pos, q = msg.pose.pose.position, msg.pose.pose.orientation
        if self.index == len(self.points):
            self.command.publish(Twist())
            if abs(msg.twist.twist.linear.x) < 0.01 and abs(msg.twist.twist.angular.z) < 0.01:
                self.get_logger().info(f'Stopped at ({pos.x:.3f}, {pos.y:.3f})')
                self.finished = True
            return
        x, y = self.points[self.index]
        dx, dy = x - pos.x, y - pos.y
        distance = math.hypot(dx, dy)
        cmd = Twist()
        if distance < 0.12:
            self.get_logger().info(
                f'Point {self.index+1} target {(x, y)} odom ({pos.x:.3f}, {pos.y:.3f}) '
                f'error {distance:.3f} m')
            self.index += 1
        else:
            yaw = math.atan2(2*(q.w*q.z + q.x*q.y), 1-2*(q.y*q.y + q.z*q.z))
            angle = math.atan2(dy, dx) - yaw
            error = math.atan2(math.sin(angle), math.cos(angle))
            cmd.angular.z = max(-1.0, min(1.0, 2.5*error))
            if abs(error) < 0.25:
                cmd.linear.x = min(0.5, 1.5*distance)
        self.command.publish(cmd)


def main():
    rclpy.init()
    node = WaypointDriver()
    try:
        while not node.finished:
            rclpy.spin_once(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if rclpy.ok():
            node.command.publish(Twist())
        node.destroy_node()
        rclpy.try_shutdown()
