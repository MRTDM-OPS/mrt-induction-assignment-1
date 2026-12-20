import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt32

from rover_brain.counter_pub import profile


def main():
    rclpy.init()
    node = Node('counter_sub')
    received = set()
    node.create_subscription(UInt32, '/counter', lambda msg: received.add(msg.data), profile(node))
    deadline = time.monotonic() + 15
    while not received and time.monotonic() < deadline:
        rclpy.spin_once(node, timeout_sec=0.1)
    if received:
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            rclpy.spin_once(node, timeout_sec=0.01)
        missing = set(range(1, 3001)) - received
        print('Received', len(received), 'missing', len(missing), 'first gaps', sorted(missing)[:10])
        print("Missing per 5 s:", [sum(i in missing for i in range(j, j+500))
                                   for j in range(1, 3001, 500)])
        if node.get_parameter("policy").value == "RELIABLE":
            grace = time.monotonic() + 12
            while len(received) < 3000 and time.monotonic() < grace:
                rclpy.spin_once(node, timeout_sec=0.01)
            print("After recovery", len(received), "missing", 3000-len(received))
    else:
        print('No samples received in 15 seconds')
    node.destroy_node()
    rclpy.shutdown()
