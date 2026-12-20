import unittest
from unittest.mock import Mock

from nav_msgs.msg import Odometry
from rover_brain.mode_server import ModeServer
from rover_brain.waypoint_driver import WaypointDriver


class BrainTest(unittest.TestCase):
    def test_transition_rules(self):
        n = Mock(battery=50)
        for mode, legal in [('IDLE', ('MANUAL', 'AUTONOMOUS', 'SAFE')),
                            ('MANUAL', ('AUTONOMOUS', 'SAFE')),
                            ('AUTONOMOUS', ('MANUAL', 'SAFE')), ('SAFE', ('IDLE', 'SAFE'))]:
            n.mode = mode
            for target in ('IDLE', 'MANUAL', 'AUTONOMOUS', 'SAFE', 'FLY'):
                self.assertEqual(ModeServer.allowed(n, target), target in legal)
        for n.battery in (None, 8, 15):
            self.assertFalse(ModeServer.allowed(n, 'IDLE'))

    def test_steering(self):
        n = Mock(points=WaypointDriver.points, index=0)
        msg = Odometry()
        msg.pose.pose.orientation.w = 1.0
        WaypointDriver.steer(n, msg)
        self.assertEqual(n.command.publish.call_args.args[0].linear.x, 0.5)
        msg.pose.pose.position.x = 3.0
        WaypointDriver.steer(n, msg)
        cmd = n.command.publish.call_args.args[0]
        self.assertEqual(cmd.linear.x, 0.0)
        self.assertEqual(abs(cmd.angular.z), 1.0)
