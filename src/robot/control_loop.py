"""Capability-gated control loop.

    Agent (intent) -> Authority (capability) -> Safety monitor (independent) -> actuation

Fail-safe: any uncertainty resolves to no motion, and a safety breach latches an
emergency stop. The safety monitor is checked AFTER authority and independently of
it, so the robot cannot exceed its envelope even if the authority layer is wrong or
compromised — perception/authority are distrusted on the safety-critical path.
"""

from __future__ import annotations

from dataclasses import dataclass

from .authority import Authority, Intent
from .safety import SafetyMonitor
from .sim import Robot


@dataclass(frozen=True)
class StepResult:
    actuated: bool
    reason: str


class Controller:
    def __init__(self, robot: Robot, authority: Authority, safety: SafetyMonitor):
        self.robot = robot
        self.authority = authority
        self.safety = safety

    def step(self, intent: Intent) -> StepResult:
        if self.robot.estopped or self.safety.tripped:
            return StepResult(False, "halted (e-stop latched)")

        if not self.authority.permits(intent):
            return StepResult(False, "denied: no capability for this action")

        # Independent check — holds even if the authority layer was tricked.
        if not self.safety.allows(self.robot.position, intent.delta):
            self.safety.estop()
            self.robot.estopped = True
            return StepResult(False, "BLOCKED by safety monitor: would exceed envelope -> e-stop")

        self.robot.actuate(intent.delta)
        return StepResult(True, "actuated")
