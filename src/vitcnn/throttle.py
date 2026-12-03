"""Duty-cycle throttle for all GPU work of the project (user decision, DV19).

Work is timed per unit (optimizer step, attack iterate, query); after about
`WINDOW_SECONDS` of accumulated work the process synchronizes CUDA and pauses for
busy * (1 - duty) / duty, so it is busy for `duty` of the wall-clock time and the
GPU is idle during the pause. Sleeping does not change any
computation, so results are unaffected; only wall-clock time grows by 1/duty.

The duty cycle defaults to 0.75 (user decision, 2026-11-11) and can be
overridden at run time with the environment variable VITCNN_DUTY (0 < d <= 1;
1 disables the throttle) without changing frozen code.
"""
from __future__ import annotations

import os
import time

DEFAULT_DUTY = 0.75
WINDOW_SECONDS = 2.0   # DV21


def duty_from_env() -> float:
    d = float(os.environ.get("VITCNN_DUTY", DEFAULT_DUTY))
    if not 0.0 < d <= 1.0:
        raise ValueError("VITCNN_DUTY must be in (0, 1]")
    return d


class Throttle:
    def __init__(self, duty: float | None = None, sync=None, clock=time.perf_counter, sleep=time.sleep,
                 window: float = WINDOW_SECONDS):
        self.duty = duty_from_env() if duty is None else duty
        self.sync, self.clock, self.sleep, self.window = sync, clock, sleep, window
        self.busy = self.paused = self._acc = 0.0
        self.t = self.clock()

    def tick(self) -> None:
        """Accumulate busy time; once at least `window` seconds of work have
        accumulated, pause for acc * (1 - duty) / duty (DV21: few long pauses
        instead of one short pause per step, which caused GPU clock ramp-down)."""
        if self.duty >= 1.0:
            return
        now = self.clock()
        self._acc += now - self.t
        self.t = now
        if self._acc < self.window:
            return
        if self.sync is not None:
            self.sync()
            now = self.clock()
            self._acc += now - self.t
        pause = self._acc * (1.0 - self.duty) / self.duty
        self.busy += self._acc
        self._acc = 0.0
        if pause > 0:
            self.sleep(pause)
            self.paused += pause
        self.t = self.clock()


def cuda_throttle() -> Throttle:
    import torch
    return Throttle(sync=torch.cuda.synchronize if torch.cuda.is_available() else None)


_GLOBAL: Throttle | None = None


def global_tick() -> None:
    """Shared throttle for code paths without their own instance (attack loops)."""
    global _GLOBAL
    if _GLOBAL is None:
        _GLOBAL = cuda_throttle()
    _GLOBAL.tick()
