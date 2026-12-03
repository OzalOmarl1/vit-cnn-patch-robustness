"""Phase 4 analysis (prereg 3.3, 5.1): labels, interval, bootstrap, synthetic end-to-end."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("p4a", ROOT / "scripts" / "phase4_analysis.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
CFG = {"seed": 1, "bootstrap_B": 400, "delta_pt": 3.0, "delta_sensitivity_pt": [2.0, 5.0],
       "alpha_confirmatory": 0.05 / 3, "alpha_secondary": 0.05, "clean_flag_pt": 3.0}


def test_labels_nondirectional_and_directional():
    assert A.label(0.5, -1.0, 2.0, 3, None) == "EQUIVALENT"
    assert A.label(4.0, 1.0, 7.0, 3, None) == "EFFECT (+)"
    assert A.label(-4.0, -7.0, -1.0, 3, None) == "EFFECT (-)"
    assert A.label(2.0, 0.5, 3.5, 3, None) == "EFFECT, SMALL"
    assert A.label(1.0, -2.0, 4.0, 3, None) == "INCONCLUSIVE"
    assert A.label(-4.0, -7.0, -1.0, 3, -1) == "SUPPORTED"
    assert A.label(-2.0, -3.5, -0.5, 3, -1) == "DIRECTION SUPPORTED, SMALL EFFECT"
    assert A.label(4.0, 1.0, 7.0, 3, -1) == "OPPOSITE EFFECT (refuted)"
    assert A.label(-1.0, -4.0, 2.0, 3, -1) == "INCONCLUSIVE"
    assert A.label(-1.0, -2.9, 0.9, 3, -1) == "EQUIVALENT"      # rule 1 comes first


def test_boot_weights_are_resamples():
    W = A.boot_weights(50, 30, np.random.default_rng(0))
    assert W.shape == (30, 50) and (W.sum(1) == 50).all() and (W >= 0).all()


def test_holm_monotone():
    h = A.holm({"a": 0.01, "b": 0.04, "c": 0.03})
    assert h["a"] == pytest.approx(0.03) and h["c"] == pytest.approx(0.06) and h["b"] == pytest.approx(0.06)


def _synthetic(asr_by_cell, n=1000, S=5, seed=0, noise_sd=0.0):
    """Models whose ASR at every config is asr_by_cell[cell] (+ seed noise)."""
    rng = np.random.default_rng(seed)
    units, arrays = {}, {}
    for c, p in asr_by_cell.items():
        for s in range(1, S + 1):
            rid = f"{c}/s{s}"
            corr = np.ones(n, bool)
            corr[rng.choice(n, n // 10, replace=False)] = False
            q = min(max(p + rng.normal(0, noise_sd), 0), 100) / 100
            for cfg in ("s4a", "s4o", "s8a", "s8o", "s12a"):
                best = rng.random(n) < q
                units[f"{rid}|{cfg}"] = {"cell": c, "slot": s, "run_id": rid, "config": cfg}
                arrays[(rid, cfg)] = {"correct": corr, "best": best & corr, "ce": best & corr,
                                      "margin": best & corr, "noise": np.zeros(n, bool)}
    return A.Data(units, arrays)


def test_end_to_end_recovers_planted_effects():
    # architecture effect +10 (ViT more fragile), no recipe effect, no interaction
    d = _synthetic({"R-A": 30, "R-B": 30, "V-A": 40, "V-B": 40, "R-Bm": 30, "V-Bm": 40}, noise_sd=1.0)
    res = A.analyse(d, cstar=4, c4=4, cfg=CFG)
    h1, h2, h3 = (res["confirmatory"][h] for h in ("H1", "H2", "H3"))
    assert h1["ci"][0] < 10 < h1["ci"][1] and h1["label"] == "EFFECT (+)"
    assert h2["ci"][0] < 0 < h2["ci"][1] and h3["ci"][0] < 0 < h3["ci"][1]
    assert h1["V_img"] > 0 and h1["V_seed"] > 0 and h1["nu"] >= 4
    assert res["secondary"]["H4"]["ci"][0] < 0 < res["secondary"]["H4"]["ci"][1]
    assert res["clean_accuracy"]["flags"]["H1/H2/H3"]["max_pairwise_diff_pt"] >= 0


def test_point_estimate_matches_cell_means():
    d = _synthetic({"R-A": 20, "R-B": 25, "V-A": 30, "V-B": 50}, S=3)
    one = np.ones((1, d.n))
    f = A.m_asr(d, "s4a")
    means = {c: np.mean([f(one, r)[0] for r in d.runs(c)]) for c in A.MAIN4}
    r = A.contrast(d, A.W_INT, f, A.boot_weights(d.n, 50, np.random.default_rng(0)), 0.05)
    assert r["theta"] == pytest.approx((means["V-B"] - means["R-B"]) - (means["V-A"] - means["R-A"]))
