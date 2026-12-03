"""X-alpha exploratory check (DV27 g iii): per-cell summary of alpha 0.025 vs 0.05."""
import numpy as np
import pytest

import phase2_xalpha as X


def test_summarise_counts_union_and_ignores_incorrect():
    correct = np.array([1, 1, 1, 1, 0], bool)
    ref = {"ce": np.array([1, 0, 0, 0, 1], bool), "margin": np.array([0, 1, 0, 0, 0], bool)}
    new = {"ce": np.array([1, 0, 1, 0, 1], bool), "margin": np.array([0, 0, 0, 0, 0], bool)}
    r = X.summarise(correct, ref, new)
    assert r["n_correct"] == 4
    assert r["asr_ref_pt"] == pytest.approx(50.0) and r["asr_new_pt"] == pytest.approx(50.0)
    assert r["only_ref"] == 1 and r["only_new"] == 1
    assert r["asr_ce_ref_pt"] == pytest.approx(25.0) and r["asr_margin_new_pt"] == pytest.approx(0.0)
    assert r["diff_new_minus_ref_pt"] == pytest.approx(0.0)


def test_constants_match_dv27():
    assert (X.CONFIG, X.K, X.R0, X.ALPHA_REF, X.ALPHA_NEW) == ("s4a", 1000, 0, 0.05, 0.025)
    assert len(X.CELLS) == 6
