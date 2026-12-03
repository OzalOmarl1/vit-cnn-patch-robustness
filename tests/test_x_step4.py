"""X step-4 tools: freeze coverage, budget model, Holm collection (addenda v1 X4/X-M, v2 X8-S)."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_freeze_covers_every_file_the_x_steps_verify():
    import x_freeze as XF
    from vitcnn.provenance import ATTACK_FILES, TRAINING_FILES
    from vitcnn.x_study import STUDIES
    files = set(XF.freeze_files())
    for st in STUDIES.values():
        need = TRAINING_FILES + ATTACK_FILES + st.train_files() + st.eval_files() + \
            ["scripts/phase4_analysis.py", "scripts/stats_utils.py", "configs/analysis.json"]
        assert not set(need) - files, set(need) - files
    assert all((ROOT / f).exists() for f in XF.X_FILES)
    assert "configs/split_indices_x8.json" not in files      # X8 data configs come after the freeze


def test_budget_model_scales_and_decides():
    import x_budget as XB
    ep = {"R-A": 18.0, "R-B": 33.0, "V-A": 27.0, "V-B": 45.0}
    tf = {c: 10.0 for c in ep}
    f0 = {(c, "s4a"): 0.5 for c in ep}
    surv = {(c, "s4a"): 0.4 for c in ep}
    a = XB.study_hours(ep, 200, 3, tf, f0, surv, 1000)
    b = XB.study_hours(ep, 200, 3, tf, f0, surv, 2000)
    assert a["training"] == pytest.approx(3 * 200 * sum(ep.values()) / 3600)   # no overhead (B13)
    assert b["test_evaluation_upper"] == pytest.approx(2 * a["test_evaluation_upper"])
    assert a["total"] == pytest.approx(sum(v for k, v in a.items() if k not in ("total", "test_source")))


def test_holm_collection(tmp_path):
    import x_holm as XH
    (tmp_path / "a.json").write_text(json.dumps({"p_values_for_X_holm_table": {"x1|arch": 0.01, "x1|rec": 0.5}}))
    pv, present = XH.collect({"X1": tmp_path / "a.json", "X8": tmp_path / "missing.json"})
    assert pv == {"x1|arch": 0.01, "x1|rec": 0.5} and present == {"X1": True, "X8": False}
    assert XH.holm(pv)["x1|arch"] == pytest.approx(0.02)


def _w(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj), encoding="utf-8")


def test_step_gate_global_order(tmp_path):
    from vitcnn import x_common as XC
    g = lambda s, n: XC.step_gate(s, n, results_dir=tmp_path, check_git=False)   # noqa: E731
    with pytest.raises(SystemExit):
        g("x1", 5)                                              # step 4 not done
    _w(tmp_path / "planning" / "x_budget.json", {"step4_decision": "run X8"})
    g("x1", 5)
    with pytest.raises(SystemExit):
        g("x8", 5)                                              # X8 step 5 after X1 step 5
    _w(tmp_path / "x1" / "state.json", {"status": "done"})
    g("x8", 5)
    with pytest.raises(SystemExit):
        g("x1", 6)                                              # X1 step 6 waits for X8 step 5
    _w(tmp_path / "x8" / "state.json", {"status": "done"})
    g("x1", 6)
    with pytest.raises(SystemExit):
        g("x8", 6)
    _w(tmp_path / "x1" / "attackval_report.json", {})
    g("x8", 6)
    with pytest.raises(SystemExit):
        g("x1", 7)                                              # waits for X8 step 6
    _w(tmp_path / "x8" / "attackval_report.json", {})
    g("x1", 7)
    with pytest.raises(SystemExit):
        g("x8", 7)
    _w(tmp_path / "x1" / "test" / "per_model.json", {"meta": {"status": "done"}})
    g("x8", 7)


def test_step_gate_when_x8_dropped(tmp_path):
    from vitcnn import x_common as XC
    _w(tmp_path / "planning" / "x_budget.json", {"step4_decision": "drop X8 (addendum v2 X8-S step-4 rule)"})
    with pytest.raises(SystemExit):
        XC.step_gate("x8", 5, results_dir=tmp_path, check_git=False)
    XC.step_gate("x1", 7, results_dir=tmp_path, check_git=False)     # X1 no longer waits for X8


def test_phase4_rates_and_test_hours():
    import x_budget as XB
    recs = [{"mtime": 0.0, "cell": "R-A", "config": "s8a", "r": 0, "n_ran": 10}]   # earlier file
    t = 0.0
    for c in XB.CELLS:
        for r, n in ((0, 900), (1, 300), (2, 200)):
            t += n * (0.02 if r == 0 else 0.05)            # seconds per attacked image
            recs.append({"mtime": t, "cell": c, "config": "s4a", "r": r, "n_ran": n})
    recs.append({"mtime": t + 5000, "cell": "V-B", "config": "s4a", "r": 1, "n_ran": 300})  # after a pause
    recs[-1]["frac_ignored"] = True
    p4 = XB.phase4_rates(recs, 4, 1000)
    assert p4["R-B"]["rate"]["r0"] == pytest.approx(0.02) and p4["R-B"]["rate"]["rr"] == pytest.approx(0.05)
    assert p4["V-A"]["frac"] == {0: 0.9, 1: 0.3, 2: 0.2}
    assert p4["V-B"]["rate"]["rr"] == pytest.approx(0.05)       # the paused gap was dropped
    p4["V-B"]["frac"] = {0: 0.9, 1: 0.3, 2: 0.2}
    h = XB.test_hours_phase4(p4, 2000, 3, 1)
    per_img = 0.9 * 0.02 + 0.3 * 0.05 + 0.2 * 0.05
    assert h == pytest.approx(4 * 2000 * 3 * 2 * per_img / 3600)
    assert XB.phase4_rates([], 4, 1000) is None
