"""Exploratory analyses X0 (V-A-long) and X3 (no extra training) on the main Phase 4 data
(prereg addendum v1 X0, X3, X-Y; X4 step 3). CPU only; no new attacks.

Input: results/phase4/per_model.json + unit.npz (frozen Phase 4 output) and the committed
results/phase4_analysis.json. Runs only after the confirmatory analysis is committed.
Intervals: frozen prereg 5.1 method (`phase4_analysis.contrast`) at 95 % unless stated.

X0 (c* aligned):
  L1 = V-A-long - V-A; L2 = 1/2[(V-A-long - R-A) + (V-B - R-B)];
  L3 = 1/2[(R-B - R-A) + (V-B - V-A-long)]; L4 = (V-B - R-B) - (V-A-long - R-A).
  Identities (checked): L2 - D_arch = L1/2, L3 - D_rec = -L1/2, L4 - D_int = -L1.
  L1 gets the non-directional prereg 3.3 label (exploratory). Main-text caution sentence only
  if the 95 % CI of L1 excludes 0 and |L1| >= delta. L2-L4 are paired with the main contrasts
  at 95 % (same method) and get the X0 pair labels (descriptive; no sentence), with the largest
  pairwise clean-accuracy difference of each contrast's cells side by side.
  Sensitivity (addendum X-K): seed-1 models of the MAIN cells removed (S = 4), V-A-long keeps all.
X3 (c* aligned, test subset; six main cells and V-A-long):
  X3a image-level overlap: per model the broken set = initially correct and broken after attack;
      Jaccard of two models restricted to images both classify correctly; cell-pair value = mean
      over all model pairs of the two cells; within-cell reference = mean over distinct seed pairs;
      95 % percentile CI by image bootstrap (B = 10,000, seed 20261110, one index vector per draw
      shared by all models).
  X3b success by location: distance of the patch centre in continuous coordinates
      ((x + s/2, y + s/2); the patch covers [x, x + s) x [y, y + s)) to the image centre (16, 16);
      four bins from the quartiles (numpy.quantile, method "linear") of the distances of ALL
      allowed c* aligned corners; a value on a cut point goes to the lower bin; per model bin ASR;
      cell value = seed mean; 95 % CI with the 5.1 method. Only aggregate rates are reported.
  X3c scale sensitivity: D_int on the probit scale (p = (k + 0.5)/(n + 1), as H3-logit), 95 %.
Output: results/x0_x3_analysis.json (+ p-values for the X-wide Holm table).

Usage: python scripts/x0_x3_analysis.py
"""
from __future__ import annotations

import copy
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from phase4_analysis import (MAIN4, W_ARCH, W_INT, W_REC, boot_weights, contrast, label,  # noqa: E402
                             load_data, m_asr)

ALPHA = 0.05
CELLS6 = ["R-A", "R-B", "V-A", "V-B", "R-Bm", "V-Bm"]
L_W = {"L1": {"V-A-long": 1., "V-A": -1.},
       "L2": {"V-A-long": .5, "R-A": -.5, "V-B": .5, "R-B": -.5},
       "L3": {"R-B": .5, "R-A": -.5, "V-B": .5, "V-A-long": -.5},
       "L4": {"V-B": 1., "R-B": -1., "V-A-long": -1., "R-A": 1.}}
L_MAIN = {"L2": ("arch", W_ARCH), "L3": ("rec", W_REC), "L4": ("int", W_INT)}
X3_SEED = 20261110


def without_main_seed1(d):
    """Copy of Data with slot 1 removed from the main cells only (V-A-long keeps all seeds)."""
    d2 = copy.copy(d)
    d2.models = {c: ({s: r for s, r in m.items() if s != 1} if c != "V-A-long" else dict(m))
                 for c, m in d.models.items()}
    return d2


def clean_maxdiff(d, config: str, cells: list[str]) -> float:
    mean = {c: float(np.mean([100.0 * d.get(r, config)["correct"].mean() for r in d.runs(c)])) for c in cells}
    return max(abs(mean[a] - mean[b]) for a, b in combinations(cells, 2))


