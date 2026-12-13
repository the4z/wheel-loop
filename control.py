"""Sampled PI speed loop with a delayed, saturated first-order motor model."""

from collections import deque
from dataclasses import dataclass
from math import exp

import numpy as np

MODES = ("Plain", "Clamp", "Slow", "Fast")


@dataclass
class Controller:
    mode: str
    kp: float = 0.055
    ki: float = 0.32
    integral: float = 0.0

    def update(self, error, dt):
        if self.mode not in MODES or dt <= 0:
            raise ValueError("check mode and time step")
        raw = self.kp * error + self.integral
        output = max(-1.0, min(raw, 1.0))
        rate = self.ki * error
        if self.mode == "Clamp" and (raw - output) * rate > 0:
            rate = 0.0
        if self.mode in ("Slow", "Fast"):
            rate += (output - raw) / (0.3 if self.mode == "Slow" else 0.05)
        self.integral += rate * dt
        return output, raw


@dataclass(frozen=True)
class Motor:
    tau: float
    free_speed: float
    delay: int

    def advance(self, speed, drive, load, dt):
        target = self.free_speed * drive - load
        return target + (speed - target) * exp(-dt / self.tau)


def simulate(seed, hold, mode, dt=0.01):
    """Rows record pre-update speed and the current controller command."""
    if dt <= 0 or hold <= 0:
        raise ValueError("durations must be positive")
    rng = np.random.default_rng(seed)
    motor = Motor(
        rng.uniform(0.12, 0.26),
        rng.uniform(25, 35),
        round(rng.uniform(0.01, 0.04) / dt),
    )
    history = deque([0.0] * motor.delay)
    pi = Controller(mode)
    speed = 0.0
    for i in range(round((hold + 4) / dt)):
        t = i * dt
        ref = 44.0 if i < round(hold / dt) else 12.0
        load = 4.0 if hold + 1.5 <= t < hold + 2.5 else 0.0
        measurement = speed + rng.normal(0, 0.12)
        cmd, raw = pi.update(ref - measurement, dt)
        history.append(cmd)
        applied = history.popleft()
        yield (t, ref, speed, cmd, raw, pi.integral, applied, load)
        speed = motor.advance(speed, applied, load, dt)


def metrics(trace, hold, dt=0.01):
    a = np.asarray(trace)[round(hold / dt) :]
    err = a[:, 2] - a[:, 1]
    outside = np.flatnonzero(abs(err) > 0.6)
    settle = min(len(a), int(outside[-1]) + 1) * dt if outside.size else 0.0
    return {
        "iae": abs(err).sum() * dt,
        "settle": settle,
        "undershoot": max(0.0, -min(err)),
        "saturation": np.sum(abs(a[:, 4]) > 1) * dt,
        "variation": abs(np.diff(a[:, 3])).sum(),
    }


def trial(seed, hold):
    for mode in MODES:
        yield mode, metrics(list(simulate(seed, hold, mode)), hold)
