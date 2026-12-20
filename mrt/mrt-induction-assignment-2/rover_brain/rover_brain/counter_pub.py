import time

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from std_msgs.msg import UInt32


def profile(node):
    policy = node.declare_parameter('policy', 'RELIABLE').value
    return QoSProfile(depth=500, reliability=ReliabilityPolicy[policy])


def main():
    rclpy.init()
    node = Node('counter_pub')
    pub = node.create_publisher(UInt32, '/counter', profile(node))
    deadline = time.monotonic() + 10
    while not pub.get_subscription_count() and time.monotonic() < deadline:
        rclpy.spin_once(node, timeout_sec=0.1)
    print('Matched subscribers:', pub.get_subscription_count(), flush=True)
    time.sleep(3)  # Let discovery settle on both ends before counting.
    start = time.monotonic()
    for seq in range(1, 3001):
        time.sleep(max(0, start + (seq-1)/100 - time.monotonic()))
        pub.publish(UInt32(data=seq))
    print(f'Sent {seq} in {time.monotonic()-start:.3f} s', flush=True)
    if pub.get_subscription_count():
        pub.wait_for_all_acked(rclpy.duration.Duration(seconds=12))
    node.destroy_node()
    rclpy.shutdown()
