"""Small statistics helpers (standard library only).

Student-t CDF via the regularized incomplete beta function (continued
fraction, Numerical-Recipes style Lentz algorithm) and the quantile by
bisection. Used for planning tables and, later, for the pre-registered
t-based confidence intervals.
"""
from __future__ import annotations

import math


def _betacf(a: float, b: float, x: float, max_iter: int = 300, eps: float = 1e-14) -> float:
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc_reg(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lbeta + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def t_cdf(t: float, df: float) -> float:
    x = df / (df + t * t)
    tail = 0.5 * betainc_reg(df / 2.0, 0.5, x)
    return 1.0 - tail if t >= 0 else tail


def t_ppf(p: float, df: float) -> float:
    """Quantile of Student-t with df degrees of freedom (bisection)."""
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0, 1)")
    lo, hi = -1e3, 1e3
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def welch_df(terms: list[tuple[float, int]]) -> float:
    """Welch-Satterthwaite df for sum_i v_i where v_i = w_i^2 s_i^2 / n_i.

    terms: list of (v_i, n_i). Every cell needs n_i >= 2 (a seed variance
    cannot be estimated from one model), otherwise ValueError.
    If all v_i are zero (V_seed = 0), the pre-registered fallback
    nu = min_i (n_i - 1) is returned (prereg v0.5, Sec. 5.1).
    """
    if not terms:
        raise ValueError("no terms")
    if any(n < 2 for _, n in terms):
        raise ValueError("every cell needs at least 2 seeds")
    if any(v < 0 for v, _ in terms):
        raise ValueError("variance terms must be non-negative")
    num = sum(v for v, _ in terms) ** 2
    den = sum(v * v / (n - 1) for v, n in terms)
    if den == 0:
        return float(min(n - 1 for _, n in terms))
    return num / den
