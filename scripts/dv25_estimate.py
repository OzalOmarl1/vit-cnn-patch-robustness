"""Planning estimate behind DV25 (compute-driven scope reduction, 2026-11-15).

Read-only on results/phase2/raw (attack-val npz of the K stage; no test data).
Writes results/planning/dv25_estimate.json. This is a rough PLANNING estimate,
not a result; it is used only to compare the frozen full scope with the DV25 scope.

Cost model (GPU minutes):
- t_full[cell]: median wall time of the K = 1000, r0 runs of the cell in Phase 2
  (1,000 attack-val images, all initially-correct images active, no early stop),
  from consecutive npz modification times (gaps > 60 min dropped = pauses).
- With early stop (Phase 4, DV13): a run costs f0 = mean over attacked images of
  (first success iterate + 1, or K if no success) / K, times t_full.
- A restart r >= 1 attacks only survivors (DV13) and is costed as survivors x t_full
  (survivors are assumed to run all K steps: upper side).
- Phase 2 has no early stop: r0 = t_full, restarts = survivors x t_full.
- Images scale linearly (Phase 4 N / 1,000). Survivor and f0 values come from the
  seed-1 models on attack-val and are assumed to transfer to seeds 2-5 and to test.
- Phase 3 training: Phase 1 p10 epoch training time x 200 epochs x 1.05 overhead.
"""
from __future__ import annotations

import json
import statistics
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CELLS = ["R-A", "R-B", "V-A", "V-B", "R-Bm", "V-Bm"]
MAIN4 = ["R-A", "R-B", "V-A", "V-B"]
CFGS = ["s4a", "s4o", "s8a", "s8o", "s12a"]
K = 1000


def stats(base: Path):
    f0, surv = {}, {}
    for c in CELLS:
        for g in CFGS:
            fr, sv = [], []
            for loss in ("ce", "margin"):
                z = np.load(base / f"{c}_s1" / g / loss / f"a0.05_K{K}_r0.npz")
                ran, s, fi = z["ran"], z["success"], z["first_iter"]
                fr.append(float(np.where(s, fi + 1, K)[ran].mean() / K))
                sv.append(float(1 - s[ran].mean()))
            f0[(c, g)], surv[(c, g)] = float(np.mean(fr)), float(np.mean(sv))
    return f0, surv


def t_full(base: Path) -> dict:
    fs = sorted(base.rglob("*.npz"), key=lambda p: p.stat().st_mtime)
    d = {c: [] for c in CELLS}
    for a, b in zip(fs, fs[1:]):
        if f"_K{K}_r0" in b.name:
            dt = (b.stat().st_mtime - a.stat().st_mtime) / 60
            cell = b.relative_to(base).parts[0].rsplit("_", 1)[0]
            if dt < 60:
                d[cell].append(dt)
    return {c: statistics.median(v) for c, v in d.items()}


def run_cost(f0, sv, t, R, early_stop):
    return t * ((f0 if early_stop else 1.0) + (R - 1) * sv)


def phase4(f0, surv, tf, S, N, R, cfg_main, cfg_bmix, wok, bai, valong_cfgs):
    tot = 0.0
    for c in CELLS:
        cfgs = cfg_main if c in MAIN4 else cfg_bmix
        per_model = sum(2 * run_cost(f0[(c, g)], surv[(c, g)], tf[c], R, True) for g in cfgs)
        per_model += wok * 2 * run_cost(f0[(c, "s4a")], surv[(c, "s4a")], tf[c], R, True)   # worst-of-k ~ 4 x c*
        per_model += bai * 2 * run_cost(f0[(c, "s4a")], surv[(c, "s4a")], tf[c], R, True)   # Bai ~ c* cost (assumption)
        tot += S[c] * per_model * N / 1000
    tot += 3 * sum(2 * run_cost(f0[("V-A", g)], surv[("V-A", g)], tf["V-A"], R, True) for g in valong_cfgs) * N / 1000
    return tot / 60


def main() -> None:
    base = next((ROOT / "results" / "phase2" / "raw").iterdir())
    f0, surv = stats(base)
    tf = t_full(base)
    p1 = json.loads((ROOT / "results" / "phase1_report.json").read_text(encoding="utf-8"))
    ep = p1["compute"]["reference_epoch_seconds_p10"]
    done_seeds = {c: 1 for c in CELLS} | {"V-A": 3}
    train5 = sum((5 - done_seeds[c]) * 200 * ep[c] * 1.05 for c in CELLS) / 3600
    valong = 3 * 400 * ep["V-A"] * 1.05 / 3600
    cstar = "s4a"   # every cell's s8a ASR at R = 1 is already > 90 for some cell -> c* = 4 (prereg 4.5)
    # Phase 2 remaining under DV25 (R in {1, 3}; G3 at 2R = 6), restarts beyond those cached
    cached = {p.relative_to(base).as_posix() for p in base.rglob("*.npz")}
    p2 = 0.0
    for c in CELLS:
        for g in CFGS:
            for loss in ("ce", "margin"):
                for r in range(1, 6):
                    if f"{c}_s1/{g}/{loss}/a0.05_K{K}_r{r}.npz" not in cached:
                        p2 += surv[(c, g)] * tf[c]
    p2 += 2 * 2 * run_cost(f0[("V-A", cstar)], surv[("V-A", cstar)], tf["V-A"], 3, False)   # sigma
    p2 += 2 * 2 * run_cost(0.5, 0.5, max(tf["V-B"], tf["R-A"]), 3, False)                  # G6 Bai (assumed)
    p2 /= 60
    full = phase4(f0, surv, tf, {c: 5 for c in CELLS}, 2000, 10, CFGS, CFGS, 4, 1, CFGS)
    full_r10_p2 = sum(surv[(c, g)] * tf[c] * 2 * (19 - 5) for c in CELLS for g in CFGS) / 60   # R to 10 + G3 to 20
    dv25 = phase4(f0, surv, tf, {c: 5 for c in CELLS}, 1000, 3, CFGS, [cstar], 0, 0, [cstar])
    out = {
        "note": "rough planning estimate (scripts/dv25_estimate.py docstring); not a result",
        "source_cache": base.relative_to(ROOT).as_posix(),
        "t_full_min_per_1000_images": tf,
        "early_stop_cost_fraction_r0": {f"{c}|{g}": round(v, 3) for (c, g), v in f0.items()},
        "survivor_fraction_r0": {f"{c}|{g}": round(v, 3) for (c, g), v in surv.items()},
        "frozen_scope_hours": {"phase2_remaining_R10_G3_20_extra_vs_dv25": round(full_r10_p2, 1),
                               "phase3_train_S5": round(train5 + valong, 1),
                               "phase4_S5_N2000_R10_all_configs_wok_bai": round(full, 1)},
        "dv25_scope_hours": {"phase2_remaining": round(p2, 1),
                             "phase3_train_S5": round(train5 + valong, 1),
                             "phase4_S5_N1000_R3": round(dv25, 1)},
    }
    out["frozen_scope_hours"]["total"] = round(p2 + sum(out["frozen_scope_hours"].values()), 1)
    out["dv25_scope_hours"]["total"] = round(sum(out["dv25_scope_hours"].values()), 1)
    dst = ROOT / "results" / "planning" / "dv25_estimate.json"
    dst.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in ("t_full_min_per_1000_images", "frozen_scope_hours", "dv25_scope_hours")},
                     indent=1))


if __name__ == "__main__":
    main()
