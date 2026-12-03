"""Phase 1 report numbers, derived only from recorded artefacts (Phase 1 audit, 2026-11-13).

Reads results/runs/phase1/**.json, results/lr_selection.json, results/thermal_log.csv
and the Phase 1 log; writes results/phase1_report.json. Read-only with respect to
all other files. Not part of the training freeze (it changes no training result).

Outputs:
- compute: per run wall-clock seconds (what compute_log.csv calls "gpu_hours"),
  sum of per-epoch TRAINING seconds (`epoch_train_seconds` excludes the per-epoch
  validation pass, src/vitcnn/train.py), the non-epoch overhead
  (wall - sum_epoch: validation passes, resume-time checkpoint loading, checkpoint
  writes, and any pause that fell outside a training epoch; process start-up and
  data loading happen before the run timer starts and are NOT recorded anywhere),
  and an ESTIMATE of unthrottled seconds
  = n_epochs x reference epoch training time of the cell + the recorded overhead.
  The reference is the 10th percentile of all recorded epoch training times of the
  cell in Phase 1 (pilots and final runs share the per-epoch compute of a cell).
  The p10 term removes every slow-down seen in Phase 1 (throttle DV19-21, thermal
  guard, other programs, default CPU threading), i.e. it means "fastest observed
  conditions", not exactly "duty = 1"; the epoch part is therefore biased low.
  The overhead term is taken as recorded (may include some pause time).
- thermal: guard pause total summed over guard process segments (the counter in
  thermal_log.csv restarts at 0 when the guard restarts).
- interruptions: every launch ('>> run') and 'resumed at epoch' line with its line
  number in the Phase 1 log; 'exit', '# ' comment, Traceback and *Error/*Exception/
  KeyboardInterrupt lines go to other_lines.
- checkpoints: val-clean accuracy at epochs 50/100/150/200 of each final run.
- s1_preview_val_only (+ _global_reading): val-only preview of S1 (prereg 6, DV23).
- lr_points: pilot val-clean accuracies per cell and the selected multiplier.

Usage: python scripts/phase1_report.py [--log results/logs/phase1_2026-11-11.log]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def pctl(xs: list[float], q: float) -> float:
    xs = sorted(xs)
    if not xs:
        return float("nan")
    k = (len(xs) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def cell_of(run_id: str) -> str:
    # phase1/<kind>/<...>/<cell>/<leaf>  e.g. phase1/lr/default/V-A/x0.5, phase1/train/V-A/s1
    return run_id.split("/")[-2]


def load_runs() -> dict[str, dict]:
    runs = {}
    base = RES / "runs"
    for jf in sorted((base / "phase1").rglob("*.json")):
        runs[jf.relative_to(base).with_suffix("").as_posix()] = json.loads(jf.read_text(encoding="utf-8"))
    return runs


def compute_section(runs: dict[str, dict]) -> dict:
    by_cell: dict[str, list[float]] = {}
    for rid, r in runs.items():
        by_cell.setdefault(cell_of(rid), []).extend(h["epoch_train_seconds"] for h in r.get("history", []))
    ref = {c: pctl(v, 0.10) for c, v in by_cell.items()}
    per_run = {}
    for rid, r in runs.items():
        hist = r.get("history", [])
        n = len(hist)
        wall = r.get("wall_seconds", 0.0)
        s_ep = sum(h["epoch_train_seconds"] for h in hist)
        overhead = max(0.0, wall - s_ep)
        per_run[rid] = {
            "wall_seconds": wall,
            "sum_epoch_seconds": s_ep,
            "overhead_seconds": overhead,
            "n_epochs": n,
            "est_unthrottled_seconds": n * ref[cell_of(rid)] + overhead,
            "duty_last_process": (r.get("throttle") or {}).get("duty"),
        }
    keys = ("wall_seconds", "sum_epoch_seconds", "overhead_seconds", "est_unthrottled_seconds")
    tot = {k: sum(v[k] for v in per_run.values()) / 3600 for k in keys}
    return {"reference_epoch_seconds_p10": ref, "per_run": per_run,
            "total_hours": {"wall_clock": tot["wall_seconds"], "sum_epoch": tot["sum_epoch_seconds"],
                            "overhead": tot["overhead_seconds"], "est_unthrottled": tot["est_unthrottled_seconds"]},
            "note": "compute_log.csv column 'gpu_hours' = wall-clock hours of the training process "
                    "(upper bound; includes throttle, thermal pauses and slow-downs from other programs). "
                    "sum_epoch = training time of completed epochs only (no validation pass). "
                    "overhead = wall - sum_epoch (validation, resume-time checkpoint loading, checkpointing, "
                    "pauses outside epochs; process start-up and data loading are not recorded). "
                    "est_unthrottled = n_epochs x p10 epoch training time of the cell + overhead; the epoch "
                    "part reflects the fastest observed conditions and is biased low."}


def thermal_section(p: Path | None = None) -> dict:
    p = p or RES / "thermal_log.csv"
    if not p.exists():
        return {"available": False}
    rows = list(csv.DictReader(p.open(encoding="utf-8")))
    segments, cur, prev = [], 0.0, -1.0
    pauses = 0
    for r in rows:
        v = float(r["paused_seconds_total"] or 0)
        if v < prev:            # guard restarted: counter reset
            segments.append(cur)
            cur = 0.0
        cur, prev = max(cur, v), v
        pauses += r["event"] == "PAUSE"
    segments.append(cur)
    return {"available": True, "first": rows[0]["timestamp"], "last": rows[-1]["timestamp"],
            "pause_events": pauses, "segment_totals_seconds": segments,
            "logged_pause_seconds_total": sum(segments),
            "not_logged": "a ~4 min freeze on 2026-11-12 14:16-14:20 caused by the first guard "
                          "version (suspend count build-up) is not in thermal_log.csv (PROGRESS.md)"}


def interruptions_section(log: Path) -> dict:
    out: dict[str, list] = {}
    pat_launch, pat_res = re.compile(r"^>> (\S+)"), re.compile(r"^\[(\S+)\] resumed at epoch (\d+)")
    other = []
    for i, line in enumerate(log.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if m := pat_launch.match(line):
            out.setdefault(m.group(1), []).append({"line": i, "event": "launch"})
        elif m := pat_res.match(line):
            out.setdefault(m.group(1), []).append({"line": i, "event": "resumed", "epoch": int(m.group(2))})
        elif (line.startswith("exit ") or line.startswith("# ")
              or re.search(r"\bTraceback\b|\b[\w.]*(Error|Exception|KeyboardInterrupt)\b:", line)):
            other.append({"line": i, "text": line.strip()[:200]})
    summary = {rid: {"launches": sum(e["event"] == "launch" for e in ev),
                     "resumed_at": [e["epoch"] for e in ev if e["event"] == "resumed"],
                     "lines": [e["line"] for e in ev]}
               for rid, ev in out.items()}
    log = log.resolve()
    try:
        log_name = log.relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        log_name = log.as_posix()
    return {"log": log_name, "per_run": summary,
            "runs_with_restarts": sorted(k for k, v in summary.items() if v["launches"] > 1),
            "other_lines": other}


def checkpoint_section(runs: dict[str, dict]) -> dict:
    out = {}
    for rid, r in runs.items():
        if "/train/" not in rid:
            continue
        acc = {h["epoch"]: 100 * h["val_clean_acc"] for h in r.get("history", [])}
        out[rid] = {f"ep{e:03d}": acc.get(e) for e in (50, 100, 150, 200)}
    return out


FAMILIES = {"H1/H2/H3": ["R-A", "R-B", "V-A", "V-B"], "H4": ["R-B", "V-B", "R-Bm", "V-Bm"]}


def s1_preview_section(runs: dict[str, dict], families: dict = FAMILIES, global_target: bool = False) -> dict:
    """Val-only preview of the exploratory S1 matching (prereg 6), read PER CONTRAST
    FAMILY (DV23): target = lowest mean final val-clean among the family's cells;
    for every other cell and seed the frozen checkpoint (ep 50/100/150/200) nearest
    to the target is chosen and the residual gap reported. Phase 4 repeats this.
    global_target=True gives the alternative reading (target = lowest cell over all
    families) as a sensitivity check (DV23)."""
    ck = checkpoint_section(runs)
    by_cell: dict[str, dict[str, dict]] = {}
    for rid, v in ck.items():
        by_cell.setdefault(cell_of(rid), {})[rid] = v
    all_means = {c: statistics.mean(v["ep200"] for v in d.values()) for c, d in by_cell.items()}
    out = {}
    for fam, cells in families.items():
        means = {c: all_means[c] for c in cells if c in all_means}
        if len(means) != len(cells):
            continue
        if global_target:
            means = {c: all_means[c] for c in set(cells) | {min(all_means, key=all_means.get)}}
        tgt_cell = min(means, key=means.get)
        tgt = means[tgt_cell]
        nearest = {}
        for c in cells:
            if c == tgt_cell or c not in by_cell:
                continue
            for rid, v in by_cell[c].items():
                ep, acc = min(v.items(), key=lambda kv: abs(kv[1] - tgt))
                nearest[rid] = {"checkpoint": ep, "val_clean_pt": acc, "residual_pt": acc - tgt}
        out[fam] = {"target_cell": tgt_cell, "target_pt": tgt, "nearest": nearest}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=str(RES / "logs" / "phase1_2026-11-11.log"))
    a = ap.parse_args()
    runs = load_runs()
    lr = json.loads((RES / "lr_selection.json").read_text(encoding="utf-8"))
    rep = {
        "n_runs": len(runs),
        "compute": compute_section(runs),
        "thermal": thermal_section(),
        "interruptions": interruptions_section(Path(a.log).resolve()),
        "val_clean_at_frozen_checkpoints_pt": checkpoint_section(runs),
        "s1_preview_val_only": s1_preview_section(runs),
        "s1_preview_val_only_global_reading": s1_preview_section(runs, global_target=True),
        "lr_points_pt": {c: {"points": v["points"], "selected": v["selected"]} for c, v in lr["cells"].items()},
    }
    out = RES / "phase1_report.json"
    tmp = out.with_name(out.name + ".tmp")
    tmp.write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(out)
    c = rep["compute"]["total_hours"]
    print(f"runs={rep['n_runs']} wall_h={c['wall_clock']:.2f} sum_epoch_h={c['sum_epoch']:.2f} "
          f"overhead_h={c['overhead']:.2f} est_unthrottled_h={c['est_unthrottled']:.2f}")
    t = rep["thermal"]
    print(f"thermal pause events={t.get('pause_events')} segments={t.get('segment_totals_seconds')} total_s={t.get('logged_pause_seconds_total')}")
    print("runs with restarts:")
    for k in rep["interruptions"]["runs_with_restarts"]:
        v = rep["interruptions"]["per_run"][k]
        print(f"  {k}: launches={v['launches']} resumed_at={v['resumed_at']} log_lines={v['lines']}")
    print("other log lines:", rep["interruptions"]["other_lines"])
    print("val-clean at frozen checkpoints (pt):")
    for k, v in rep["val_clean_at_frozen_checkpoints_pt"].items():
        print(f"  {k}: " + " / ".join(f"{x:.2f}" for x in v.values()))
    for key in ("s1_preview_val_only", "s1_preview_val_only_global_reading"):
        print(f"{key}:")
        for fam, v in rep[key].items():
            print(f"  {fam}: target {v['target_cell']} {v['target_pt']:.2f}; " + "; ".join(
                f"{k.split('/')[-2]}/{k.split('/')[-1]} {n['checkpoint']} resid {n['residual_pt']:+.2f}"
                for k, n in v["nearest"].items()))
    print("reference epoch s (p10):", {k: round(v, 1) for k, v in rep["compute"]["reference_epoch_seconds_p10"].items()})


if __name__ == "__main__":
    main()
