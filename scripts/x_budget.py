"""X budget estimate at step 4 (prereg addendum v1 X4 "Bütçe"; addendum v2 X8-S incl. B13; DV28, DV29).

Rough PLANNING estimate, not a result. Writes results/planning/x_budget.json and applies the
mechanical step-4 rule of addendum v2 X8-S: if the X1 + X8 (+ X-alpha) estimate exceeds
T_max,X = 300 unthrottled hours, X8 is dropped; nothing else changes. Only durations are used.

Cost model (GPU hours; method of X8-S B13):
- Training and pilots: 10th percentile of the measured Phase 3 epoch training times of the same
  (architecture, recipe) on CIFAR-10 (same image size and training-set size); no overhead factor.
  Training: 4 cells x 3 seeds x E epochs. Pilots: at most 4 LR points x floor(E/4) epochs per cell,
  plus the R-A determinism re-run.
- Test attacks: the measured PHASE 4 speed, per cell at the CIFAR-10 c* aligned configuration:
  seconds per attacked image, separately for restart 0 and restarts >= 1 (from consecutive npz
  modification times in results/phase4/raw, gaps > 60 min dropped as pauses, divided by the number
  of attacked images of the file), and the mean fraction of attacked images per restart. Cost =
  N_test x 3 seeds x 2 losses x sum_r fraction_r x rate_r, for 1 or 2 configurations.
  Fallback if Phase 4 timings are missing: the Phase 2 model of scripts/dv25_estimate.py.
- Attack-val and X-T rows (no early stop, attack-val regime): the Phase 2 speed (t_full = Phase 2
  time per 1,000 attack-val images per (config, loss, restart); restarts r >= 1 cost survivors x
  t_full), CIFAR-10 seed-1 survivors (assumed to transfer), costed at s4a (upper side).
  attack-val: 3 sizes x 2 losses x R restarts; X-T: R more restarts, the K = 800 run with R
  restarts, 2R noise draws and the random search (both costed as 0.1 t_full).
- X-alpha (DV27 g iii): 6 cells x 2 losses x one full K = 1,000 r0 run at alpha = 0.025, at s4a; plus the
  same at s4o (DV32 a; re-audit 2026-11-28 N1), costed with the same s4a times.
The output records the SHA256 of this script; `x_common.step_gate` accepts the budget only if it equals
the hash in the X freeze record (re-audit N6).
Main Phase 4 and S-G3b are not counted (main budget).

Usage: python scripts/x_budget.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

T_MAX_X = 300.0
CELLS = ["R-A", "R-B", "V-A", "V-B"]
N_TEST = {"x1": 2000, "x8": 1000}
PAUSE_S = 3600.0
NPZ_RE = re.compile(r"a[0-9.]+_K\d+_r(\d+)\.npz$")


def epoch_p10() -> dict:
    """10th percentile epoch training seconds per CIFAR-10 cell from Phase 3 run JSONs."""
    out = {}
    for c in CELLS:
        secs = []
        for p in (RES / "runs" / "phase3" / "train" / c).glob("s*.json"):
            r = json.loads(p.read_text(encoding="utf-8"))
            secs += [h["epoch_train_seconds"] for h in r.get("history", [])]
        out[c] = float(np.percentile(secs, 10)) if secs else None
    return out


def phase4_rates(records: list[dict], cstar: int, n_images: int) -> dict | None:
    """Pure (tested). records: one per Phase 4 PGD npz in modification-time order, with keys
    mtime (s), cell, config, r, n_ran. Returns per cell {"rate": {"r0": s/img, "rr": s/img},
    "frac": {r: mean fraction of attacked images}} at the c* aligned configuration, or None."""
    cfg = f"s{cstar}a"
    rates: dict = {}
    fracs: dict = {}
    for a, b in zip(records, records[1:]):
        dt = b["mtime"] - a["mtime"]
        if b["config"] != cfg or b["n_ran"] == 0 or not 0 < dt < PAUSE_S:
            continue
        rates.setdefault((b["cell"], "r0" if b["r"] == 0 else "rr"), []).append(dt / b["n_ran"])
    for rec in records:
        if rec["config"] == cfg:
            fracs.setdefault((rec["cell"], rec["r"]), []).append(rec["n_ran"] / n_images)
    out = {}
    for c in CELLS:
        if (c, "r0") not in rates:
            return None
        rr = rates.get((c, "rr"), rates[(c, "r0")])
        out[c] = {"rate": {"r0": float(np.median(rates[(c, "r0")])), "rr": float(np.median(rr))},
                  "frac": {r: float(np.mean(v)) for (cc, r), v in fracs.items() if cc == c}}
    return out


def phase4_records() -> tuple[list[dict], int] | tuple[None, None]:
    summ_p = RES / "phase4" / "per_model.json"
    if not summ_p.exists():
        return None, None
    summ = json.loads(summ_p.read_text(encoding="utf-8"))
    root = ROOT / summ["meta"]["cache"]
    cell_of = {u["run_id"]: u["cell"] for u in summ["units"].values()}
    recs = []
    for p in root.rglob("*.npz"):
        m = NPZ_RE.search(p.name)
        if not m:
            continue
        rel = p.relative_to(root).parts            # <run_id parts...>/<config>/<loss>/<file>
        run_id, config = "/".join(rel[:-3]), rel[-3]
        if run_id not in cell_of:
            continue
        with np.load(p) as z:
            n_ran = int(z["ran"].sum())
        recs.append({"mtime": p.stat().st_mtime, "cell": cell_of[run_id], "config": config,
                     "r": int(m.group(1)), "n_ran": n_ran})
    recs.sort(key=lambda r: r["mtime"])
    return recs, summ["meta"]["n_images"]


def test_hours_phase4(p4: dict, n_test: int, R: int, n_cfg: int) -> float:
    """Pure (tested): N_test x 3 seeds x 2 losses x sum_r frac_r x rate_r x configurations."""
    total = 0.0
    for c in CELLS:
        per_img = sum(p4[c]["frac"].get(r, 0.0) * (p4[c]["rate"]["r0"] if r == 0 else p4[c]["rate"]["rr"])
                      for r in range(R))
        total += n_test * 3 * 2 * per_img * n_cfg
    return total / 3600


def study_hours(ep: dict, E: int, R: int, tf: dict, f0: dict, surv: dict, n_test: int,
                two_configs: bool = True, p4: dict | None = None) -> dict:
    """Pure cost model (tested)."""
    train = sum(3 * E * ep[c] for c in CELLS) / 3600
    pilots = (sum(4 * (E // 4) * ep[c] for c in CELLS) + (E // 4) * ep["R-A"]) / 3600
    av = xt = test2 = 0.0
    for c in CELLS:
        t, s, f = tf[c] / 60, surv[(c, "s4a")], f0[(c, "s4a")]
        per_loss_full = t * (1 + s * (R - 1))
        av += 3 * 2 * per_loss_full
        xt += 2 * (t * s * R) + 2 * 0.8 * per_loss_full + 0.2 * t
        test2 += 3 * 2 * (f * t + s * t * (R - 1)) * (n_test / 1000) * (2 if two_configs else 1)
    n_cfg = 2 if two_configs else 1
    test = test_hours_phase4(p4, n_test, R, n_cfg) if p4 is not None else test2
    return {"training": train, "lr_pilots_and_determinism": pilots, "attack_val_c_star": av,
            "xt_checks": xt, "test_evaluation_upper": test,
            "test_source": "phase4 measured speed" if p4 is not None else "phase2 fallback",
            "total": train + pilots + av + xt + test}


def main() -> None:
    from dv25_estimate import stats, t_full
    from vitcnn.provenance import file_hashes, head, require_clean
    require_clean(["results/phase2/phase2_report.json", "configs/budget_lock.json"])   # re-audit N5
    rep2 = json.loads((RES / "phase2" / "phase2_report.json").read_text(encoding="utf-8"))
    base = RES / "phase2" / "raw" / "70505bc8d635"
    f0, surv = stats(base)
    tf = t_full(base)
    E = json.loads((ROOT / "configs" / "budget_lock.json").read_text(encoding="utf-8"))["E"]
    R = rep2["R"]["selected"]
    ep = epoch_p10()
    if any(v is None for v in ep.values()):
        raise SystemExit(f"Phase 3 epoch times missing: {ep}")
    recs, n4 = phase4_records()
    p4 = phase4_rates(recs, rep2["selection"]["c_star"], n4) if recs else None
    rows = {s: study_hours(ep, E, R, tf, f0, surv, N_TEST[s], True, p4) for s in ("x1", "x8")}
    x_alpha_s4a = sum(2 * tf[c] / 60 for c in tf)
    x_alpha = 2 * x_alpha_s4a   # s4a (DV27 g iii) + s4o (DV32 a)
    total = rows["x1"]["total"] + rows["x8"]["total"] + x_alpha
    decision = "run X8" if total <= T_MAX_X else "drop X8 (addendum v2 X8-S step-4 rule)"
    out = {"note": "rough planning estimate (unthrottled GPU hours); not a result",
           "epoch_seconds_p10_phase3": ep, "t_full_min_per_1000_phase2": tf, "phase4_rates": p4,
           "R": R, "E": E, "studies": rows, "x_alpha": x_alpha,
           "x_alpha_parts": {"s4a_DV27_g_iii": x_alpha_s4a, "s4o_DV32_a": x_alpha_s4a},
           "total_x": total, "T_max_X": T_MAX_X, "step4_decision": decision,
           "code_commit": head(), "x_budget_py_sha256": file_hashes(["scripts/x_budget.py"])["scripts/x_budget.py"]}
    from vitcnn.provenance import atomic_write_json
    atomic_write_json(RES / "planning" / "x_budget.json", out)
    print(json.dumps({k: round(v["total"], 1) for k, v in rows.items()}), "X-alpha", round(x_alpha, 1),
          "total", round(total, 1), "->", decision)


if __name__ == "__main__":
    main()
