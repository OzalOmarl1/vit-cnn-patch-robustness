"""Phase 4 analysis: hypotheses H1-H5, H3-logit and secondary contrasts (prereg 3, 5, 6; DV25).

Input: results/phase4/per_model.json + unit.npz files written by scripts/phase4.py.
Output: results/phase4_analysis.json. No new attacks; CPU only.

Primary interval (prereg 5.1): theta = sum_c w_c mean_c; V_seed = sum_c w_c^2 s_c^2 / S_c;
V_img = variance of theta over B image-bootstrap draws (one index vector per draw, applied to
all models; the initially-correct set is recomputed); CI = theta +- t_{1-a/2, nu} sqrt(V_seed + V_img),
nu = Welch-Satterthwaite from the seed part (fallback min(S_c - 1) if V_seed = 0).
Decision labels: prereg 3.3 with delta = 3 ASR points (H3-logit: only the sign of the CI).
Bootstrap draws are multinomial count vectors (equivalent to resampling images with replacement).
Not run under DV25: worst-of-k, Bai-style protocol, S1 checkpoint analysis, natural occlusion.
Exploratory X0 (V-A-long) is NOT computed here; it is a separate step after the confirmatory
results are committed (prereg addendum). This file is part of the `phase4_eval` freeze.
Holm table (descriptive): all secondary contrasts of prereg 4.10 that were run (per-config,
per-loss and RA contrasts, Gu-style FR, H4, H5, noise control); simple effects are excluded
because they are conditional descriptives (prereg 3.3), not items of the 4.10 list.

Usage: python scripts/phase4_analysis.py
"""
from __future__ import annotations

import json
import math
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from stats_utils import t_cdf, t_ppf, welch_df  # noqa: E402

MAIN4 = ["R-A", "R-B", "V-A", "V-B"]
W_ARCH = {"V-A": .5, "R-A": -.5, "V-B": .5, "R-B": -.5}
W_REC = {"R-B": .5, "R-A": -.5, "V-B": .5, "V-A": -.5}
W_INT = {"V-B": 1., "R-B": -1., "V-A": -1., "R-A": 1.}
W_CM = {"R-Bm": .5, "R-B": -.5, "V-Bm": .5, "V-B": -.5}
W_ALIGN = {"V-A": .5, "V-B": .5, "R-A": -.5, "R-B": -.5}   # on per-model (aligned - shifted)
SIMPLE = {"V-A - R-A": {"V-A": 1., "R-A": -1.}, "V-B - R-B": {"V-B": 1., "R-B": -1.},
          "R-B - R-A": {"R-B": 1., "R-A": -1.}, "V-B - V-A": {"V-B": 1., "V-A": -1.}}


# ------------------------------------------------------------------ labels (prereg 3.3)
def label(theta: float, lo: float, hi: float, delta: float, sign: int | None) -> str:
    """sign = +1/-1 for directional hypotheses, None for non-directional ones."""
    if -delta < lo and hi < delta:
        return "EQUIVALENT"
    excl0 = lo > 0 or hi < 0
    if sign is None:
        if excl0 and abs(theta) >= delta:
            return "EFFECT (+)" if theta > 0 else "EFFECT (-)"
        if excl0:
            return "EFFECT, SMALL"
        return "INCONCLUSIVE"
    if excl0 and np.sign(theta) == sign and abs(theta) >= delta:
        return "SUPPORTED"
    if excl0 and np.sign(theta) == sign:
        return "DIRECTION SUPPORTED, SMALL EFFECT"
    if excl0:
        return "OPPOSITE EFFECT (refuted)"
    return "INCONCLUSIVE"


def sign_label(lo: float, hi: float) -> str:
    return "CI excludes 0 (+)" if lo > 0 else "CI excludes 0 (-)" if hi < 0 else "CI includes 0"


