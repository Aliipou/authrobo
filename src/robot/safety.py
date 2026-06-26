"""Independent safety monitor.

It knows the physical safe envelope and the maximum step, and it does NOT trust the
authority layer or perception. It can latch an emergency stop. This is the component
that must hold even if everything above it is wrong or compromised.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SafetyMonitor:
    lo: float
    hi: float
    max_step: float
    tripped: bool = False

    def allows(self, position: float, delta: float) -> bool:
        if self.tripped:
            return False
        if abs(delta) > self.max_step:
            return False
        result = position + delta
        return self.lo <= result <= self.hi

    def estop(self) -> None:
        self.tripped = True
