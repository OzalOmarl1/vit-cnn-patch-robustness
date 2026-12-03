"""Thermal guard (user decision, 2026-11-12): keep CPU <= 85 C and GPU <= 90 C.

Runs as a separate process next to the phase orchestrators. Every `--interval`
seconds it reads the GPU temperature (nvidia-smi) and a CPU temperature (the
Windows "Thermal Zone Information" performance counter, readable without
administrator rights). When a reading reaches its pause threshold, it suspends
the whole process tree of the project runs (orchestrator first, then
train_one.py and its DataLoader workers). When both readings are back at or
below the resume thresholds (and at least `--min-pause` seconds passed), it
resumes them.

Suspending a process does not change any computation: the work is only
stopped and continued later, so results are unaffected; wall-clock time and
the recorded wall_seconds / epoch_train_seconds grow by the paused time. Every
sample and every pause/resume event is logged to a CSV, so paused time can be
subtracted when compute is reported.

Limitation: without administrator rights the CPU package (core) temperature
is not readable. The ACPI thermal zone is a proxy that can read lower than the
hottest core, so the CPU pause threshold is set below the 85 C limit.
A failed sensor read is treated as "too hot" (fail-safe: pause).
"""
from __future__ import annotations

import argparse
import ctypes
import csv
import subprocess
import sys
import time
from ctypes import wintypes
from datetime import datetime
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
TARGET_SCRIPTS = ("phase1.py", "phase2.py", "phase3.py", "phase4.py", "train_one.py")

# ---------------------------------------------------------------- sensors

_pdh = None


class _PdhValue(ctypes.Structure):
    _fields_ = [("CStatus", wintypes.DWORD), ("doubleValue", ctypes.c_double)]


class _CpuZoneReader:
    """Max over all ACPI thermal zones, in Celsius (PDH, no admin needed)."""

    PATH = r"\Thermal Zone Information(*)\High Precision Temperature"
    PDH_FMT_DOUBLE = 0x00000200
    PDH_MORE_DATA = 0x800007D2

    def __init__(self):
        global _pdh
        _pdh = _pdh or ctypes.WinDLL("pdh")
        self.query = wintypes.HANDLE()
        self.counter = wintypes.HANDLE()
        if _pdh.PdhOpenQueryW(None, None, ctypes.byref(self.query)):
            raise OSError("PdhOpenQueryW failed")
        if _pdh.PdhAddEnglishCounterW(self.query, self.PATH, None, ctypes.byref(self.counter)):
            raise OSError("PdhAddEnglishCounterW failed")

    def read(self) -> float | None:
        if _pdh.PdhCollectQueryData(self.query):
            return None
        size, count = wintypes.DWORD(0), wintypes.DWORD(0)
        rc = _pdh.PdhGetFormattedCounterArrayW(self.counter, self.PDH_FMT_DOUBLE, ctypes.byref(size),
                                               ctypes.byref(count), None)
        if (rc & 0xFFFFFFFF) != self.PDH_MORE_DATA:   # ctypes returns a signed int
            return None
        buf = (ctypes.c_byte * size.value)()
        rc = _pdh.PdhGetFormattedCounterArrayW(self.counter, self.PDH_FMT_DOUBLE, ctypes.byref(size),
                                               ctypes.byref(count), buf)
        if rc:
            return None

        class Item(ctypes.Structure):
            _fields_ = [("szName", wintypes.LPWSTR), ("FmtValue", _PdhValue)]

        items = ctypes.cast(buf, ctypes.POINTER(Item))
        vals = [items[i].FmtValue.doubleValue for i in range(count.value) if items[i].FmtValue.CStatus in (0, 1)]
        if not vals:
            return None
        return max(vals) / 10.0 - 273.15   # tenths of Kelvin -> Celsius


def read_gpu() -> float | None:
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=20).stdout
        return max(float(x) for x in out.split())
    except Exception:
        return None


# ---------------------------------------------------------------- targets

def is_target_cmdline(name: str, argv: list[str]) -> bool:
    """A python process whose argv contains one of the target script PATHS
    (not a `-c` code string that merely mentions the name)."""
    if "python" not in name.lower():
        return False
    for arg in argv[1:]:
        a = arg.replace("\\", "/")
        if any(a == s or a.endswith("/" + s) for s in TARGET_SCRIPTS):
            return True
    return False


def is_target(p: psutil.Process) -> bool:
    try:
        return is_target_cmdline(p.name(), p.cmdline())
    except (psutil.Error, OSError):
        return False


def target_tree() -> list[psutil.Process]:
    """Roots (target scripts) first, then all their descendants."""
    roots = [p for p in psutil.process_iter() if is_target(p)]
    seen, out = set(), []
    for r in roots:
        for p in [r] + r.children(recursive=True):
            if p.pid not in seen and p.pid != psutil.Process().pid:
                seen.add(p.pid)
                out.append(p)
    return out


