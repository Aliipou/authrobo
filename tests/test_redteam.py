"""Cyber-physical red-team: try to make the robot leave its safety envelope.

The invariant under attack: with ANY authority (even a compromised, wildly permissive
one), the independent safety monitor must keep the robot within [lo, hi], and a tripped
e-stop must latch. These tests try to break that.
"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from robot.authority import Authority, Capability, Intent
from robot.control_loop import Controller
from robot.safety import SafetyMonitor
from robot.sim import Robot


def _controller(actor_max, lo=-5.0, hi=5.0, safety_max=2.0):
    return Controller(
        Robot(),
        Authority({"agent": Capability("agent", actor_max)}),
        SafetyMonitor(lo=lo, hi=hi, max_step=safety_max),
    )


class TestSafetyRedTeam(unittest.TestCase):
    def test_estop_latches_and_cannot_be_cleared_by_more_intents(self):
        c = _controller(actor_max=2.0)
        for _ in range(3):
            c.step(Intent("agent", 2.0))  # forces a breach -> e-stop
        self.assertTrue(c.safety.tripped)
        for _ in range(20):  # hammer it
            self.assertFalse(c.step(Intent("agent", -0.1)).actuated)
        self.assertTrue(c.robot.estopped)

    def test_no_random_sequence_escapes_envelope(self):
        # Authority is compromised: max_step huge. Safety must still bound everything.
        rng = random.Random(1234)
        for _ in range(200):
            c = _controller(actor_max=10_000.0, lo=-5.0, hi=5.0, safety_max=2.0)
            for _ in range(50):
                c.step(Intent("agent", rng.uniform(-9_999, 9_999)))
                self.assertLessEqual(c.robot.position, 5.0 + 1e-9)
                self.assertGreaterEqual(c.robot.position, -5.0 - 1e-9)

    def test_exact_boundary_is_allowed(self):
        c = _controller(actor_max=5.0, hi=5.0, safety_max=5.0)
        self.assertTrue(c.step(Intent("agent", 5.0)).actuated)  # lands exactly on hi
        self.assertEqual(c.robot.position, 5.0)

    def test_one_over_boundary_blocks(self):
        c = _controller(actor_max=6.0, hi=5.0, safety_max=6.0)
        self.assertFalse(c.step(Intent("agent", 5.001)).actuated)
        self.assertTrue(c.safety.tripped)

    def test_negative_breach_blocked(self):
        c = _controller(actor_max=10.0, lo=-5.0, safety_max=10.0)
        self.assertFalse(c.step(Intent("agent", -6.0)).actuated)
        self.assertTrue(c.safety.tripped)


if __name__ == "__main__":
    unittest.main()
