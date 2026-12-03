import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import phase2_appendix_b as AB  # noqa: E402
import power_table as PT  # noqa: E402


def fake_report():
    return {"alpha": {"selected": 0.05}, "K": {"selected": 1000}, "R": {"selected": 3},
            "selection": {"c_star": 8, "c_4": 4},
            "sigma": {"va_asr_seeds_1_3": [40.0, 42.0, 44.0], "sd": 2.0, "df": 2},
            "gates": {"G1_pass": True, "G2_pass": True, "G6_pass": False, "all_pass": False,
                      "G3": {"pass": True}, "G4": {"pass": True}, "G5": {"pass": True},
                      "attack_errors_after_retry": 0}}


def test_calibration_copies_rule_outputs():
    cal = AB.calibration(fake_report())
    assert (cal["alpha"], cal["K"], cal["R"], cal["c_star"], cal["c_4"]) == (0.05, 1000, 3, 8, 4)
    assert cal["sigma_sd"] == 2.0 and cal["gates_pass"]["G6_pass"] is False
    assert cal["gates_pass"]["all_pass"] is False and cal["gates_pass"]["G3_pass"] is True


def test_detectable_scales_planning_table_by_sigma():
    rows = AB.detectable(2.0)
    plan = [r for r in PT.rows_raw() if r["seeds_per_cell"] == AB.S_MAIN]
    assert len(rows) == len(plan) == 3
    for r, p in zip(rows, plan):
        assert r["mde80_pt"] == round(p["mde80_in_sigma"] * 2.0, 2)
        assert r["ci_halfwidth_pt"] == round(p["ci_halfwidth_in_sigma"] * 2.0, 2)
        assert r["equivalence_reachable_at_delta3"] == (2.0 <= p["max_sigma_for_equivalence_at_delta3"])


def test_sigma_ci95_df2_matches_chi2_quantiles():
    lo, hi = AB.sigma_ci95(2.8513591721441585, 2)
    # chi2(2) quantiles: 0.025 -> 0.050636, 0.975 -> 7.377759
    assert abs(lo - 2.8513591721441585 * (2 / 7.377759) ** 0.5) < 1e-4
    assert abs(hi - 2.8513591721441585 * (2 / 0.050636) ** 0.5) < 1e-3
    assert 1.4 < lo < 1.6 and 17 < hi < 18.5


def test_rows_rounding_unchanged_by_refactor():
    for r, raw in zip(PT.rows(), PT.rows_raw()):
        assert r["mde80_in_sigma"] == round(raw["mde80_in_sigma"], 2)
