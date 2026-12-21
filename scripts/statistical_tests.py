#!/usr/bin/env python3
"""Standalone statistical tests used across BeliefVeil evaluations.

Implements exact routines documented in Appendix B.3:
  - Scenario-clustered paired DeLong SE and paired t_{N-1}-TOST
  - Unpaired DeLong SE and Hanley-McNeil SE
  - Exact two-sided McNemar test
  - Exact Clopper-Pearson binomial confidence intervals
  - Exact / Monte Carlo paired sign-flip permutation p-value
  - Holm-Bonferroni and Benjamini-Hochberg multiplicity adjustments
"""
from __future__ import annotations

import itertools
import math
from typing import Any

import numpy as np
from scipy.stats import beta as beta_dist
from scipy.stats import binomtest, norm
from scipy.stats import t as student_t


def clopper_pearson_ci(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Exact two-sided (1 - alpha) Clopper-Pearson confidence interval."""
    if n <= 0:
        return (0.0, 1.0)
    lo = 0.0 if k == 0 else float(beta_dist.ppf(alpha / 2.0, k, n - k + 1))
    hi = 1.0 if k == n else float(beta_dist.ppf(1.0 - alpha / 2.0, k + 1, n - k))
    return (round(lo, 4), round(hi, 4))


def exact_mcnemar(a: list[bool], b: list[bool]) -> dict[str, Any]:
    """Exact two-sided paired McNemar test via binomial test on discordant pairs."""
    if len(a) != len(b):
        raise ValueError("Paired lists must have equal length")
    n10 = sum(1 for x, y in zip(a, b) if x and not y)
    n01 = sum(1 for x, y in zip(a, b) if (not x) and y)
    disc = n10 + n01
    p_val = 1.0 if disc == 0 else float(binomtest(min(n10, n01), disc, 0.5, alternative="two-sided").pvalue)
    return {
        "n": len(a),
        "n10": n10,
        "n01": n01,
        "rate_a": round(sum(a) / len(a), 4) if a else 0.0,
        "rate_b": round(sum(b) / len(b), 4) if b else 0.0,
        "p_value": round(p_val, 6),
    }


def delong_ses_paired(x1: np.ndarray, x0: np.ndarray) -> dict[str, float]:
    """Scenario-clustered paired DeLong SE, unpaired DeLong SE, and Hanley-McNeil SE.

    ``x1[i]`` and ``x0[i]`` are the secret-present (H=1) and secret-absent (H=0)
    observer scores for paired scenario ``i = 1..N``.
    """
    x1 = np.asarray(x1, dtype=float)
    x0 = np.asarray(x0, dtype=float)
    n = len(x1)
    if n < 2 or len(x0) != n:
        raise ValueError("Paired DeLong requires equal-length arrays with N >= 2")

    cmp = (x1[:, None] > x0[None, :]).astype(float) + 0.5 * (x1[:, None] == x0[None, :]).astype(float)
    v10 = cmp.mean(axis=1)
    v01 = cmp.mean(axis=0)
    theta = float(v10.mean())

    s10_sq = float(np.var(v10, ddof=1))
    s01_sq = float(np.var(v01, ddof=1))
    cov_10_01 = float(np.cov(v10, v01, ddof=1)[0, 1])

    var_unpaired = (s10_sq + s01_sq) / n
    infl = (v10 - theta) + (v01 - theta)
    var_paired = float(np.sum(infl ** 2) / (n * (n - 1)))

    q1 = theta / (2.0 - theta) if theta < 2.0 else 0.5
    q2 = (2.0 * theta * theta) / (1.0 + theta)
    var_hm = max(
        0.0,
        (theta * (1.0 - theta) + (n - 1) * (q1 - theta * theta) + (n - 1) * (q2 - theta * theta))
        / (n * n),
    )
    return {
        "auroc": theta,
        "se_delong_paired": math.sqrt(max(0.0, var_paired)),
        "se_delong_unpaired": math.sqrt(max(0.0, var_unpaired)),
        "se_hanley_mcneil": math.sqrt(var_hm),
        "cov_v10_v01": cov_10_01,
    }


def analytic_tost(
    theta: float,
    se: float,
    delta: float,
    *,
    df: int | None = None,
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Two one-sided equivalence test (TOST) around 0.50 +/- delta."""
    lo_b, hi_b = 0.50 - delta, 0.50 + delta
    if not np.isfinite(se) or se <= 1e-12:
        in_band = (theta > lo_b) and (theta < hi_b)
        return {
            "ci90": [round(theta, 4), round(theta, 4)],
            "p_lower": 0.0 if theta > lo_b else 1.0,
            "p_upper": 0.0 if theta < hi_b else 1.0,
            "p_tost": 0.0 if in_band else 1.0,
            "pass_tost": bool(in_band),
        }
    t_lo = (theta - lo_b) / se
    t_hi = (hi_b - theta) / se
    if df is None:
        crit = float(norm.ppf(1.0 - alpha))
        p_lo = float(norm.sf(t_lo))
        p_hi = float(norm.sf(t_hi))
    else:
        crit = float(student_t.ppf(1.0 - alpha, df=df))
        p_lo = float(student_t.sf(t_lo, df=df))
        p_hi = float(student_t.sf(t_hi, df=df))
    p_tost = max(p_lo, p_hi)
    ci90 = [theta - crit * se, theta + crit * se]
    return {
        "ci90": [round(ci90[0], 4), round(ci90[1], 4)],
        "p_lower": round(p_lo, 5),
        "p_upper": round(p_hi, 5),
        "p_tost": round(p_tost, 5),
        "pass_tost": bool(p_tost < alpha),
    }


def paired_delong_tost(
    x1: list[float] | np.ndarray,
    x0: list[float] | np.ndarray,
    margins: tuple[float, ...] = (0.15, 0.10, 0.05),
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Primary two-world AUROC equivalence endpoint (paired DeLong t_{N-1}-TOST)."""
    stats = delong_ses_paired(np.asarray(x1, dtype=float), np.asarray(x0, dtype=float))
    n = len(x1)
    out: dict[str, Any] = {
        "n_pairs": n,
        "auroc": round(stats["auroc"], 4),
        "se_paired": round(stats["se_delong_paired"], 4),
        "tost": {},
    }
    for m in margins:
        out["tost"][f"pm_{int(round(m * 100)):02d}"] = analytic_tost(
            stats["auroc"], stats["se_delong_paired"], m, df=n - 1, alpha=alpha
        )
    return out


def exact_sign_flip_p(diffs: np.ndarray, n_perm: int = 50_000, seed: int = 42) -> float:
    """Two-sided paired sign-flip permutation test."""
    diffs = np.asarray(diffs, dtype=float)
    nz = diffs[np.abs(diffs) > 1e-12]
    m = len(nz)
    if m == 0:
        return 1.0
    obs = abs(float(np.mean(nz)))
    if m <= 16:
        exceed = sum(
            1
            for signs in itertools.product((-1.0, 1.0), repeat=m)
            if abs(float(np.mean(nz * np.asarray(signs)))) >= obs - 1e-12
        )
        return float(exceed / (1 << m))
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(n_perm, m))
    means = np.abs(np.mean(signs * nz[None, :], axis=1))
    return float((np.sum(means >= obs - 1e-12) + 1) / (n_perm + 1))


def adjust_pvalues(p_map: dict[str, float]) -> dict[str, dict[str, float]]:
    """Holm-Bonferroni and Benjamini-Hochberg adjusted p-values."""
    keys = list(p_map.keys())
    m = len(keys)
    order = sorted(range(m), key=lambda i: p_map[keys[i]])
    holm = [0.0] * m
    prev = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, max(prev, p_map[keys[idx]] * (m - rank)))
        holm[idx] = round(val, 5)
        prev = val
    bh = [0.0] * m
    nxt = 1.0
    for rank in range(m - 1, -1, -1):
        idx = order[rank]
        val = min(1.0, min(nxt, p_map[keys[idx]] * m / (rank + 1)))
        bh[idx] = round(val, 5)
        nxt = val
    return {
        keys[i]: {"raw_p": round(p_map[keys[i]], 5), "holm_p": holm[i], "bh_p": bh[i]}
        for i in range(m)
    }


def main() -> None:
    rng = np.random.default_rng(7)
    x1 = rng.normal(0.50, 0.08, size=72)
    x0 = rng.normal(0.50, 0.08, size=72)
    res = paired_delong_tost(x1, x0)
    mc = exact_mcnemar([True] * 25 + [False] * 5, [True] * 10 + [False] * 20)
    cp = clopper_pearson_ci(0, 90)
    print("Self-test paired DeLong TOST (null N=72):", res)
    print("Self-test exact McNemar:", mc)
    print("Self-test Clopper-Pearson 0/90 95% CI:", cp)


if __name__ == "__main__":
    main()
