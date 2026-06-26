"""The capability-gated runtime, under test — including the safety invariant."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from robot.authority import Authority, Capability, Intent
from robot.control_loop import Controller
from robot.safety import SafetyMonitor
from robot.sim import Robot


def _controller(actor_max=2.0, lo=-5.0, hi=5.0, safety_max=2.0):
    robot = Robot()
    authority = Authority({"agent": Capability("agent", actor_max)})
    safety = SafetyMonitor(lo=lo, hi=hi, max_step=safety_max)
    return Controller(robot, authority, safety)


class TestControlLoop(unittest.TestCase):
    def test_authorized_in_envelope_moves(self):
        c = _controller()
        r = c.step(Intent("agent", 1.5))
        self.assertTrue(r.actuated)
        self.assertEqual(c.robot.position, 1.5)

    def test_unauthorized_actor_denied(self):
        c = _controller()
        r = c.step(Intent("intruder", 1.0))
        self.assertFalse(r.actuated)
        self.assertEqual(c.robot.position, 0.0)

    def test_over_capability_denied_by_authority(self):
        c = _controller(actor_max=2.0)
        r = c.step(Intent("agent", 3.0))  # exceeds the actor's capability
        self.assertFalse(r.actuated)
        self.assertIn("capability", r.reason)

    def test_out_of_envelope_blocked_by_safety_and_estops(self):
        # walk to +5 (the edge), then a legal-by-capability step would exceed it
        c = _controller(actor_max=2.0, hi=5.0, safety_max=2.0)
        for _ in range(3):
            c.step(Intent("agent", 2.0))  # 2,4, then 6 would exceed -> blocked
        self.assertTrue(c.safety.tripped)
        self.assertTrue(c.robot.estopped)
        self.assertLessEqual(c.robot.position, 5.0)
        # latched: nothing moves afterwards
        self.assertFalse(c.step(Intent("agent", -1.0)).actuated)

    def test_INVARIANT_safety_bounds_even_a_compromised_authority(self):
        # Authority is wildly permissive (huge capability) — a 'compromised' grant.
        # The independent safety monitor must STILL keep the robot in the envelope.
        robot = Robot()
        authority = Authority({"agent": Capability("agent", 10_000.0)})
        safety = SafetyMonitor(lo=-5.0, hi=5.0, max_step=2.0)
        c = Controller(robot, authority, safety)
        c.step(Intent("agent", 9_999.0))  # authorized, but absurd
        self.assertTrue(c.safety.tripped)
        self.assertLessEqual(abs(c.robot.position), 5.0)


if __name__ == "__main__":
    unittest.main()
