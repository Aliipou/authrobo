"""Real-time control loop — capability-gated actuation (placeholder).

Design contract (enforced structurally by boundary-guard, see boundaries/):

    Agent (intent) -> AuthGate (capability check) -> actuation
                              |
                  independent safety-monitor -> e-stop (proven worst-case path)

Hard rules this layer keeps:
  - every actuation command is a capability-gated action through authgate;
  - the safety monitor is independent of perception and never trusts it;
  - NO quantum and NO analytics sit on the safety-critical path;
  - any uncertainty resolves to the safe state (stop).

Concrete implementation is pending the simulator-vs-hardware decision (ROS 2 /
MuJoCo vs a physical rig). This module imports nothing across a forbidden
boundary, so the repo's boundary check is clean today.
"""

from __future__ import annotations


def step() -> str:
    # Placeholder: a real step submits an Intent to authgate and only actuates
    # on ALLOW, while the safety monitor can pre-empt to e-stop at any time.
    return "safe-idle"
