"""Phase 0: budget estimate and E/S/T_max lock (prereg 8; DV5, DV12).

Reads results/phase0/timing/*.json, uses the SLOWER of the two execution modes
(DV5), computes the prereg Sec. 8 estimate for E in {100, 150, 200} with the
upper-bound attack settings (K = 1000, R = 10), applies the DV12 selection
rule and writes:
- results/phase0/budget_estimate.json  every component, every E, both scenarios
- configs/budget_lock.json             locked E, S per cell, T_max (refuses to
                                       overwrite an existing lock)

Usage: python scripts/phase0_budget_lock.py [--dry-run]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TIMING = ROOT / "results" / "phase0" / "timing"
T_MAX_HOURS = 336.0           # DV12, written before the measurements
E_CHOICES = (200, 150, 100)   # largest first (DV12)
CELLS = {"R-A": ("resnet18", "A"), "R-B": ("resnet18", "B"), "V-A": ("vit", "A"), "V-B": ("vit", "B"),
         "R-Bm": ("resnet18", "B"), "V-Bm": ("vit", "B")}   # B-mix costs the same as B
N_TEST, N_AVAL, N_G5 = 2000, 1000, 200
CONFIGS_MAIN, LIT_EXTRA, WOK = 5, 1, 4      # Gu-style reuses s4a (prereg 4.7)
LOSSES = 2
FALLBACKS = [("full", {}), ("fallback1", {"R-Bm": 3, "V-Bm": 3}),
             ("fallback2", {c: 3 for c in CELLS})]


def load_timing() -> tuple[dict, dict, dict]:
    epoch, step, micro = {}, {}, {}
    for p in TIMING.glob("*.json"):
        r = json.loads(p.read_text(encoding="utf-8"))
        if r["what"] == "train":
            key = (r["arch"], r["recipe"])
            epoch[key] = max(epoch.get(key, 0.0), r["median_measured_epoch_seconds"])  # slower mode
            if r["mode"] == "default":
                micro[key] = r.get("micro_batch")
        elif r["what"] == "attack":
            step[r["arch"]] = max(step.get(r["arch"], 0.0), r["median_step_seconds"])
    return epoch, step, micro


def estimate(E: int, S: dict, K: int, R: int, epoch: dict, step: dict) -> dict:
    t_ep = {c: epoch[CELLS[c]] for c in CELLS}
    arch = {c: CELLS[c][0] for c in CELLS}
    train = sum(S[c] * E * t_ep[c] for c in CELLS)
    lr_grid = sum(4 * (E // 4) * t_ep[c] for c in CELLS)        # <= 4 grid points incl. edge extension
    det_gate = 4 * (E // 4) * max(t_ep["R-A"], t_ep["V-B"])      # rerun + 2 deterministic runs (upper)
    va_long = 3 * 2 * E * t_ep["V-A"]
    batches = lambda n: math.ceil(n / 256)  # noqa: E731
    per_cfg = lambda a, n, k, r: batches(n) * k * r * LOSSES * step[a]  # noqa: E731
    # Phase 2 on attack-val with the six seed-1 models (prereg 4.4, 9)
    calib = 0.0
    for c in CELLS:
        a = arch[c]
        calib += 3 * per_cfg(a, N_AVAL, 200, 1) * CONFIGS_MAIN                       # alpha step
        calib += sum(per_cfg(a, N_AVAL, k, 1) for k in (100, 200, 400, 800, 1000)) * CONFIGS_MAIN  # K step
        calib += per_cfg(a, N_AVAL, K, R) * CONFIGS_MAIN                              # R step (nested)
        calib += per_cfg(a, N_AVAL, K, R) * CONFIGS_MAIN                              # G3: 2R (extra R)
        calib += per_cfg(a, N_AVAL, K, R) * LIT_EXTRA                                 # G6 Bai-style
        calib += batches(N_G5) * 1000 * step[a] / 3                                   # G5 (forward only)
    sigma = 2 * per_cfg("vit", N_AVAL, K, R)                                           # V-A seeds 2-3 at c*
    n_models = {c: S[c] for c in CELLS}
    phase4 = sum(n_models[c] * per_cfg(arch[c], N_TEST, K, R) * (CONFIGS_MAIN + LIT_EXTRA + WOK) for c in CELLS)
    phase4 += 3 * per_cfg("vit", N_TEST, K, R) * (CONFIGS_MAIN + LIT_EXTRA + WOK)       # V-A-long
    s1 = sum(n_models[c] * per_cfg(arch[c], N_TEST, K, R) for c in CELLS)              # upper bound
    noise = sum(n_models[c] * batches(N_TEST) * 2 * R * (CONFIGS_MAIN + LIT_EXTRA) * step[arch[c]] / 3
                for c in CELLS)
    parts = {"train_main": train, "lr_grid": lr_grid, "determinism_gate": det_gate, "va_long_train": va_long,
             "phase2_attack": calib + sigma, "phase4_attack": phase4, "s1_upper_bound": s1, "noise_controls": noise}
    parts = {k: v / 3600 for k, v in parts.items()}
    parts["total_hours"] = sum(parts.values())
    return parts


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--decision", default=None, help="documented override, e.g. DV13")
    ap.add_argument("--E", type=int, default=None)
    ap.add_argument("--S", type=int, default=None)
    ap.add_argument("--tmax", type=float, default=None)
    args = ap.parse_args()
    epoch, step, micro = load_timing()
    missing = [k for k in set(CELLS.values()) if k not in epoch] + [a for a in ("resnet18", "vit") if a not in step]
    if missing:
        raise SystemExit(f"missing timing measurements: {missing}")
    table = {}
    for E in E_CHOICES:
        for name, over in FALLBACKS:
            S = {c: over.get(c, 5) for c in CELLS}
            table[f"E{E}_{name}"] = {"E": E, "S": S,
                                     "upper": estimate(E, S, 1000, 10, epoch, step),
                                     "central_info_only": estimate(E, S, 400, 3, epoch, step)}
    choice = None
    for name, _ in FALLBACKS:
        for E in E_CHOICES:
            if name != "full" and E != 100:
                continue   # DV12: fallback order is applied with E = 100
            row = table[f"E{E}_{name}"]
            if row["upper"]["total_hours"] <= T_MAX_HOURS:
                choice = (E, name)
                break
        if choice:
            break
    t_max, note = T_MAX_HOURS, "fits under T_max"
    if choice is None:
        choice = (100, "fallback2")
        t_max = math.ceil(table["E100_fallback2"]["upper"]["total_hours"])
        note = "DUR case handled by DV1/DV12: E=100, fallback (2), T_max raised to the estimate"
    E, name = choice
    if args.decision:  # documented override of the DV12 rule (docs/deviations.md)
        E, name, t_max = args.E, "full" if args.S == 5 else "fallback2", args.tmax
        note = f"{args.decision}: E={E}, S={args.S} in all cells, T_max={t_max} h (see docs/deviations.md)"
    row = table[f"E{E}_{name}"]
    lock = {"locked_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "E": E, "S": {**row["S"], "V-A-long": 3}, "T_max_hours": t_max, "selection": name, "note": note,
            "micro_batch_recipe_B": {f"{a}": micro.get((a, "B")) for a in ("resnet18", "vit")},
            "estimate_upper_hours": row["upper"]["total_hours"],
            "estimate_central_hours": row["central_info_only"]["total_hours"],
            "rule": f"docs/deviations.md {args.decision or 'DV12'}"}
    out = {"epoch_seconds_slower_mode": {f"{a}/{r}": v for (a, r), v in epoch.items()},
           "attack_step_seconds_slower_mode": step, "T_max_hours_rule": T_MAX_HOURS, "table": table, "lock": lock}
    est_path = ROOT / "results" / "phase0" / "budget_estimate.json"
    est_path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: {"upper_h": round(v["upper"]["total_hours"], 1),
                          "central_h": round(v["central_info_only"]["total_hours"], 1)} for k, v in table.items()},
                     indent=1))
    print("LOCK:", json.dumps(lock))
    lock_path = ROOT / "configs" / "budget_lock.json"
    if args.dry_run:
        return
    if lock_path.exists():
        raise SystemExit("configs/budget_lock.json already exists; a change would be a deviation (prereg 8)")
    lock_path.write_text(json.dumps(lock, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
