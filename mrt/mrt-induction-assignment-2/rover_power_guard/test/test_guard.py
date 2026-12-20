import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from geometry_msgs.msg import Twist
from rover_power_guard.health_monitor import HealthMonitor
from rover_power_guard.speed_limiter import SpeedLimiter


class GuardTest(unittest.TestCase):
    def test_thresholds(self):
        monitor = Mock()
        monitor.get_parameter.side_effect = lambda key: SimpleNamespace(
            value={'warn_level': 30, 'critical_level': 15}[key])
        for battery, expected in [(30, 'OK'), (29, 'WARN'), (15, 'WARN'), (14, 'CRITICAL')]:
            monitor.battery = battery
            self.assertEqual(HealthMonitor.classify(monitor), expected)

    def test_scaling(self):
        limiter = Mock()
        limiter.current_scale.side_effect = lambda: SpeedLimiter.current_scale(limiter)
        msg = Twist()
        msg.linear.x = 0.4
        for status, speed in [(None, 0), ('OK', 0.4), ('WARN', 0.2), ('CRITICAL', 0)]:
            limiter.status = status
            SpeedLimiter.on_command(limiter, msg)
            self.assertEqual(limiter.cmd_pub.publish.call_args.args[0].linear.x, speed)