# ------------------------------------------------------------------ data
class Data:
    def __init__(self, units: dict, arrays: dict):
        """units: key -> {cell, slot, run_id, config}; arrays: (run_id, config) -> dict of bool arrays."""
        self.arr = arrays
        self.models = {}
        for u in units.values():
            self.models.setdefault(u["cell"], {})[u["slot"]] = u["run_id"]
        n = {len(a["correct"]) for a in arrays.values()}
        if len(n) != 1:
            raise ValueError("units have different image counts")
        self.n = n.pop()
        ref = next(iter(arrays.values())).get("idxs")
        if ref is not None and any(not np.array_equal(a["idxs"], ref) for a in arrays.values()):
            raise ValueError("units were computed on different image lists")   # audit finding 2

    def runs(self, cell: str, drop_slot1: bool = False) -> list[str]:
        return [r for s, r in sorted(self.models.get(cell, {}).items()) if not (drop_slot1 and s == 1)]

    def get(self, run_id: str, config: str) -> dict:
        return self.arr[(run_id, config)]


def load_data(path: Path) -> tuple[Data, dict]:
    summ = json.loads(path.read_text(encoding="utf-8"))
    cache = ROOT / summ["meta"]["cache"]
    arrays = {}
    for u in summ["units"].values():
        z = np.load(cache / u["run_id"] / u["config"] / "unit.npz")
        arrays[(u["run_id"], u["config"])] = {k: z[k] for k in ("idxs", "correct", "best", "ce", "margin", "noise")}
        for k in ("alpha", "K", "R"):
            if u.get(k) != summ["meta"][k]:
                raise ValueError(f"unit {u['run_id']}|{u['config']} has {k}={u.get(k)} != meta {summ['meta'][k]}")
    d = Data(summ["units"], arrays)
    sys.path.insert(0, str(ROOT / "src"))
    from vitcnn.data import canonical_sha256
    first = next(iter(arrays.values()))["idxs"]
    if canonical_sha256([int(i) for i in first]) != summ["meta"]["test_subset_sha256"]:
        raise ValueError("unit image list does not match meta.test_subset_sha256")
    return d, summ


# ------------------------------------------------------------------ metrics: f(W, run_id) -> (B,)
def _rate(W, num, den):
    with np.errstate(invalid="ignore", divide="ignore"):
        return 100.0 * (W @ num.astype(np.float64)) / (W @ den.astype(np.float64))


def m_asr(d: Data, config: str, kind: str = "best"):
    def f(W, r):
        a = d.get(r, config)
        return _rate(W, a[kind] & a["correct"], a["correct"])
    return f


def m_logit(d: Data, config: str):
    def f(W, r):
        a = d.get(r, config)
        k = W @ (a["best"] & a["correct"]).astype(np.float64)
        n = W @ a["correct"].astype(np.float64)
        p = (k + 0.5) / (n + 1.0)
        return np.log(p / (1.0 - p))
    return f


def m_ra(d: Data, config: str):
    def f(W, r):
        a = d.get(r, config)
        return 100.0 * (W @ (a["correct"] & ~a["best"]).astype(np.float64)) / W.sum(1)
    return f


def m_align(d: Data, c4: int):
    fa, fo = m_asr(d, f"s{c4}a"), m_asr(d, f"s{c4}o")
    return lambda W, r: fa(W, r) - fo(W, r)


def m_common_align(d: Data, c4: int, cells: list[str]):
    """H5 on the common-correct set (S2 for H5): aligned - shifted ASR at c_4."""
    fa, fo = m_common(d, f"s{c4}a", cells), m_common(d, f"s{c4}o", cells)
    return lambda W, r: fa(W, r) - fo(W, r)


def m_minus_noise(d: Data, config: str):
    """Optimised ASR minus random-noise ASR (noise control interval, prereg 4.8/4.10)."""
    fo, fn = m_asr(d, config), m_asr(d, config, "noise")
    return lambda W, r: fo(W, r) - fn(W, r)