def x0(d, cstar: int, W, delta: float) -> dict:
    from vitcnn.x_common import pair_label
    cs = f"s{cstar}a"
    out = {}
    for k, w in L_W.items():
        r = contrast(d, w, m_asr(d, cs), W, ALPHA, strict=True)
        r["clean_max_pairwise_diff_pt"] = clean_maxdiff(d, cs, list(w))
        out[k] = r
    out["L1"]["label"] = label(out["L1"]["theta"], *out["L1"]["ci"], delta, None) + " [exploratory]"
    lo, hi = out["L1"]["ci"]
    out["L1"]["caution_sentence"] = bool((lo > 0 or hi < 0) and abs(out["L1"]["theta"]) >= delta)
    for k, (nm, w) in L_MAIN.items():
        main = contrast(d, w, m_asr(d, cs), W, ALPHA, strict=True)
        out[k]["main_95"] = {"name": nm, "theta": main["theta"], "ci": main["ci"],
                             "clean_max_pairwise_diff_pt": clean_maxdiff(d, cs, MAIN4)}
        out[k]["pair_label"] = pair_label(main["ci"], out[k]["ci"], delta)
    ident = {"L2-arch": out["L2"]["theta"] - out["L2"]["main_95"]["theta"] - out["L1"]["theta"] / 2,
             "L3-rec": out["L3"]["theta"] - out["L3"]["main_95"]["theta"] + out["L1"]["theta"] / 2,
             "L4-int": out["L4"]["theta"] - out["L4"]["main_95"]["theta"] + out["L1"]["theta"]}
    if any(abs(v) > 1e-9 for v in ident.values()):
        raise RuntimeError(f"X0 identities violated: {ident}")
    out["identity_residuals"] = ident
    d2 = without_main_seed1(d)
    out["sensitivity_main_seed1_removed"] = {
        k: {"theta": r["theta"], "ci": r["ci"], "nu": r["nu"]}
        for k, r in ((k, contrast(d2, w, m_asr(d2, cs), W, ALPHA)) for k, w in L_W.items())}
    return out


# ------------------------------------------------------------------ X3a
def jaccard_boot(a: dict, b: dict, W: np.ndarray) -> np.ndarray:
    both = a["correct"] & b["correct"]
    ba, bb = a["best"] & both, b["best"] & both
    inter = (ba & bb).astype(np.float64)
    union = (ba | bb).astype(np.float64)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (W @ inter) / (W @ union)


def x3a(d, cstar: int, cells: list[str], B: int = 10000) -> dict:
    cs = f"s{cstar}a"
    rng = np.random.default_rng(X3_SEED)
    W = np.vstack([np.ones((1, d.n)), boot_weights(d.n, B, rng)])   # row 0 = point estimate
    cache = {}

    def jac(r1, r2):
        key = tuple(sorted((r1, r2)))
        if key not in cache:
            cache[key] = jaccard_boot(d.get(r1, cs), d.get(r2, cs), W)
        return cache[key]

    def summarise(pairs):
        if not pairs:
            return None
        v = np.nanmean(np.stack([jac(*p) for p in pairs]), 0)
        return {"value": float(v[0]), "ci": [float(np.nanquantile(v[1:], .025)), float(np.nanquantile(v[1:], .975))],
                "n_model_pairs": len(pairs)}
    out = {"within_cell": {}, "between_cells": {}}
    for c in cells:
        out["within_cell"][c] = summarise(list(combinations(d.runs(c), 2)))
    for c1, c2 in combinations(cells, 2):
        out["between_cells"][f"{c1}|{c2}"] = summarise([(r1, r2) for r1 in d.runs(c1) for r2 in d.runs(c2)])
    return out


# ------------------------------------------------------------------ X3b
def location_bins(cstar: int):
    """Cut points from all allowed aligned corners of size c* (pure; tested)."""
    from vitcnn.attack import GRID
    g = GRID[cstar]
    half = cstar / 2
    dists = np.array([np.hypot(x + half - 16, y + half - 16) for x in g for y in g])
    cuts = np.quantile(dists, [.25, .5, .75], method="linear")
    return cuts, dists


def bin_of(dist: np.ndarray, cuts: np.ndarray) -> np.ndarray:
    """Bin 0..3; a value equal to a cut point goes to the lower bin."""
    return np.searchsorted(cuts, dist, side="left")


