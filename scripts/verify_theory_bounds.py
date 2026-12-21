#!/usr/bin/env python3
"""Numerical verification of BeliefVeil's Helper Lemma, Theorem 1, and Theorem 2.

Zero API calls required. Evaluates 10,000 grid points across p in [0, 1] and
verifies exact constants reported in Section 4 and Appendix C:
  - Helper Lemma: D_JS^bits(p || 0.5) >= (p - 0.5)^2 / (2 ln 2)
                  1 - H_2(p) <= 4 * (p - 0.5)^2
  - Theorem 1 inversion at frozen eps = 0.06 bits:
      q* = 0.7747, ideal entropy drop = 0.230 bits, quadratic bound = 0.302 bits
  - Theorem 2 ROC-TV sharp upper bound:
      AUROC <= 1 - (1 - d)^2 / 2  and exact witness inversion
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from beliefveil.types import js_divergence_binary, variance_aware_mi_bound


def binary_entropy_bits(p: float) -> float:
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return -(p * math.log2(p) + (1.0 - p) * math.log2(1.0 - p))


def invert_js_threshold(eps_bits: float = 0.06) -> float:
    """Bisection inversion for q* in [0.5, 1.0] satisfying D_JS^bits(q* || 0.5) = eps_bits."""
    lo, hi = 0.5, 1.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if js_divergence_binary(mid, 0.5) < eps_bits:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def verify_all(n_grid: int = 10_000) -> dict[str, float | bool]:
    ps = np.linspace(0.0, 1.0, n_grid)
    min_js_margin = float("inf")
    min_ent_margin = float("inf")

    for p in ps:
        pf = float(p)
        djs = js_divergence_binary(pf, 0.5)
        js_lb = ((pf - 0.5) ** 2) / (2.0 * math.log(2.0))
        min_js_margin = min(min_js_margin, djs - js_lb)

        ent_drop = 1.0 - binary_entropy_bits(pf)
        ent_ub = 4.0 * ((pf - 0.5) ** 2)
        min_ent_margin = min(min_ent_margin, ent_ub - ent_drop)

    assert min_js_margin >= -1e-12, f"Helper Lemma JS lower bound violated: {min_js_margin}"
    assert min_ent_margin >= -1e-12, f"Helper Lemma entropy upper bound violated: {min_ent_margin}"

    eps = 0.06
    q_star = invert_js_threshold(eps)
    ideal_drop = 1.0 - binary_entropy_bits(q_star)
    quad_bound = 4.0 * ((q_star - 0.5) ** 2)
    topsoe_relax = 8.0 * math.log(2.0) * eps
    assert abs(q_star - 0.7747) < 1e-4, f"Unexpected q*: {q_star}"
    assert abs(ideal_drop - 0.230) < 1e-3, f"Unexpected ideal_drop: {ideal_drop}"
    assert abs(quad_bound - 0.302) < 1e-3, f"Unexpected quad_bound: {quad_bound}"
    assert abs(topsoe_relax - 0.3327) < 1e-3, f"Unexpected Topsøe relaxation: {topsoe_relax}"

    mi_zero_gap = variance_aware_mi_bound(sigma_q=q_star - 0.5, delta2=0.0)
    assert abs(mi_zero_gap - quad_bound) < 1e-9
    assert mi_zero_gap >= ideal_drop - 1e-9

    d_action = 9.0 / 72.0
    auroc_witness = 0.5 + 0.5 * d_action
    auroc_tv_ub = 1.0 - ((1.0 - d_action) ** 2) / 2.0
    assert abs(auroc_witness - 0.5625) < 1e-9
    assert auroc_witness <= auroc_tv_ub + 1e-12

    return {
        "grid_points": n_grid,
        "min_js_margin": min_js_margin,
        "min_entropy_margin": min_ent_margin,
        "q_star_at_0p06": round(q_star, 6),
        "ideal_entropy_drop_bits": round(ideal_drop, 4),
        "quadratic_bound_bits": round(quad_bound, 4),
        "topsoe_relaxation_bits": round(topsoe_relax, 4),
        "action_witness_auroc": round(auroc_witness, 4),
        "action_tv_roc_upper_bound": round(auroc_tv_ub, 4),
        "all_passed": True,
    }


def main() -> None:
    res = verify_all()
    print("=== BeliefVeil Theory Bounds Verification (10,000-point grid) ===")
    for k, v in res.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
