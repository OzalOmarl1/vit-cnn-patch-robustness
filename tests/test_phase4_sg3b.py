"""S-G3b sensitivity arm (DV27 c): restart merging, DV13 active mask, R vs 2R analysis."""
import numpy as np
import pytest

import phase4_analysis as A
import phase4_sg3b as G

CFG = {"seed": 1, "bootstrap_B": 300, "delta_pt": 3.0, "alpha_confirmatory": 0.05 / 3}


def _run(success, error=None, ran=None):
    n = len(success)
    return {"success": np.asarray(success, bool),
            "error": np.zeros(n, bool) if error is None else np.asarray(error, bool),
            "ran": np.ones(n, bool) if ran is None else np.asarray(ran, bool)}


def test_active_mask_skips_broken_and_incorrect():
    correct = np.array([1, 1, 1, 0], bool)
    runs = [_run([1, 0, 0, 1]), _run([0, 0, 1, 0], error=[0, 1, 0, 0], ran=[0, 1, 1, 0])]
    # image 0 broken in r0, image 1 error-after-retry counts as success, image 2 broken in r1
    assert G.active_mask(correct, runs).tolist() == [False, False, False, False]
    assert G.active_mask(correct, runs[:1]).tolist() == [False, True, True, False]


def test_extended_success_is_or_over_all_restarts_and_correct_only():
    correct = np.array([1, 1, 1, 0], bool)
    base = [_run([0, 0, 0, 1])]
    extra = [_run([0, 1, 0, 0]), _run([0, 0, 0, 0], error=[0, 0, 1, 0])]
    assert G.extended_success(base, extra, correct).tolist() == [False, True, True, False]
    # extra restarts can only add successes
    assert (G.extended_success(base, extra, correct) >= (base[0]["success"] & correct)).all()


def test_plan_keeps_four_confirmatory_cells():
    mods = [{"cell": c, "slot": k, "run_id": f"{c}/s{k}"} for k in (1, 2) for c in
            ("R-A", "R-B", "V-A", "V-B", "R-Bm", "V-Bm")] + [{"cell": "V-A-long", "slot": 1, "run_id": "x"}]
    p = G.plan(mods)
    assert {m["cell"] for m in p} == {"R-A", "R-B", "V-A", "V-B"} and len(p) == 8
    assert [m["slot"] for m in p] == [1, 1, 1, 1, 2, 2, 2, 2]   # seed-major order kept


def _data(asr, n=600, S=5, cs="s4a", seed=0):
    rng = np.random.default_rng(seed)
    units, arr = {}, {}
    idxs = np.arange(n)
    for c, a in asr.items():
        for k in range(1, S + 1):
            rid = f"{c}/s{k}"
            correct = rng.random(n) < 0.9
            best = (rng.random(n) < a / 100) & correct
            units[f"{rid}|{cs}"] = {"cell": c, "slot": k, "run_id": rid, "config": cs}
            arr[(rid, cs)] = {"idxs": idxs, "correct": correct, "best": best}
    return units, arr


def test_analyse_zero_shift_when_identical():
    units, arr = _data({"R-A": 20, "R-B": 25, "V-A": 30, "V-B": 35})
    res = G.analyse(A.Data(units, arr), A.Data(units, arr), 4, CFG)
    for h in ("H1", "H2", "H3"):
        assert res[h]["shift_theta_pt"] == pytest.approx(0.0)
        assert res[h]["R"]["ci"] == res[h]["2R"]["ci"] and not res[h]["label_changes"]


def test_analyse_extra_successes_in_vit_cells_raise_h1():
    units, arr = _data({"R-A": 20, "R-B": 25, "V-A": 30, "V-B": 35})
    rng = np.random.default_rng(5)
    arr2 = {}
    for (rid, cs), a in arr.items():
        add = (rng.random(len(a["best"])) < 0.1) & a["correct"] if rid.startswith("V-") else np.zeros_like(a["best"])
        arr2[(rid, cs)] = {**a, "best": a["best"] | add}
    res = G.analyse(A.Data(units, arr), A.Data(units, arr2), 4, CFG)
    assert res["H1"]["shift_theta_pt"] > 0          # arch contrast = ViT - ResNet
    # the R arm equals a direct phase4_analysis contrast with the same draws
    W = A.boot_weights(600, CFG["bootstrap_B"], np.random.default_rng(CFG["seed"]))
    d = A.Data(units, arr)
    ref = A.contrast(d, A.W_ARCH, A.m_asr(d, "s4a"), W, CFG["alpha_confirmatory"], strict=True)
    assert res["H1"]["R"]["theta"] == pytest.approx(ref["theta"]) and res["H1"]["R"]["ci"] == pytest.approx(ref["ci"])
