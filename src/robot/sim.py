"""A trivial simulated robot: a point on a 1-D track. A dumb executor — it moves
when told and stays put while e-stopped. No intelligence here by design."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Robot:
    position: float = 0.0
    estopped: bool = False

    def actuate(self, delta: float) -> None:
        if self.estopped:
            return
        self.position += delta