def m_common(d: Data, config: str, cells: list[str]):
    """ASR on images that ALL models of `cells` classify correctly (S2, prereg 6; Gu-style FR, 4.7)."""
    common = np.ones(d.n, dtype=bool)
    for c in cells:
        for r in d.runs(c):
            common &= d.get(r, config)["correct"]

    def f(W, r):
        return _rate(W, d.get(r, config)["best"] & common, common)
    return f


# ------------------------------------------------------------------ interval (prereg 5.1)
def contrast(d: Data, weights: dict, metric, W: np.ndarray, alpha: float, drop_slot1: bool = False,
             strict: bool = False) -> dict:
    """strict=True (confirmatory and S2): any non-finite value is an error, not a silent NaN."""
    one = np.ones((1, d.n))
    theta, v_seed, terms, theta_b = 0.0, 0.0, [], np.zeros(W.shape[0])
    cells = {}
    for c, w in weights.items():
        runs = d.runs(c, drop_slot1)
        pts = np.array([metric(one, r)[0] for r in runs])
        boot = np.stack([metric(W, r) for r in runs], 1)          # (B, S_c)
        S = len(runs)
        s2 = float(np.var(pts, ddof=1)) if S > 1 else float("nan")
        theta += w * pts.mean()
        terms.append((w * w * s2 / S, S))
        v_seed += w * w * s2 / S
        theta_b += w * boot.mean(1)
        cells[c] = {"weight": w, "S": S, "mean": float(pts.mean()), "sd": math.sqrt(s2) if S > 1 else None,
                    "values": pts.tolist()}
    n_nan = int(np.isnan(theta_b).sum())
    if strict and (n_nan or not math.isfinite(theta) or not math.isfinite(v_seed)):
        raise ValueError(f"non-finite values in a strict contrast ({n_nan} NaN bootstrap draws)")
    v_img = float(np.nanvar(theta_b, ddof=1))
    nu = welch_df(terms)
    se = math.sqrt(v_seed + v_img)
    t = t_ppf(1 - alpha / 2, nu)
    if se > 0:
        p = 2 * (1 - t_cdf(abs(theta / se), nu))
    else:
        p = 1.0 if theta == 0 else 0.0
    return {"theta": theta, "ci": [theta - t * se, theta + t * se], "level": 1 - alpha, "nu": nu,
            "V_seed": v_seed, "V_img": v_img, "se": se, "p_two_sided": p, "cells": cells,
            "n_boot_nan": n_nan}


def two_stage_percentile(d: Data, weights: dict, metric, W: np.ndarray, alpha: float, rng) -> list[float]:
    """Sensitivity (prereg 5.2): seeds resampled within cell, then images; percentile interval."""
    B = W.shape[0]
    theta_b = np.zeros(B)
    for c, w in weights.items():
        runs = d.runs(c)
        boot = np.stack([metric(W, r) for r in runs], 1)
        pick = rng.integers(0, len(runs), (B, len(runs)))
        theta_b += w * np.take_along_axis(boot, pick, 1).mean(1)
    return [float(np.nanquantile(theta_b, alpha / 2)), float(np.nanquantile(theta_b, 1 - alpha / 2))]


def boot_weights(n: int, B: int, rng) -> np.ndarray:
    """Multinomial counts = resampling n images with replacement, one draw per row."""
    idx = rng.integers(0, n, (B, n)) + (np.arange(B) * n)[:, None]
    return np.bincount(idx.ravel(), minlength=B * n).reshape(B, n).astype(np.float64)


