"""Phase 4 audit fixes: numerics, resume meta check, H5 sign, S2/common set, strict contrasts."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


P4 = _load("phase4", "scripts/phase4.py")
A = _load("p4a", "scripts/phase4_analysis.py")
CFG = {"seed": 1, "bootstrap_B": 300, "delta_pt": 3.0, "delta_sensitivity_pt": [2.0, 5.0],
       "alpha_confirmatory": 0.05 / 3, "alpha_secondary": 0.05, "clean_flag_pt": 3.0}


def test_set_numerics_turns_tf32_off():
    torch = pytest.importorskip("torch")
    torch.backends.cudnn.allow_tf32 = True
    torch.backends.cuda.matmul.allow_tf32 = True
    try:
        P4.set_numerics("default")
        assert not torch.backends.cudnn.allow_tf32 and not torch.backends.cuda.matmul.allow_tf32
        assert not torch.backends.cudnn.benchmark
    finally:
        torch.backends.cudnn.allow_tf32 = False


def test_check_meta_refuses_changed_settings():
    m = {"alpha": 0.05, "K": 1000, "R": 3, "c_star": 4, "c_4": 4, "n_images": 1000,
         "test_subset_sha256": "x", "cache": "c", "mode": "default"}
    P4.check_meta(None, m)
    P4.check_meta(dict(m, freeze_commit="other", status="done"), m)   # non-setting fields may differ
    with pytest.raises(SystemExit):
        P4.check_meta(dict(m, R=10), m)


def test_freeze_covers_analysis_code():
    ff = P4.freeze_files()
    for f in ("scripts/phase4.py", "scripts/phase4_analysis.py", "scripts/stats_utils.py",
              "configs/analysis.json", "configs/test_subset_indices.json", "src/vitcnn/attack.py"):
        assert f in ff


def test_atomic_savez_and_quarantine(tmp_path):
    p = tmp_path / "a" / "x.npz"
    P4.atomic_savez(p, v=np.arange(3))
    with np.load(p) as z:
        assert z["v"].tolist() == [0, 1, 2]
    assert not list(tmp_path.rglob("*.tmp.npz"))
    p.write_bytes(p.read_bytes()[:20])          # truncated
    P4.quarantine_if_corrupt(p)
    assert not p.exists() and (p.parent / "x.npz.corrupt").exists()


def _data(rates):
    """rates[(cell, config)] = ASR %; 5 seeds; identical correct sets; deterministic success."""
    n, units, arrays = 1000, {}, {}
    rng = np.random.default_rng(0)
    corr = np.ones(n, bool)
    corr[:100] = False
    for (c, cfg), p in rates.items():
        for s in range(1, 6):
            rid = f"{c}/s{s}"
            best = (rng.random(n) < (p + rng.normal(0, 0.5)) / 100) & corr
            units[f"{rid}|{cfg}"] = {"cell": c, "slot": s, "run_id": rid, "config": cfg}
            arrays[(rid, cfg)] = {"idxs": np.arange(n), "correct": corr, "best": best, "ce": best,
                                  "margin": best, "noise": np.zeros(n, bool)}
    return A.Data(units, arrays)


def test_h5_sign_positive_when_alignment_matters_more_for_vit():
    rates = {}
    for c in A.MAIN4:
        for cfg in ("s4a", "s4o", "s8a", "s8o", "s12a"):
            rates[(c, cfg)] = 30.0
    rates[("V-A", "s4a")] = rates[("V-B", "s4a")] = 45.0       # ViT: aligned 15 pt more than shifted
    d = _data(rates)
    r = A.contrast(d, A.W_ALIGN, A.m_align(d, 4), A.boot_weights(d.n, 200, np.random.default_rng(0)), 0.05)
    assert r["theta"] > 10 and r["ci"][0] > 0
    assert A.label(r["theta"], *r["ci"], 3.0, +1) == "SUPPORTED"
    s2 = A.contrast(d, A.W_ALIGN, A.m_common_align(d, 4, A.MAIN4),
                    A.boot_weights(d.n, 200, np.random.default_rng(0)), 0.05, strict=True)
    assert s2["theta"] == pytest.approx(r["theta"])            # identical correct sets -> same value


def test_full_analysis_runs_with_s2_for_h4_h5_and_noise_intervals():
    rates = {(c, cfg): 30.0 for c in A.MAIN4 for cfg in ("s4a", "s4o", "s8a", "s8o", "s12a")}
    rates.update({("R-Bm", "s4a"): 35.0, ("V-Bm", "s4a"): 35.0})
    res = A.analyse(_data(rates), cstar=4, c4=4, cfg=CFG)
    s2 = res["clean_accuracy"]["S2_common_correct"]
    assert {"H1", "H2", "H3", "H4", "H5"} <= set(s2)
    assert res["secondary"]["noise_control_opt_minus_noise"]["R-A|s4a"]["theta"] > 20
    assert "interpretation" in res["secondary"]["H3-logit"]
    assert any(k.startswith("per_config|") for k in res["secondary"]["holm_adjusted_p"])
    assert not any(k.startswith("simple|") for k in res["secondary"]["holm_adjusted_p"])


def test_strict_contrast_raises_on_nan():
    d = _data({(c, "s4a"): 30.0 for c in A.MAIN4})
    for a in d.arr.values():
        a["correct"] = np.zeros(d.n, bool)                    # empty denominator -> NaN
    with pytest.raises(ValueError):
        A.contrast(d, A.W_ARCH, A.m_asr(d, "s4a"), A.boot_weights(d.n, 50, np.random.default_rng(0)), 0.05,
                   strict=True)


def test_mixed_image_lists_rejected():
    d = _data({(c, "s4a"): 30.0 for c in A.MAIN4})
    units = {f"{r}|{cfg}": {"cell": r.split("/")[0], "slot": int(r[-1]), "run_id": r, "config": cfg}
             for (r, cfg) in d.arr}
    arr = dict(d.arr)
    k = next(iter(arr))
    arr[k] = dict(arr[k], idxs=np.arange(d.n) + 1)
    with pytest.raises(ValueError):
        A.Data(units, arr)


def test_duplicate_done_model_rejected():
    p1 = {"runs": [{"cell": "R-A", "slot": 1, "run_id": "a", "status": "done"}]}
    p3 = {"runs": [{"cell": "R-A", "slot": 1, "run_id": "b", "status": "done"}]}
    with pytest.raises(RuntimeError):
        P4.models(p1, p3, {"R-A": 1})
