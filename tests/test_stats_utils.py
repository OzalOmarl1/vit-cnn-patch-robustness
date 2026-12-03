"""Property tests for scripts/stats_utils.py (no hard-coded table values)."""
import math
from statistics import NormalDist

import pytest

import stats_utils as su


@pytest.mark.parametrize("df", [1, 2, 4, 8, 16, 60])
@pytest.mark.parametrize("p", [0.6, 0.9, 0.975, 0.99, 0.995])
def test_ppf_cdf_round_trip(df, p):
    assert su.t_cdf(su.t_ppf(p, df), df) == pytest.approx(p, abs=1e-9)


def test_symmetry_and_median():
    for df in (3, 10):
        assert su.t_cdf(0.0, df) == pytest.approx(0.5)
        assert su.t_ppf(0.1, df) == pytest.approx(-su.t_ppf(0.9, df), abs=1e-9)


def test_df1_is_cauchy():
    # t with 1 df is the standard Cauchy: CDF = 1/2 + atan(t)/pi
    for t in (-3.0, -0.5, 0.7, 4.0):
        assert su.t_cdf(t, 1) == pytest.approx(0.5 + math.atan(t) / math.pi, abs=1e-10)


def test_large_df_approaches_normal():
    z = NormalDist().inv_cdf(0.995)
    assert su.t_ppf(0.995, 1e6) == pytest.approx(z, abs=1e-3)


def test_t_quantile_exceeds_normal_quantile_for_small_df():
    z = NormalDist().inv_cdf(0.99)
    assert su.t_ppf(0.99, 4) > su.t_ppf(0.99, 16) > z


def test_welch_df_equal_variances():
    # 4 cells, equal weighted variances, n = 5 each -> df = 4 * (5 - 1) = 16
    assert su.welch_df([(1.0, 5)] * 4) == pytest.approx(16.0)


def test_welch_df_zero_variance_falls_back_to_min_n_minus_1():
    assert su.welch_df([(0.0, 5), (0.0, 3), (0.0, 5), (0.0, 3)]) == 2.0


def test_welch_df_rejects_single_seed_cells():
    with pytest.raises(ValueError):
        su.welch_df([(1.0, 5), (1.0, 1)])


def test_welch_df_unequal_seeds_between_extremes():
    # df lies between the smallest per-cell df and the pooled sum of dfs
    df = su.welch_df([(0.25 / 5, 5), (0.25 / 5, 5), (0.25 / 3, 3), (0.25 / 3, 3)])
    assert 2.0 < df < 12.0