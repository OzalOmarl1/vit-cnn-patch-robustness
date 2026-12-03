"""Cumulative GPU hours against T_max, all phases so far (DV32 f; Phase 4 audit finding 6). CPU only.

Phases with per-run timing rows in results/compute_log.csv (Phase 0, 1, 3) are summed from it.
Phases without rows (attack phases: Phase 2, Phase 4, S-G3b, X-alpha, ...) are bounded from their 30-s
GPU telemetry files: upper = all samples x 30 s (monitored wall time), busy = samples with
utilization >= 50 % x 30 s (estimate of GPU-busy time). The cumulative total uses the upper bound.
A telemetry file that does not exist yet is skipped and listed. Rerun after every GPU job.

Output: results/compute_cumulative.json
Usage: python scripts/compute_cumulative.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
sys.path.insert(0, str(ROOT / "src"))
TELEMETRY = {"phase2": "logs/phase2_gpu_log.csv", "phase4": "logs/phase4_gpu_log.csv",
             "phase4_sg3b": "logs/phase4_sg3b_gpu_log.csv", "x_alpha": "logs/x_alpha_gpu_log.csv", "x_alpha_s4o": "logs/x_alpha_s4o_gpu_log.csv",
             "phase4_fulltest_clean": "logs/phase4_fulltest_clean_gpu_log.csv",
             # X track attack/test steps (X1/X8 training rows are in compute_log.csv as phases x1, x8).
             # x1_attackval ran in two segments; the queue overwrote the file on restart, so the first
             # segment was recovered from git (results/logs/x_gpu_log_segments.md); seg2 == the current file.
             "x1_attackval": ["logs/x1_attackval_gpu_log.seg1.csv", "logs/x1_attackval_gpu_log.seg2.csv"],
             "x8_attackval": "logs/x8_attackval_gpu_log.csv",
             "x1_eval_test": "logs/x1_eval_test_gpu_log.csv",
             "x8_eval_test": "logs/x8_eval_test_gpu_log.csv"}
SAMPLE_S, BUSY_UTIL = 30, 50


def telemetry_hours(lines: list[str], busy_util: int = BUSY_UTIL) -> dict:
    """Upper and busy hours from nvidia-smi CSV lines (pure; tested)."""
    n = busy = 0
    for line in lines:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 6:
            continue
        n += 1
        try:
            busy += int(parts[5].rstrip(" %")) >= busy_util
        except ValueError:
            pass
    return {"samples": n, "upper_monitored_h": n * SAMPLE_S / 3600, "busy_estimate_h": busy * SAMPLE_S / 3600}


def main() -> int:
    from vitcnn.provenance import atomic_write_json
    by_phase: dict[str, float] = {}
    with (RES / "compute_log.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            by_phase[row["phase"]] = by_phase.get(row["phase"], 0.0) + float(row["gpu_hours"])
    tele, missing = {}, []
    for name, rels in TELEMETRY.items():
        rels = [rels] if isinstance(rels, str) else list(rels)
        if not all((RES / r).exists() for r in rels):
            missing.extend(r for r in rels if not (RES / r).exists())
            continue
        lines = [ln for r in rels for ln in (RES / r).read_text(encoding="utf-8-sig").splitlines()]
        tele[name] = {**telemetry_hours(lines), "source": [f"results/{r}" for r in rels] if len(rels) > 1
                      else f"results/{rels[0]}"}
    overlap = sorted(set(by_phase) & set(tele))
    if overlap:
        raise SystemExit(f"phase counted twice (compute_log and telemetry): {overlap}")
    t_max = json.loads((ROOT / "configs" / "budget_lock.json").read_text(encoding="utf-8"))["T_max_hours"]
    total = sum(by_phase.values()) + sum(v["upper_monitored_h"] for v in tele.values())
    out = {"compute_log_by_phase_h": by_phase, "telemetry_by_phase": tele, "telemetry_missing": missing,
           "cumulative_upper_h": total, "T_max_h": t_max, "within_T_max": total <= t_max,
           "note": "upper bound = monitored wall time for telemetry phases (includes idle samples); "
                   "busy_estimate_h = samples with utilization >= 50 %"}
    atomic_write_json(RES / "compute_cumulative.json", out)
    print(json.dumps({k: round(v, 2) for k, v in by_phase.items()}),
          {k: (round(v["upper_monitored_h"], 2), round(v["busy_estimate_h"], 2)) for k, v in tele.items()},
          "cumulative upper", round(total, 1), "/ T_max", t_max)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
