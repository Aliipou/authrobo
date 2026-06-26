"""authrobo — Capability-Gated Robotics Runtime (robotics layer).

Capability-gated actuation with an independent safety monitor. Deliberately
classical and deterministic: no quantum, no analytics on the safety-critical path.
A consumer of AuthGate — it depends on AuthGate; AuthGate does not depend on it.
"""

from .authority import Authority, Capability, Intent
from .control_loop import Controller, StepResult
from .safety import SafetyMonitor
from .sim import Robot

__all__ = [
    "Authority", "Capability", "Intent",
    "Controller", "StepResult", "SafetyMonitor", "Robot",
]
