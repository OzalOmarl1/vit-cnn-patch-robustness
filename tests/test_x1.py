"""Generic X1/X8 orchestrator, attack-val, evaluation and analysis rules (addenda v1 X1, v2 X8)."""
import subprocess
import sys
from pathlib import Path

import x_orchestrate as X

ROOT = Path(__file__).resolve().parents[1]


def r(cell, slot, idx, status, role="main"):
    return {"cell": cell, "slot": slot, "seed_index": idx, "status": status, "seed_role": role}


def test_replacements_follow_prereg7_and_dv16b():
    assert X.next_seed_index([], "R-A", 2) == (2, "main")
    runs = [r("R-A", 2, 2, "broken")]
    assert X.next_seed_index(runs, "R-A", 2) == (4, "replacement")
    runs += [r("R-A", 2, 4, "done", "replacement")]
    assert X.next_seed_index(runs, "R-A", 2) == (None, "done")
    runs += [r("R-A", 3, 3, "broken")]
    assert X.next_seed_index(runs, "R-A", 3) == (5, "replacement")      # second (last) replacement
    runs += [r("R-A", 3, 5, "broken", "replacement")]
    assert X.next_seed_index(runs, "R-A", 3) == (None, "dropped")       # third failure: slot dropped
    assert X.next_seed_index(runs, "R-B", 3) == (3, "main")             # other cells unaffected
    runs += [r("R-A", 1, 1, "done")]
    assert X.extra_seed_index(runs, "R-A") is None                      # 2 valid runs: no extra spares


def test_extra_spares_until_two_valid_runs():
    runs = [r("V-A", 1, 1, "broken"), r("V-A", 1, 4, "broken", "replacement"),
            r("V-A", 1, 5, "broken", "replacement"), r("V-A", 2, 2, "done"), r("V-A", 3, 3, "broken")]
    assert X.next_seed_index(runs, "V-A", 3) == (None, "dropped")
    assert X.extra_seed_index(runs, "V-A") == 6
    runs += [r("V-A", 4, 6, "broken", "extra")]
    assert X.extra_seed_index(runs, "V-A") == 7                          # no fixed cap
    runs += [r("V-A", 5, 7, "done", "extra")]
    assert X.extra_seed_index(runs, "V-A") is None


def test_plan_is_seed_major_and_skips_excluded_cells():
    lr = {c: {"selected": 1.0} for c in X.CELLS}
    assert X.plan_train(lr)[:4] == [(c, 1) for c in X.CELLS]
    lr["V-A"]["selected"] = None
    assert ("V-A", 1) not in X.plan_train(lr) and len(X.plan_train(lr)) == 9


def test_lr_rule_is_the_frozen_phase1_rule():
    import phase1
    assert X.choose_lr is phase1.choose_lr and X.GRID == phase1.GRID and X.DET_TOL_PT == phase1.DET_TOL_PT


def test_dry_run_needs_no_freeze():
    out = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "scripts" / "x1.py"), "--dry-run"],
                         capture_output=True, text=True, cwd=ROOT)
    assert out.returncode == 0 and "pilots 50 epochs" in out.stdout and "broken < 10%" in out.stdout


# ------------------------------------------------------------------ attack-val, test evaluation, analysis
def test_next_k_pairs():
    import x_attackval_lib as AV
    assert AV.next_k(1000) == (800, 1000)
    assert AV.next_k(400) == (400, 800)


def test_final_models_and_work_list():
    import x_eval_lib as EVT
    runs = [{"cell": c, "slot": k, "run_id": f"x1/train/{c}/s{k}", "status": "done"} for k in (1, 2, 3)
            for c in EVT.CELLS] + [{"cell": "V-A", "slot": 2, "run_id": "x1/train/V-A/s9", "status": "broken"}]
    mods = EVT.final_models(runs)
    assert [m["cell"] for m in mods[:4]] == EVT.CELLS and len(mods) == 12
    wl = EVT.work_list(mods, 8, 4)
    assert [cfg for _, cfg in wl] == ["s8a"] * 12 + ["s4a"] * 12      # c*_100 first, CIFAR-10 c* after
    assert len(EVT.work_list(mods, 4, 4)) == 12
    import pytest
    with pytest.raises(RuntimeError):
        EVT.final_models(runs + [{"cell": "R-A", "slot": 1, "run_id": "dup", "status": "done"}])


def _synth(n=300, seed=0, cfgs=("s8a", "s4a")):
    import numpy as np
    from phase4_analysis import MAIN4, Data
    rng = np.random.default_rng(seed)
    p = {"R-A": .3, "R-B": .2, "V-A": .6, "V-B": .4}
    units, arrays = {}, {}
    base = rng.random(n) < 0.8                     # shared difficulty, so S2 has common-correct images
    for c in MAIN4:
        for k in (1, 2, 3):
            rid = f"x1/train/{c}/s{k}"
            correct = base & (rng.random(n) < 0.97)
            for cfg in cfgs:
                best = correct & (rng.random(n) < p[c])
                arrays[(rid, cfg)] = {"idxs": np.arange(n), "correct": correct, "best": best, "ce": best,
                                      "margin": best, "noise": np.zeros(n, dtype=bool)}
                units[f"{rid}|{cfg}"] = {"cell": c, "slot": k, "run_id": rid, "config": cfg}
    return Data(units, arrays)


def test_x1_analysis_on_synthetic_data():
    import x_analysis_lib as XA
    d = _synth()
    cfg = {"seed": 1, "bootstrap_B": 300, "delta_pt": 3.0, "clean_flag_pt": 3.0}
    c10 = {"secondary": {"per_config": {f"{nm}|s4a|best": {"theta": t, "ci": ci, "level": .95}
                                        for nm, t, ci in (("arch", 20., [15., 25.]), ("rec", -1., [-2., 1.]),
                                                          ("int", 0., [-9., 9.]))}},
           "clean_accuracy": {"flags": {"H1/H2/H3": {"max_pairwise_diff_pt": 1.5}}}}
    out = XA.analyse(d, 8, 4, cfg, c10, None, "x1")
    prim = out["primary"]
    assert all(prim[k]["level"] == 0.95 and prim[k]["label"].endswith("[exploratory]")
               for k in ("arch", "rec", "int", "int_logit"))
    assert prim["arch"]["theta"] > 10                     # ViT cells were made more vulnerable
    assert out["concordance"]["cifar10"]["arch"]["pair_label"] == "same direction"
    assert out["simple_effects"]["values"]["V-A - R-A"]["level"] == 0.95
    assert "X8-Y_sentence_eligibility" not in out
    assert "at_cifar10_c_star_descriptive" in out
    assert all(len(v["ci"]) == 2 for v in out["sensitivity_without_seed1"].values())
    assert set(out["p_values_for_X_holm_table"]) == {"x1|arch", "x1|rec", "x1|int", "x1|int_logit"}
    assert out["S_c"] == {"R-A": 3, "R-B": 3, "V-A": 3, "V-B": 3}