def holm(pvals: dict) -> dict:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m, out, run = len(items), {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


# ------------------------------------------------------------------ main analysis
def analyse(d: Data, cstar: int, c4: int, cfg: dict) -> dict:
    rng = np.random.default_rng(cfg["seed"])
    W = boot_weights(d.n, cfg["bootstrap_B"], rng)
    a_conf, a_sec, delta = cfg["alpha_confirmatory"], cfg["alpha_secondary"], cfg["delta_pt"]
    cs = f"s{cstar}a"
    out = {"c_star": cstar, "c_4": c4, "n_images": d.n, "confirmatory": {}, "secondary": {}, "sensitivity": {}}
    fam = {"H1": (W_ARCH, None), "H2": (W_REC, -1), "H3": (W_INT, None)}
    for h, (w, sgn) in fam.items():
        r = contrast(d, w, m_asr(d, cs), W, a_conf, strict=True)
        r["label"] = label(r["theta"], *r["ci"], delta, sgn)
        r["label_delta_sensitivity"] = {str(x): label(r["theta"], *r["ci"], x, sgn) for x in cfg["delta_sensitivity_pt"]}
        out["confirmatory"][h] = r
    interaction = out["confirmatory"]["H3"]["label"] in ("EFFECT (+)", "EFFECT (-)", "EFFECT, SMALL")
    for h in ("H1", "H2"):
        out["confirmatory"][h]["interaction_present"] = interaction
    lg = contrast(d, W_INT, m_logit(d, cs), W, a_conf, strict=True)
    lg["label"] = sign_label(*lg["ci"])
    # prereg 3.2 interpretation rules (do not change the H3 label)
    h3 = out["confirmatory"]["H3"]
    h3_effect = h3["label"] in ("EFFECT (+)", "EFFECT (-)", "EFFECT, SMALL")
    lg_excl = lg["label"] != "CI includes 0"
    if h3_effect and (not lg_excl or np.sign(lg["theta"]) != np.sign(h3["theta"])):
        lg["interpretation"] = "interaction scale-dependent (rule i)"
    elif not h3_effect and lg_excl:
        lg["interpretation"] = "sign on the logit scale, not on the primary scale (rule ii; descriptive)"
    else:
        lg["interpretation"] = "consistent with H3"
    out["secondary"]["H3-logit"] = lg
    sec = {}
    if all(d.runs(c) for c in ("R-Bm", "V-Bm")):
        r = contrast(d, W_CM, m_asr(d, cs), W, a_sec)
        r["label"] = label(r["theta"], *r["ci"], delta, +1)
        sec["H4"] = r
    r = contrast(d, W_ALIGN, m_align(d, c4), W, a_sec)
    r["label"] = label(r["theta"], *r["ci"], delta, +1)
    sec["H5"] = r
    sec["simple_effects_c_star"] = {k: contrast(d, w, m_asr(d, cs), W, a_sec) for k, w in SIMPLE.items()}
    per_cfg = {}
    for config in ("s4a", "s4o", "s8a", "s8o", "s12a"):
        for nm, w in (("arch", W_ARCH), ("rec", W_REC), ("int", W_INT)):
            for kind in ("best", "ce", "margin"):
                per_cfg[f"{nm}|{config}|{kind}"] = contrast(d, w, m_asr(d, config, kind), W, a_sec)
            per_cfg[f"{nm}|{config}|RA"] = contrast(d, w, m_ra(d, config), W, a_sec)
    sec["per_config"] = per_cfg
    sec["gu_style_FR"] = {f"V-B vs {o}": contrast(d, {"V-B": 1., o: -1.}, m_common(d, "s4a", ["V-B", o]), W, a_sec)
                          for o in ("R-B", "R-A")}
    out["secondary"].update(sec)
    # noise control: per cell, optimised ASR minus noise ASR, 95% interval (prereg 4.8, 4.10)
    noise = {}
    for c in d.models:
        for config in ("s4a", "s4o", "s8a", "s8o", "s12a"):
            if d.runs(c) and all((r, config) in d.arr for r in d.runs(c)):
                noise[f"{c}|{config}"] = contrast(d, {c: 1.}, m_minus_noise(d, config), W, a_sec)
    out["secondary"]["noise_control_opt_minus_noise"] = noise
    # Holm table over the prereg 4.10 secondary contrasts that were run (descriptive, red team 14)
    pv = {"H5": sec["H5"]["p_two_sided"]}
    if "H4" in sec:
        pv["H4"] = sec["H4"]["p_two_sided"]
    pv.update({f"per_config|{k}": v["p_two_sided"] for k, v in sec["per_config"].items()})
    pv.update({f"gu|{k}": v["p_two_sided"] for k, v in sec["gu_style_FR"].items()})
    pv.update({f"noise|{k}": v["p_two_sided"] for k, v in noise.items()})
    out["secondary"]["holm_adjusted_p"] = holm(pv)
    # clean-accuracy confounder (prereg 6): flag + S2
    one = np.ones((1, d.n))
    clean = {c: float(np.mean([100.0 * d.get(r, cs)["correct"].mean() for r in d.runs(c)])) for c in d.models
             if all((r, cs) in d.arr for r in d.runs(c))}
    flags = {}
    for nm, cells in (("H1/H2/H3", MAIN4), ("H4", ["R-B", "V-B", "R-Bm", "V-Bm"])):
        if all(c in clean for c in cells):
            mx = max(abs(clean[a] - clean[b]) for a, b in combinations(cells, 2))
            flags[nm] = {"max_pairwise_diff_pt": mx, "flag": mx > cfg["clean_flag_pt"]}
    out["clean_accuracy"] = {"cell_mean_pt": clean, "flags": flags,
                             "S1": "not run (DV25)"}
    s2 = {}
    for h, (w, _) in fam.items():
        s2[h] = contrast(d, w, m_common(d, cs, MAIN4), W, a_sec, strict=True)
    if "H4" in sec:
        s2["H4"] = contrast(d, W_CM, m_common(d, cs, ["R-B", "V-B", "R-Bm", "V-Bm"]), W, a_sec, strict=True)
    s2["H5"] = contrast(d, W_ALIGN, m_common_align(d, c4, MAIN4), W, a_sec, strict=True)
    out["clean_accuracy"]["S2_common_correct"] = s2
    # sensitivity (prereg 5.2): two-stage percentile bootstrap; selection models excluded
    rng2 = np.random.default_rng(cfg["seed"] + 1)
    sens = {}
    for h, (w, sgn) in fam.items():
        sens[h] = {"two_stage_percentile_ci": two_stage_percentile(d, w, m_asr(d, cs), W, a_conf, rng2)}
        ex = contrast(d, w, m_asr(d, cs), W, a_conf, drop_slot1=True)
        sens[h]["without_seed1"] = {"theta": ex["theta"], "ci": ex["ci"], "nu": ex["nu"],
                                    "label_descriptive": label(ex["theta"], *ex["ci"], delta, sgn)}
    out["sensitivity"] = sens
    out["exploratory_X0"] = "separate step after the confirmatory results are committed (not computed here)"
    out["not_run_DV25"] = ["worst-of-k", "Bai-style protocol (Phase 4)", "S1 checkpoint analysis",
                           "natural occlusion", "H4 at configurations other than c*"]
    return out


def main() -> None:
    sys.path.insert(0, str(ROOT / "src"))
    from vitcnn.provenance import verify_freeze
    verify_freeze("phase4_eval", expected_files=["scripts/phase4_analysis.py", "scripts/stats_utils.py",
                                                 "configs/analysis.json"])   # audit finding 3
    cfg = json.loads((ROOT / "configs" / "analysis.json").read_text(encoding="utf-8"))
    d, summ = load_data(ROOT / "results" / "phase4" / "per_model.json")
    if summ["meta"].get("status") != "done":
        raise SystemExit("phase 4 attack evaluation is not finished")
    res = analyse(d, summ["meta"]["c_star"], summ["meta"]["c_4"], cfg)
    res["meta"] = {**summ["meta"], "analysis_config": cfg}
    sys.path.insert(0, str(ROOT / "src"))
    from vitcnn.provenance import atomic_write_json
    atomic_write_json(ROOT / "results" / "phase4_analysis.json", res)
    for h, r in res["confirmatory"].items():
        print(h, round(r["theta"], 2), [round(x, 2) for x in r["ci"]], r["label"])


if __name__ == "__main__":
    main()
