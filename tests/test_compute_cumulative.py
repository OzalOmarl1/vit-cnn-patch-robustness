import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import compute_cumulative as C  # noqa: E402


def test_telemetry_hours():
    lines = ["2026/11/26 09:18:15.059, 42.28, 210 MHz, 3105 MHz, 2.46 W, 12 %, 0x1",
             "2026/11/26 09:18:45.064, 68.41, 2610 MHz, 3105 MHz, 83.87 W, 99 %, 0x400",
             "", "garbage"]
    r = C.telemetry_hours(lines)
    assert r["samples"] == 2
    assert abs(r["upper_monitored_h"] - 60 / 3600) < 1e-12
    assert abs(r["busy_estimate_h"] - 30 / 3600) < 1e-12