def image_bins(idxs: np.ndarray, cstar: int, split: str = "test") -> np.ndarray:
    from vitcnn.attack import aligned_corner
    cuts, _ = location_bins(cstar)
    half = cstar / 2
    dist = np.array([np.hypot(x + half - 16, y + half - 16)
                     for x, y in (aligned_corner(split, int(i), cstar) for i in idxs)])
    return bin_of(dist, cuts)


def x3b(d, cstar: int, idxs: np.ndarray, cells: list[str], W) -> dict:
    cs = f"s{cstar}a"
    bins = image_bins(idxs, cstar)
    cuts, dists = location_bins(cstar)
    out = {"cut_points": cuts.tolist(), "corner_counts_per_bin": np.bincount(bin_of(dists, cuts), minlength=4).tolist(),
           "image_counts_per_bin": np.bincount(bins, minlength=4).tolist(), "bins": {}}
    for b in range(4):
        sel = bins == b

        def metric(Wm, r, sel=sel):
            a = d.get(r, cs)
            num, den = (a["best"] & a["correct"] & sel).astype(np.float64), (a["correct"] & sel).astype(np.float64)
            with np.errstate(invalid="ignore", divide="ignore"):
                return 100.0 * (Wm @ num) / (Wm @ den)
        out["bins"][str(b)] = {c: {k: v for k, v in contrast(d, {c: 1.}, metric, W, ALPHA).items()
                                   if k in ("theta", "ci", "nu", "cells")} for c in cells}
    return out


# ------------------------------------------------------------------ X3c
def m_probit(d, config: str):
    import torch

    def f(W, r):
        a = d.get(r, config)
        k = W @ (a["best"] & a["correct"]).astype(np.float64)
        n = W @ a["correct"].astype(np.float64)
        p = (k + 0.5) / (n + 1.0)
        return torch.special.ndtri(torch.from_numpy(p)).numpy()
    return f


def main() -> None:
    from vitcnn import provenance as PV
    PV.verify_freeze("phase4_eval", expected_files=["scripts/phase4_analysis.py", "scripts/stats_utils.py",
                                                    "configs/analysis.json"])
    PV.require_clean(["scripts/x0_x3_analysis.py", "src/vitcnn/x_common.py", "results/phase4_analysis.json"])
    rel = "results/phase4_analysis.json"
    if PV._git("ls-files", "--error-unmatch", rel).returncode != 0:
        raise SystemExit("the confirmatory analysis must be committed first (addendum X0, X4)")
    cfg = json.loads((ROOT / "configs" / "analysis.json").read_text(encoding="utf-8"))
    d, summ = load_data(RES / "phase4" / "per_model.json")
    cstar = summ["meta"]["c_star"]
    rng = np.random.default_rng(cfg["seed"])
    W = boot_weights(d.n, cfg["bootstrap_B"], rng)
    cells = [c for c in CELLS6 + ["V-A-long"] if d.runs(c)]
    idxs = next(iter(d.arr.values()))["idxs"]
    res = {"c_star": cstar, "n_images": d.n, "level": 1 - ALPHA, "status": "exploratory (addendum v1 X0, X3)",
           "X0": x0(d, cstar, W, cfg["delta_pt"]), "X3a": x3a(d, cstar, cells),
           "X3b": x3b(d, cstar, idxs, cells, W)}
    pr = contrast(d, W_INT, m_probit(d, f"s{cstar}a"), W, ALPHA, strict=True)
    res["X3c_probit_d_int"] = {k: pr[k] for k in ("theta", "ci", "nu", "p_two_sided")}
    res["p_values_for_X_holm_table"] = {f"x0|{k}": res["X0"][k]["p_two_sided"] for k in L_W} | \
        {"x3c|d_int_probit": pr["p_two_sided"]}
    res["meta"] = {**summ["meta"], "analysis_config": cfg}
    PV.atomic_write_json(RES / "x0_x3_analysis.json", res)
    print("L1", round(res["X0"]["L1"]["theta"], 2), [round(x, 2) for x in res["X0"]["L1"]["ci"]],
          res["X0"]["L1"]["label"], "caution:", res["X0"]["L1"]["caution_sentence"])


if __name__ == "__main__":
    main()
