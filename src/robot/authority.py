"""Capability check — the AuthGate boundary, as a local stub.

In production this is a real AuthGate capability token. Here it is a small local
stand-in so the runtime is self-contained: an actor may command a move only if it
holds a capability, and only within that capability's bound.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Capability:
    actor: str
    max_step: float  # largest single move this actor is authorized to command


@dataclass(frozen=True)
class Intent:
    actor: str
    delta: float


class Authority:
    def __init__(self, capabilities: dict[str, Capability]):
        self._caps = capabilities

    def permits(self, intent: Intent) -> bool:
        cap = self._caps.get(intent.actor)
        return cap is not None and abs(intent.delta) <= cap.max_step
