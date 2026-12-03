"""Exploratory X0 / X3 analyses on synthetic Phase-4-shaped data (addendum v1 X0, X3)."""
import numpy as np
import pytest

import x0_x3_analysis as XA
from phase4_analysis import Data, boot_weights

CELLS = ["R-A", "R-B", "V-A", "V-B", "R-Bm", "V-Bm", "V-A-long"]


def synth(n=400, seed=0):
    rng = np.random.default_rng(seed)
    base = rng.random(n) < 0.85
    p = {"R-A": .4, "R-B": .3, "V-A": .7, "V-B": .5, "R-Bm": .35, "V-Bm": .55, "V-A-long": .6}
    units, arrays = {}, {}
    for c in CELLS:
        for k in range(1, (3 if c == "V-A-long" else 5) + 1):
            rid = f"p/{c}/s{k}"
            correct = base & (rng.random(n) < 0.97)
            best = correct & (rng.random(n) < p[c])
            arrays[(rid, "s4a")] = {"idxs": np.arange(n), "correct": correct, "best": best, "ce": best,
                                    "margin": best, "noise": np.zeros(n, dtype=bool)}
            units[f"{rid}|s4a"] = {"cell": c, "slot": k, "run_id": rid, "config": "s4a"}
    return Data(units, arrays)


def test_x0_identities_labels_and_sensitivity():
    d = synth()
    W = boot_weights(d.n, 200, np.random.default_rng(1))
    out = XA.x0(d, 4, W, 3.0)
    assert max(abs(v) for v in out["identity_residuals"].values()) < 1e-9
    assert out["L1"]["label"].endswith("[exploratory]") and out["L1"]["level"] == 0.95
    assert out["L2"]["pair_label"] in ("both equivalent", "same direction", "opposite direction", "discordant",
                                       "undetermined")
    sens = XA.without_main_seed1(d)
    assert len(sens.runs("V-A")) == 4 and len(sens.runs("V-A-long")) == 3 and len(d.runs("V-A")) == 5


def test_location_bins_and_lower_bin_rule():
    cuts, dists = XA.location_bins(4)
    assert len(dists) == 49 and len(cuts) == 3
    assert XA.bin_of(np.array([cuts[0]]), cuts)[0] == 0          # value on a cut point -> lower bin
    assert XA.bin_of(np.array([cuts[0] + 1e-9]), cuts)[0] == 1
    assert np.bincount(XA.bin_of(dists, cuts), minlength=4).sum() == 49
    b = XA.image_bins(np.arange(50), 4)
    assert b.min() >= 0 and b.max() <= 3


def test_x3a_jaccard_ranges_and_x3b():
    d = synth()
    out = XA.x3a(d, 4, CELLS, B=200)
    v = out["between_cells"]["R-A|V-A"]
    assert 0 <= v["value"] <= 1 and v["ci"][0] <= v["value"] + 1e-9 and v["n_model_pairs"] == 25
    assert out["within_cell"]["V-A-long"]["n_model_pairs"] == 3
    W = boot_weights(d.n, 100, np.random.default_rng(2))
    b = XA.x3b(d, 4, np.arange(d.n), ["R-A", "V-A"], W)
    assert sum(b["image_counts_per_bin"]) == d.n and set(b["bins"]) == {"0", "1", "2", "3"}


def test_probit_metric_is_finite():
    d = synth()
    f = XA.m_probit(d, "s4a")
    v = f(np.ones((1, d.n)), d.runs("V-A")[0])
    assert np.isfinite(v).all()
