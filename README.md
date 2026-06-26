# authrobo — Capability-Gated Robotics Runtime

A runtime that lets **only authorized, safe actions reach the physical world**:
capability-gated actuation on top of `authgate`, with an independent safety
monitor. It is a **consumer** of AuthGate — it depends on AuthGate; AuthGate does
not depend on it.

This is one isolated repo in a multi-repo system that shares one philosophy.
Its architectural boundaries are enforced in CI by
[boundary-guard](https://github.com/Aliipou/boundary-guard):

```
Agent (intent) ── AuthGate (capability check) ── actuation
                          │
              safety-monitor (independent) ── e-stop (proven worst-case path)
```

Hard rules, enforced structurally:
- every actuation is a capability-gated action through authgate;
- **no quantum** and **no analytics** on the safety-critical path;
- any uncertainty resolves to the safe state (stop).

## Boundary check

```bash
python -m boundary_guard check --policy policy.bgpolicy \
    --profile boundaries/authrobo.profile.json --strict
```

Runs on every push/PR (`.github/workflows/boundaries.yml`). The control path
importing the quantum research sandbox — directly or via a dynamic/laundered
import — fails the build. See the guard's `THREAT_MODEL.md` for the attacker
model and known limitations.

## Status

Scaffold. The control loop (`src/robot/control_loop.py`) is a clean placeholder;
the concrete implementation is pending the simulator-vs-hardware decision
(ROS 2 / MuJoCo vs a physical rig).