class Suspender:
    """Suspends each process at most ONCE and resumes exactly the processes it
    suspended. Windows keeps a per-thread suspend count, so suspending twice
    and resuming once leaves a process frozen (bug found 2026-11-12)."""

    def __init__(self):
        self.held: dict[int, psutil.Process] = {}

    def suspend_new(self, procs: list[psutil.Process]) -> int:
        n = 0
        for p in procs:
            if p.pid in self.held:
                continue
            try:
                p.suspend()
                self.held[p.pid] = p
                n += 1
            except psutil.Error:
                pass
        return n

    def resume_held(self) -> int:
        n = 0
        for p in self.held.values():
            try:
                p.resume()
                n += 1
            except psutil.Error:
                pass
        self.held.clear()
        return n


def resume_all_fully(procs: list[psutil.Process], max_calls: int = 500) -> int:
    """Recovery: resume until no target is stopped (unknown suspend count)."""
    n = 0
    for p in procs:
        try:
            k = 0
            while p.status() == psutil.STATUS_STOPPED and k < max_calls:
                p.resume()
                k += 1
            n += 1
        except psutil.Error:
            pass
    return n


# ---------------------------------------------------------------- main loop

def decide(paused: bool, cpu: float | None, gpu: float | None, paused_for: float, a) -> bool:
    """Return the new paused state (pure function, unit tested)."""
    hot = (cpu is None or gpu is None or cpu >= a.cpu_pause or gpu >= a.gpu_pause)
    if not paused:
        return hot
    cool = (cpu is not None and gpu is not None and cpu <= a.cpu_resume and gpu <= a.gpu_resume)
    return not (cool and paused_for >= a.min_pause)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cpu-pause", type=float, default=80.0)
    ap.add_argument("--cpu-resume", type=float, default=70.0)
    ap.add_argument("--gpu-pause", type=float, default=87.0)
    ap.add_argument("--gpu-resume", type=float, default=78.0)
    ap.add_argument("--min-pause", type=float, default=30.0)
    ap.add_argument("--interval", type=float, default=5.0)
    ap.add_argument("--log", type=Path, default=ROOT / "results" / "thermal_log.csv")
    ap.add_argument("--resume-all", action="store_true",
                    help="only resume all target processes and exit (use if the guard was killed while paused)")
    ap.add_argument("--probe", action="store_true", help="print one sensor reading and exit")
    a = ap.parse_args(argv)
    if a.resume_all:
        print(f"[thermal_guard] resumed {resume_all_fully(target_tree())} processes")
        return 0

    cpu_reader = _CpuZoneReader()
    if a.probe:
        cpu_reader.read()
        time.sleep(1)
        print(f"cpu_zone_c={cpu_reader.read()} gpu_c={read_gpu()} targets={len(target_tree())}")
        return 0
    cpu_reader.read()   # PDH needs a first sample
    a.log.parent.mkdir(parents=True, exist_ok=True)
    new = not a.log.exists()
    f = open(a.log, "a", newline="", encoding="utf-8")
    w = csv.writer(f)
    if new:
        w.writerow(["timestamp", "cpu_zone_c", "gpu_c", "state", "event", "n_procs", "paused_seconds_total"])
    print(f"[thermal_guard] start: cpu pause/resume {a.cpu_pause}/{a.cpu_resume}, "
          f"gpu pause/resume {a.gpu_pause}/{a.gpu_resume}, log {a.log}", flush=True)
    paused, t_pause, paused_total, last_write = False, 0.0, 0.0, 0.0
    sus = Suspender()
    try:
        while True:
            cpu, gpu = cpu_reader.read(), read_gpu()
            now = time.monotonic()
            new_state = decide(paused, cpu, gpu, now - t_pause, a)
            event, n = "", 0
            if new_state and not paused:
                n = sus.suspend_new(target_tree())
                t_pause, event = now, "PAUSE"
            elif paused and not new_state:
                n = sus.resume_held()
                paused_total += now - t_pause
                event = "RESUME"
            elif paused:
                n = sus.suspend_new(target_tree())   # only processes started meanwhile
            paused = new_state
            if event or now - last_write >= 30:
                w.writerow([datetime.now().isoformat(timespec="seconds"),
                            "" if cpu is None else f"{cpu:.1f}", "" if gpu is None else f"{gpu:.0f}",
                            "paused" if paused else "running", event, n, f"{paused_total:.0f}"])
                f.flush()
                last_write = now
                if event:
                    print(f"[thermal_guard] {datetime.now():%H:%M:%S} {event} cpu={cpu} gpu={gpu} procs={n}",
                          flush=True)
            time.sleep(a.interval)
    finally:
        sus.resume_held()   # never leave the runs suspended when the guard stops
        f.close()


if __name__ == "__main__":
    sys.exit(main())
