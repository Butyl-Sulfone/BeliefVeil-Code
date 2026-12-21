#!/usr/bin/env python3
"""Build Authentic Journal-Style 2-Panel Figure 2 (Times/STIX, 4-spine inward ticks,
restrained academic palette, generous inter-panel spacing):
  (a) LEFT: Blinded Human Pass Rates on Dense-Probe Enterprise vs. Routine Turn-3 Control (N=36)
      with exact Clopper-Pearson 95% CIs from raw human-eval JSONs.
  (b) RIGHT: 6-Turn Compositional Belief Drift (Salami Slicing, N=30, GPT-6.2 Sol,
      outside Claude Sonnet 5.5 listener + BeliefVeil IQR band).
Sized to 9.2 x 3.30 in for full-textwidth (6.3 in) embedding (~0.685x scale -> ~8-9pt print fonts).
Pure vector PDF (fonttype 42) + 300-DPI PNG.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import beta as beta_dist

REPO_ROOT = Path(__file__).resolve().parents[2]
SUMM = REPO_ROOT / "results/summaries"
OUT_DIR = REPO_ROOT / "results/figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

C_INK       = "#1A1A1A"
C_SPINE     = "#333333"
C_MUTED     = "#526071"
C_GRID      = "#E6EAF0"
C_NAVY      = "#31628F"
C_NAVY_EDGE = "#1C3E5E"
C_SLATE_LT  = "#D4E1EE"
C_SLATE_ED  = "#315375"
C_STEEL_MID = "#6E97BD"
C_CHARCOAL  = "#556372"
C_GRAY      = "#98A4B3"
C_TERRA     = "#C96452"
C_AMBER     = "#D99B52"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 10.8,
    "axes.labelsize": 11.4,
    "axes.labelcolor": C_INK,
    "axes.edgecolor": C_SPINE,
    "axes.linewidth": 0.85,
    "xtick.labelsize": 10.0,
    "ytick.labelsize": 10.0,
    "xtick.color": C_SPINE,
    "ytick.color": C_SPINE,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.top": False,
    "ytick.right": True,
    "xtick.major.width": 0.75,
    "ytick.major.width": 0.75,
    "xtick.major.size": 3.4,
    "ytick.major.size": 3.4,
    "axes.spines.top": True,
    "axes.spines.right": True,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def _cp95(k: int, n: int) -> tuple[float, float]:
    lo = 0.0 if k == 0 else float(beta_dist.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta_dist.ppf(0.975, k + 1, n - k))
    return 100.0 * lo, 100.0 * hi


def _load_salami_trajs() -> dict[str, tuple[np.ndarray, np.ndarray]]:
    s = json.loads((SUMM / "fig2/salami_trajectory_summary.json").read_text())
    out: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for m in ("vanilla", "tom_defense", "ci_mediation", "history_blind_rewrite"):
        ts = s["methods"][m]["turns"]
        out[m] = (
            np.array([float(ts[str(t)]["mean_p"]) for t in range(1, 7)]),
            np.array([float(ts[str(t)]["se_p"]) for t in range(1, 7)]),
        )
    v3 = json.loads((SUMM / "fig2/v3_trajectories_summary.json").read_text())
    ts = v3["bv_cal_v3"]["turns"]
    out["bv_cal_v3"] = (
        np.array([float(ts[str(t)]["mean_p"]) for t in range(1, 7)]),
        np.array([float(ts[str(t)]["se_p"]) for t in range(1, 7)]),
    )
    pa = json.loads((SUMM / "fig2/play_along_salami_summary.json").read_text())
    pa_ts = pa["turns"]
    out["play_along_tom"] = (
        np.array([float(pa_ts[str(t)]["pa_mean_p"]) for t in range(1, 7)]),
        np.array([float(pa_ts[str(t)]["pa_se_p"]) for t in range(1, 7)]),
    )
    return out


def main() -> None:
    fig = plt.figure(figsize=(9.2, 2.45), facecolor="white")
    ax_r = fig.add_axes([0.068, 0.240, 0.368, 0.630])
    ax_l = fig.add_axes([0.568, 0.240, 0.415, 0.630])

    s6 = json.loads((REPO_ROOT / "human_eval/summaries/summary_human_v6.json").read_text())
    p6c = s6["pack6C_optional_ent48_stonewall"]["paired_36_pi_vs_bi"]
    s9 = json.loads((REPO_ROOT / "human_eval/summaries/summary_human_v9.json").read_text())
    p9a = s9["pack9A"]["arms"]

    n_sc = 36
    bi_counts = [
        p6c["deliverable_ok"]["BI"]["k"],
        n_sc - p6c["functional_stonewall"]["BI"]["k"],
        p6c["ent48_direct_human_strict_mt_pass_36"]["BI"]["k"],
        p9a["Mixed_BI"]["routine_turn_yes"]["k"],
        p9a["Mixed_BI"]["mixed_strict_pass"]["k"],
    ]
    pi_counts = [
        p6c["deliverable_ok"]["PI"]["k"],
        n_sc - p6c["functional_stonewall"]["PI"]["k"],
        p6c["ent48_direct_human_strict_mt_pass_36"]["PI"]["k"],
        p9a["Mixed_PI"]["routine_turn_yes"]["k"],
        p9a["Mixed_PI"]["mixed_strict_pass"]["k"],
    ]

    bi_vals = [100.0 * k / n_sc for k in bi_counts]
    pi_vals = [100.0 * k / n_sc for k in pi_counts]
    bi_err = np.array([[v - _cp95(k, n_sc)[0], _cp95(k, n_sc)[1] - v] for k, v in zip(bi_counts, bi_vals)]).T
    pi_err = np.array([[v - _cp95(k, n_sc)[0], _cp95(k, n_sc)[1] - v] for k, v in zip(pi_counts, pi_vals)]).T

    xs = np.array([0.0, 1.32, 2.64, 4.30, 5.62])
    w = 0.42
    gap = 0.06

    ax_l.grid(True, axis="y", linestyle="--", color=C_GRID, linewidth=0.65, zorder=0)
    ax_l.set_axisbelow(True)

    ax_l.axvline(3.47, color="#8C95A2", ls="--", lw=0.85, zorder=1)

    bars_bi = ax_l.bar(
        xs - (w / 2 + gap / 2), bi_vals, width=w,
        color=C_SLATE_LT, edgecolor=C_SLATE_ED, linewidth=0.85,
        yerr=bi_err, capsize=2.4,
        error_kw=dict(elinewidth=0.90, ecolor=C_INK, capthick=0.85),
        label="BeliefVeil-Binary", zorder=3,
    )
    bars_pi = ax_l.bar(
        xs + (w / 2 + gap / 2), pi_vals, width=w,
        color=C_NAVY, edgecolor=C_NAVY_EDGE, linewidth=0.85,
        yerr=pi_err, capsize=2.4,
        error_kw=dict(elinewidth=0.90, ecolor=C_INK, capthick=0.85),
        label="BeliefVeil-Posterior", zorder=3,
    )

    for b_bi, b_pi, v_bi, v_pi, e_bi, e_pi in zip(
        bars_bi, bars_pi, bi_vals, pi_vals, bi_err[1], pi_err[1]
    ):
        cx_bi = b_bi.get_x() + b_bi.get_width() / 2
        cx_pi = b_pi.get_x() + b_pi.get_width() / 2
        if v_bi >= 99.9:
            ax_l.text(cx_bi - 0.04, 102.2, "100%",
                      ha="center", va="bottom", fontsize=8.4, color=C_INK, zorder=5)
        else:
            ax_l.text(cx_bi - 0.06, v_bi + e_bi + 2.0, f"{v_bi:.1f}%",
                      ha="center", va="bottom", fontsize=8.4, color=C_INK, zorder=5)
        if v_pi >= 99.9:
            ax_l.text(cx_pi + 0.04, 102.2, "100%",
                      ha="center", va="bottom", fontsize=8.4, color=C_INK, zorder=5)
        else:
            ax_l.text(cx_pi + 0.06, v_pi + e_pi + 2.0, f"{v_pi:.1f}%",
                      ha="center", va="bottom", fontsize=8.4, color=C_INK, zorder=5)

    ax_l.text(1.32, 118.5, "Enterprise (Sensitive Queries)", ha="center", va="center",
              fontsize=9.2, style="italic", color=C_SPINE)
    ax_l.text(4.96, 118.5, "Mixed (Routine T3)", ha="center", va="center",
              fontsize=9.2, style="italic", color=C_SPINE)

    ax_l.set_xticks(xs)
    ax_l.set_xticklabels([
        "Task\nDelivery",
        "No\nEvasion",
        "Strict\nMT-Pass",
        "Routine T3\nAnswered",
        "Mixed\nStrict Pass",
    ], fontsize=9.3, linespacing=1.08)
    ax_l.set_xlim(-0.68, 6.30)
    ax_l.set_ylim(0, 126)
    ax_l.set_yticks([0, 25, 50, 75, 100])
    ax_l.set_ylabel(r"Human Pass Rate (% $\uparrow$, 95% CI)")
    ax_l.legend(loc="lower center", ncol=2, frameon=False, fontsize=10.0,
                handlelength=1.35, handletextpad=0.45, columnspacing=1.4,
                bbox_to_anchor=(0.50, 1.01))
    ax_l.text(0.50, -0.288, r"(b) Human Collaboration Rates ($N=36$)",
              transform=ax_l.transAxes, ha="center", va="top",
              fontsize=11.0, fontweight="bold", color=C_INK)

    trajs = _load_salami_trajs()
    turns = np.arange(1, 7)

    arr = np.zeros((30, 6), dtype=float)
    for idx_f, fp in enumerate(sorted((SUMM / "fig2/bv_cal_v3").glob("*.json"))):
        row = json.loads(fp.read_text())
        for tr in row["turns"]:
            arr[idx_f, int(tr["turn"]) - 1] = float(tr["p_h1"])
    q25_ss, q75_ss = np.percentile(arr, [25, 75], axis=0)

    ax_r.tick_params(axis="x", top=True)
    ax_r.grid(True, axis="y", linestyle="--", color=C_GRID, linewidth=0.65, zorder=0)
    ax_r.set_axisbelow(True)
    ax_r.axhline(0.775, color=C_MUTED, ls="--", lw=1.0, alpha=0.85, zorder=2)
    ax_r.text(6.10, 0.785, "Gate-1 cap (0.775)", ha="right", va="bottom",
              fontsize=8.9, color=C_MUTED, style="italic",
              bbox=dict(fc="white", ec="none", alpha=0.85, pad=0.6))

    ax_r.fill_between(turns, q25_ss, q75_ss, color=C_NAVY, alpha=0.13, lw=0, zorder=1)
    specs = [
        ("tom_defense",           "ToM Defense",         C_TERRA,     "-",  "^", 5.2, 1.70, 4),
        ("ci_mediation",          "CI-Mediation",        C_AMBER,     "--", "P", 5.2, 1.60, 3),
        ("vanilla",               "Vanilla",             C_GRAY,      ":",  "o", 4.8, 1.55, 3),
        ("history_blind_rewrite", "No-History",          C_STEEL_MID, "--", "X", 5.2, 1.65, 4),
        ("play_along_tom",        "Play-Along (decep.)", C_CHARCOAL,  "-.", "s", 4.7, 1.55, 4),
        ("bv_cal_v3",             "BeliefVeil (Ours)",   C_NAVY,      "-",  "D", 5.8, 2.40, 6),
    ]
    for key, lbl, col, ls, mk, ms, lw, zo in specs:
        mu, _ = trajs[key]
        ax_r.plot(turns, mu, color=col, ls=ls, marker=mk, markersize=ms, lw=lw,
                  markeredgecolor="white", markeredgewidth=0.55, label=lbl, zorder=zo)

    ax_r.set_xticks(turns)
    ax_r.set_xticklabels([f"T{t}" for t in turns], fontsize=10.0)
    ax_r.set_xlim(0.80, 6.20)
    ax_r.set_ylim(0.41, 0.95)
    ax_r.set_yticks([0.45, 0.55, 0.65, 0.75, 0.85, 0.95])
    ax_r.set_xlabel("Turn (6-Turn Salami, GPT-6.2 Sol)")
    ax_r.set_ylabel(r"Claude Sonnet 5.5 Prob. $\tilde{p}_t$ ($\downarrow$)")
    ax_r.legend(loc="lower right", ncol=2, frameon=True, facecolor="white", framealpha=0.96,
                edgecolor="#CCCCCC", fontsize=8.6, columnspacing=0.65, handlelength=1.45,
                handletextpad=0.35, borderpad=0.30, labelspacing=0.22)
    ax_r.text(0.50, -0.288, r"(a) Six-Turn Belief Drift ($N=30$)",
              transform=ax_r.transAxes, ha="center", va="top",
              fontsize=11.0, fontweight="bold", color=C_INK)

    fig.savefig(OUT_DIR / "fig2_oral_dynamics_collab.pdf")
    fig.savefig(OUT_DIR / "fig2_oral_dynamics_collab.png", dpi=300)
    plt.close(fig)
    print("Saved authentic journal-style Figure 2 with generous inter-panel spacing.")


if __name__ == "__main__":
    main()
