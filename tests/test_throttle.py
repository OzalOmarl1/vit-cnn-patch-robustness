"""Duty-cycle throttle (DV19): busy fraction of wall time equals the duty."""
import pytest

from vitcnn.throttle import Throttle, duty_from_env


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def sleep(self, s):
        self.now += s


def test_duty_cycle_is_75_percent():
    c = FakeClock()
    th = Throttle(duty=0.75, clock=c, sleep=c.sleep, window=0.5)
    for work in (0.3, 0.1, 0.6, 0.2, 0.3):
        c.now += work          # simulated work
        th.tick()
    assert th.busy == pytest.approx(1.5)   # all work flushed in 0.5 s windows
    assert th.busy / (th.busy + th.paused) == pytest.approx(0.75)


def test_duty_one_disables_throttle():
    c = FakeClock()
    th = Throttle(duty=1.0, clock=c, sleep=c.sleep)
    c.now += 1.0
    th.tick()
    assert th.paused == 0.0


def test_env_validation(monkeypatch):
    monkeypatch.setenv("VITCNN_DUTY", "0.6")
    assert duty_from_env() == 0.6
    monkeypatch.setenv("VITCNN_DUTY", "1.5")
    with pytest.raises(ValueError):
        duty_from_env()


def test_short_steps_pause_rarely():
    c = FakeClock()
    sleeps = []
    th = Throttle(duty=0.75, clock=c, sleep=lambda s: (sleeps.append(s), c.sleep(s)), window=2.0)
    for _ in range(100):
        c.now += 0.05
        th.tick()
    assert len(sleeps) == 2 and th.busy / (th.busy + th.paused) == pytest.approx(0.75)