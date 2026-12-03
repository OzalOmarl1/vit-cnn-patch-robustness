import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

psutil = pytest.importorskip("psutil")

_spec = importlib.util.spec_from_file_location(
    "thermal_guard", Path(__file__).resolve().parents[1] / "scripts" / "thermal_guard.py")
tg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tg)

A = SimpleNamespace(cpu_pause=80, cpu_resume=70, gpu_pause=87, gpu_resume=78, min_pause=30)


def test_pause_on_cpu_or_gpu_threshold():
    assert tg.decide(False, 80.0, 60, 0, A)
    assert tg.decide(False, 60.0, 87, 0, A)
    assert not tg.decide(False, 79.9, 86, 0, A)


def test_failed_sensor_is_fail_safe():
    assert tg.decide(False, None, 60, 0, A)
    assert tg.decide(False, 60.0, None, 0, A)
    assert tg.decide(True, None, 60, 999, A)


def test_hysteresis_and_min_pause():
    assert tg.decide(True, 75.0, 60, 999, A)        # between resume and pause: stay paused
    assert tg.decide(True, 65.0, 60, 10, A)         # cool but min pause not reached
    assert not tg.decide(True, 70.0, 78, 30, A)     # cool and long enough: resume


def test_guard_never_targets_itself():
    assert all(p.pid != psutil.Process().pid for p in tg.target_tree())


def test_target_matching_uses_script_path_not_code_strings():
    assert tg.is_target_cmdline("python.exe", ["python.exe", "-X", "utf8", r"scripts\phase1.py"])
    assert tg.is_target_cmdline("python.exe", ["py", r"F:\x\scripts\train_one.py", "--cell", "R-A"])
    assert not tg.is_target_cmdline("python.exe", ["python.exe", "-c", "if 'phase1.py' in c: pass"])
    assert not tg.is_target_cmdline("bash.exe", ["bash", r"scripts\phase1.py"])


class _FakeProc:
    def __init__(self, pid):
        self.pid, self.count = pid, 0

    def suspend(self):
        self.count += 1

    def resume(self):
        self.count -= 1


def test_suspender_suspends_once_and_resumes_exactly_once():
    a, b = _FakeProc(1), _FakeProc(2)
    s = tg.Suspender()
    assert s.suspend_new([a]) == 1
    for _ in range(10):                    # repeated polling while paused
        s.suspend_new([a, b])
    assert (a.count, b.count) == (1, 1)
    assert s.resume_held() == 2
    assert (a.count, b.count) == (0, 0)
    assert s.resume_held() == 0
