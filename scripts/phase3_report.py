"""Phase 3 report numbers, derived only from recorded artefacts (training images and val-clean only).

Reads results/runs/phase3/**.json, results/runs/phase1/train/**.json (seed-1 models and V-A
seeds 2-3 of Phase 1 complete the S = 5 design), results/phase3_runs.json and the Phase 3 log;
writes results/phase3_report.json. Read-only otherwise; not part of any freeze (it changes no
training result). Reuses the Phase 1 report helpers (scripts/phase1_report.py) unchanged.

Outputs:
- compute: as in the Phase 1 report (wall clock = upper bound; sum of epoch training seconds;
  overhead; estimate of unthrottled seconds with the cell's p10 epoch time), Phase 3 runs only.
- segments (DV26): per run the recorded training segments (one per process), their epochs,
  duty cycle and thread environment, and the gaps between segments (interruptions).
- interruptions: launches and "resumed at epoch" lines of the Phase 3 log, plus comment/error lines.
- runs: status, broken runs and replacements (prereg 7), skipped GradScaler steps.
- val_clean: final val-clean per cell and seed (Phase 1 + Phase 3 final models), mean and SD,
  and the preliminary clean-accuracy warning per family (val only; a warning, not a decision).
- val-clean at the frozen checkpoints of every final model (E/4, E/2, 3E/4, E; V-A-long 2E).
- s1_preview_val_only (DV23 per-family reading) over all final models (val only).

Usage: python scripts/phase3_report.py [--log results/logs/phase3_2026-11-17.log]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
sys.path.insert(0, str(ROOT / "scripts"))

from phase1_report import FAMILIES, cell_of, compute_section, interruptions_section  # noqa: E402

E_MAIN = 200


def load(kind_dirs: list[Path]) -> dict[str, dict]:
    base = RES / "runs"
    runs = {}
    for d in kind_dirs:
        for jf in sorted(d.rglob("*.json")):
            runs[jf.relative_to(base).with_suffix("").as_posix()] = json.loads(jf.read_text(encoding="utf-8"))
    return runs


def ckpt_epochs(E: int) -> list[int]:
    return sorted({E // 4, E // 2, (3 * E) // 4, E} - {0})


def checkpoints(runs: dict[str, dict]) -> dict:
    out = {}
    for rid, r in runs.items():
        E = r["config"]["epochs"]
        acc = {h["epoch"]: 100 * h["val_clean_acc"] for h in r.get("history", [])}
        out[rid] = {f"ep{e:03d}": acc.get(e) for e in ckpt_epochs(E)}
    return out


def _t(s: str | None):
    return dt.datetime.fromisoformat(s) if s else None


def segments_section(runs: dict[str, dict]) -> dict:
    out = {}
    for rid, r in runs.items():
        segs = r.get("segments") or []
        gaps = []
        for a, b in zip(segs, segs[1:]):
            if _t(a.get("utc_end")) and _t(b.get("utc_start")):
                gaps.append({"after_epoch": a["end_epoch"],
                             "gap_hours": (_t(b["utc_start"]) - _t(a["utc_end"])).total_seconds() / 3600})
        out[rid] = {"n_segments": len(segs),
                    "segments": [{k: s.get(k) for k in ("start_epoch", "end_epoch", "utc_start", "utc_end", "duty",
                                                        "env", "freeze_commit")} for s in segs],
                    "gaps": gaps}
    return out


def val_summary(finals: dict[str, dict], families: dict = FAMILIES, flag_pt: float = 3.0) -> dict:
    """Pure (tested): final val-clean per cell/seed, mean, SD and the family warnings."""
    by_cell: dict[str, dict[str, float]] = {}
    for rid, r in finals.items():
        by_cell.setdefault(cell_of(rid), {})[rid] = 100 * r["final_val_clean_acc"]
    cells = {c: {"per_model": v, "S": len(v), "mean": statistics.mean(v.values()),
                 "sd": statistics.stdev(v.values()) if len(v) > 1 else None} for c, v in sorted(by_cell.items())}
    warn = {}
    for fam, cs in families.items():
        if all(c in cells for c in cs):
            mx = max(abs(cells[a]["mean"] - cells[b]["mean"]) for a in cs for b in cs)
            warn[fam] = {"max_pairwise_diff_pt": mx, "warning": mx > flag_pt}
    return {"cells": cells, "preliminary_clean_flag": warn,
            "note": "val-clean only; the clean-accuracy flag of prereg 6 is decided on the test subset in Phase 4"}


def s1_preview(ck: dict[str, dict], finals: dict[str, dict], families: dict = FAMILIES) -> dict:
    """DV23 per-family reading on val only: target = lowest mean final val-clean among the family's
    cells; for every other cell and model the frozen checkpoint nearest to the target."""
    means: dict[str, list[float]] = {}
    for rid, r in finals.items():
        means.setdefault(cell_of(rid), []).append(100 * r["final_val_clean_acc"])
    m = {c: statistics.mean(v) for c, v in means.items()}
    out = {}
    for fam, cells in families.items():
        if not all(c in m for c in cells):
            continue
        tgt_cell = min(cells, key=lambda c: m[c])
        tgt = m[tgt_cell]
        nearest = {}
        for rid in finals:
            c = cell_of(rid)
            if c in cells and c != tgt_cell:
                ep, acc = min(((k, v) for k, v in ck[rid].items() if v is not None), key=lambda kv: abs(kv[1] - tgt))
                nearest[rid] = {"checkpoint": ep, "val_clean_pt": acc, "residual_pt": acc - tgt}
        out[fam] = {"target_cell": tgt_cell, "target_pt": tgt, "nearest": nearest}
    return out


def cumulative_compute(compute_csv: Path, phase2_gpu_csv: Path, t_max: float, busy_util: int = 50) -> dict:
    """Cumulative GPU hours against T_max (Phase 3 audit LOW 5). compute_log.csv has no Phase 2 rows;
    Phase 2 is bounded from its 30-s GPU telemetry: upper = all samples x 30 s (monitored time),
    busy = samples with utilization >= busy_util % x 30 s (estimate)."""
    import csv
    by_phase: dict[str, float] = {}
    with compute_csv.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            by_phase[row["phase"]] = by_phase.get(row["phase"], 0.0) + float(row["gpu_hours"])
    n = busy = 0
    with phase2_gpu_csv.open(encoding="utf-8-sig") as f:
        for line in f:
            parts = [p.strip() for p in line.split(",")]
            if len(parts) < 6:
                continue
            n += 1
            try:
                busy += int(parts[5].rstrip(" %")) >= busy_util
            except ValueError:
                pass
    p2 = {"upper_monitored_h": n * 30 / 3600, "busy_estimate_h": busy * 30 / 3600, "samples": n,
          "source": phase2_gpu_csv.relative_to(ROOT).as_posix()}
    logged = sum(by_phase.values())
    return {"compute_log_by_phase_h": by_phase, "phase2_from_gpu_log": p2,
            "cumulative_upper_h": logged + p2["upper_monitored_h"], "T_max_h": t_max,
            "within_T_max": logged + p2["upper_monitored_h"] <= t_max,
            "note": "compute_log.csv has no Phase 2 rows; Phase 2 bounded from GPU telemetry (Phase 3 audit LOW 5)"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=str(RES / "logs" / "phase3_2026-11-17.log"))
    a = ap.parse_args()
    p3 = load([RES / "runs" / "phase3"])
    p1_train = load([RES / "runs" / "phase1" / "train"])
    log3 = json.loads((RES / "phase3_runs.json").read_text(encoding="utf-8"))
    done_ids = {r["run_id"] for r in log3["runs"] if r["status"] == "done"}
    p1_log = json.loads((RES / "phase1_runs.json").read_text(encoding="utf-8"))
    done_ids |= {r["run_id"] for r in p1_log["runs"] if r["status"] == "done"}
    allruns = {**p1_train, **p3}
    finals = {k: v for k, v in allruns.items() if k in done_ids}
    finals_main = {k: v for k, v in finals.items() if cell_of(k) != "V-A-long"}
    ck = checkpoints(finals)
    rep = {
        "n_phase3_runs": len(p3),
        "status_counts": {s: sum(r["status"] == s for r in log3["runs"]) for s in ("done", "broken")},
        "broken_runs": [r for r in log3["runs"] if r["status"] != "done"],
        "skipped_gradscaler_steps": {k: v.get("skipped_steps") for k, v in p3.items()},
        "compute": compute_section(p3),
        "segments": segments_section(p3),
        "interruptions": interruptions_section(Path(a.log).resolve()),
        "val_clean": val_summary(finals_main),
        "val_clean_v_a_long": val_summary({k: v for k, v in finals.items() if cell_of(k) == "V-A-long"}, {}),
        "val_clean_at_frozen_checkpoints_pt": ck,
        "s1_preview_val_only": s1_preview(ck, finals_main),
        "s1_preview_note": "S1 is not run in Phase 4 (DV25 c); this val-only preview only shows how far "
                           "checkpoint matching would have been from the target",
        "cumulative_compute": cumulative_compute(
            RES / "compute_log.csv", RES / "logs" / "phase2_gpu_log.csv",
            json.loads((ROOT / "configs" / "budget_lock.json").read_text(encoding="utf-8"))["T_max_hours"]),
        "interruption_record_note": "launch-log exit records are missing after hard terminations (sleep, reboot, "
                                    "kill); run segments plus '# STOPPED' log lines are the authoritative record "
                                    "(Phase 3 audit LOW 2)",
    }
    out = RES / "phase3_report.json"
    tmp = out.with_name(out.name + ".tmp")
    tmp.write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(out)
    c = rep["compute"]["total_hours"]
    print(f"phase3 runs={rep['n_phase3_runs']} status={rep['status_counts']} wall_h={c['wall_clock']:.2f} "
          f"sum_epoch_h={c['sum_epoch']:.2f} est_unthrottled_h={c['est_unthrottled']:.2f}")
    print("runs with restarts:", rep["interruptions"]["runs_with_restarts"])
    print("other log lines:", len(rep["interruptions"]["other_lines"]))
    for cell, v in rep["val_clean"]["cells"].items():
        print(f"  {cell}: S={v['S']} mean={v['mean']:.2f} sd={v['sd']:.2f}")
    for cell, v in rep["val_clean_v_a_long"]["cells"].items():
        print(f"  {cell}: S={v['S']} mean={v['mean']:.2f}")
    print("preliminary flag (val):", rep["val_clean"]["preliminary_clean_flag"])
    cc = rep["cumulative_compute"]
    print(f"cumulative compute: logged {cc['compute_log_by_phase_h']} + phase2 upper "
          f"{cc['phase2_from_gpu_log']['upper_monitored_h']:.1f} h (busy {cc['phase2_from_gpu_log']['busy_estimate_h']:.1f})"
          f" = {cc['cumulative_upper_h']:.1f} h of T_max {cc['T_max_h']}")


if __name__ == "__main__":
    main()
