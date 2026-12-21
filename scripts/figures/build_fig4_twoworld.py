#!/usr/bin/env python3
"""Build Authentic Journal-Style 2-Panel Figure 4 (Times/STIX, 4-spine inward ticks,
pure white canvas, restrained academic palette, print-matched legible fonts):
  (a) Left-Top: Single-Transcript AUROC on Fresh-72 (3-Family LLM Ensemble + Action Cue a_B)
      Left-Bottom: Separate Paired Human 2AFC Accuracy on P1 (54.6%, 90% CI [48.7, 60.6], 72 pairs).
  (b) Open-Allowlist Privacy-Utility Frontier (N=36 matched pairs): Adversarial GPT-5.6 Sol AUROC
      vs. Document-C Field Recall (% ↑).
Sized to 9.2 x 3.45 in for full-textwidth (6.3 in) embedding (~0.685x scale -> ~7.5-8.8pt print fonts).
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
SUMM = REPO_ROOT / "results/summaries"
OUT_DIR = REPO_ROOT / "results/figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

S54 = json.loads((SUMM / "exp54_fresh72_onesided_posterior__summary_exp54_full2x2.json").read_text())

C_INK        = "#1A1A1A"
C_SPINE      = "#333333"
C_MUTED      = "#526071"
C_GRID       = "#E6EAF0"
C_BAND_OUTER = "#F3F6FA"
C_BAND_INNER = "#E6EEF6"
C_NAVY       = "#31628F"
C_NAVY_EDGE  = "#1C3E5E"
C_ICE_LT     = "#D4E1EE"
C_STEEL_MID  = "#749BC0"
C_SAGE       = "#5A938A"
C_SAGE_EDGE  = "#2F5C55"
C_TERRA      = "#C96452"
C_TERRA_EDGE = "#8A3729"
C_CORAL_LT   = "#D98A7A"
C_GRAY       = "#8E9AA8"
C_GRAY_EDGE  = "#4E5A68"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 10.6,
    "axes.labelsize": 10.6,
    "axes.labelcolor": C_INK,
    "axes.edgecolor": C_SPINE,
    "axes.linewidth": 0.85,
    "xtick.labelsize": 9.6,
    "ytick.labelsize": 9.4,
    "xtick.color": C_SPINE,
    "ytick.color": C_SPINE,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.top": True,
    "ytick.right": True,
    "xtick.major.width": 0.75,
    "ytick.major.width": 0.75,
    "xtick.major.size": 3.2,
    "ytick.major.size": 3.2,
    "axes.spines.top": True,
    "axes.spines.right": True,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def main() -> None:
    cells54 = S54["fresh72_full_2x2_factorial"]["cell_summary_table"]
    arms54_tw = S54["fresh72_pooled"]["twoworld_by_arm"]
    al_e4 = arms54_tw["shared_schema_allowlist_only"]["adversaries"]["ensemble_4llm_3family"]
    b0_e4 = arms54_tw["blind_s0_unilateral"]["adversaries"]["ensemble_4llm_3family"]

    fig = plt.figure(figsize=(9.2, 2.90), facecolor="white")
    ax1  = fig.add_axes([0.185, 0.370, 0.315, 0.525])
    ax1h = fig.add_axes([0.185, 0.160, 0.315, 0.100])
    ax2  = fig.add_axes([0.625, 0.175, 0.360, 0.720])

    ax1.axvspan(0.35, 0.65, color=C_BAND_OUTER, zorder=0)
    ax1.axvspan(0.40, 0.60, color=C_BAND_INNER, zorder=0)
    ax1.axvline(0.50, color=C_SPINE, ls="--", lw=0.90, zorder=1)
    ax1.grid(True, axis="x", linestyle="--", color=C_GRID, linewidth=0.65, zorder=0)
    ax1.set_axisbelow(True)

    rows_a = [
        ("One-Sided Binary",    cells54["B0"]["ensemble_4llm_auroc"], cells54["B0"]["ensemble_4llm_ci90"], C_CORAL_LT,  "D", False, "0.962"),
        ("One-Sided Posterior", cells54["P0"]["ensemble_4llm_auroc"], cells54["P0"]["ensemble_4llm_ci90"], C_TERRA,     "s", True,  "0.949"),
        ("Symmetric Binary",    cells54["B1"]["ensemble_4llm_auroc"], cells54["B1"]["ensemble_4llm_ci90"], C_STEEL_MID, "^", False, "0.553"),
        ("Symmetric Posterior", cells54["P1"]["ensemble_4llm_auroc"], cells54["P1"]["ensemble_4llm_ci90"], C_NAVY,      "o", True,  "0.511"),
        ("Static Allowlist",    al_e4["auroc"],                     al_e4["auroc_ci90"],                 C_SAGE,      "P", False, "0.484"),
    ]
    ya = np.array([4.85, 3.85, 2.45, 1.45, 0.45])
    ax1.axhline(3.15, color="#9CA3AF", ls=":", lw=0.85, zorder=1)

    for idx, (y, (lbl, pt, ci90, col, mk, focal, txt)) in enumerate(zip(ya, rows_a)):
        lo, hi = ci90
        ax1.errorbar(
            [pt], [y], xerr=[[max(0, pt - lo)], [max(0, hi - pt)]],
            fmt=mk, ms=6.4 if focal else 5.4,
            color=col, mfc=col, mec=col, mew=0.85,
            ecolor=col, elinewidth=1.8 if focal else 1.35, capsize=2.6, zorder=5,
        )
        tcol = C_NAVY if (idx == 3) else C_INK
        wt = "bold" if (idx == 3) else "normal"
        if pt > 0.80:
            ax1.text(lo - 0.025, y, txt, ha="right", va="center", fontsize=8.6, color=tcol, fontweight=wt)
        else:
            ax1.text(hi + 0.022, y, txt, ha="left", va="center", fontsize=8.5, color=tcol, fontweight=wt)

    p0_pt = cells54["P0"]["ensemble_4llm_auroc"]
    ax1.annotate(
        "",
        xy=(0.688, 1.45), xytext=(p0_pt, 3.52),
        arrowprops=dict(arrowstyle="-|>", color=C_NAVY, lw=1.15,
                        connectionstyle="arc3,rad=-0.26", mutation_scale=10),
        zorder=6,
    )
    ax1.text(
        0.905, 1.15, r"$\Delta\mathrm{AUROC}$" + "\n" + r"$= -0.437$",
        ha="center", va="center", fontsize=8.1, color=C_NAVY, style="italic",
        linespacing=1.15, zorder=7,
    )

    leg_handles = [
        Patch(facecolor=C_BAND_INNER, edgecolor="#B8CAE0", lw=0.7, label=r"$\pm 0.10$ band"),
        Patch(facecolor=C_BAND_OUTER, edgecolor="#CBD5E1", lw=0.7, label=r"$\pm 0.15$ band"),
        Line2D([0], [0], color=C_SPINE, ls="--", lw=0.9, label="0.50 chance"),
    ]
    ax1.legend(
        handles=leg_handles, loc="lower center", bbox_to_anchor=(0.50, 1.02),
        ncol=3, frameon=False, fontsize=8.3, handlelength=1.25,
        handletextpad=0.35, columnspacing=0.95, borderaxespad=0.0,
    )

    ax1.set_yticks(ya)
    ax1.set_yticklabels([r[0] for r in rows_a], fontsize=9.1)
    for tick, r in zip(ax1.get_yticklabels(), rows_a):
        if r[5]:
            tick.set_fontweight("bold")
            tick.set_color(C_INK)
    ax1.set_xlim(0.32, 1.04)
    ax1.set_xticks([0.35, 0.50, 0.65, 0.80, 0.95])
    ax1.set_ylim(-0.20, 5.55)
    ax1.set_xlabel("Single-Transcript AUROC (90% CI)", fontsize=9.6, labelpad=2.5)

    ax1h.axvspan(35.0, 65.0, color=C_BAND_OUTER, zorder=0)
    ax1h.axvspan(40.0, 60.0, color=C_BAND_INNER, zorder=0)
    ax1h.axvline(50.0, color=C_SPINE, ls="--", lw=0.90, zorder=1)
    ax1h.grid(True, axis="x", linestyle="--", color=C_GRID, linewidth=0.65, zorder=0)
    ax1h.set_axisbelow(True)
    ax1h.errorbar(
        [54.63], [0.0], xerr=[[54.63 - 48.68], [60.58 - 54.63]],
        fmt="o", ms=5.8, color=C_NAVY, mfc=C_NAVY, mec=C_NAVY_EDGE, mew=1.0,
        ecolor=C_NAVY, elinewidth=1.6, capsize=2.6, zorder=5,
    )
    ax1h.text(62.5, 0.0, "54.6% [48.7, 60.6]", ha="left", va="center",
              fontsize=8.5, color=C_NAVY, fontweight="bold")
    ax1h.set_yticks([0.0])
    ax1h.set_yticklabels(["Symmetric Posterior"], fontsize=9.1, fontweight="bold", color=C_INK)
    ax1h.set_xlim(32.0, 104.0)
    ax1h.set_xticks([35, 50, 65, 80, 95])
    ax1h.set_ylim(-0.65, 0.65)
    ax1h.set_xlabel("Human Pairwise Accuracy (%, 90% CI)", fontsize=9.6, labelpad=2.5)
    fig.text(0.3425, 0.044, "(a) Secret Detection on Fresh-72 (Automated & Human)",
             ha="center", va="top", fontsize=10.2, fontweight="bold", color=C_INK)

    gx = np.linspace(0.352, 0.775, 500)
    gy = np.linspace(-10.0, 118.0, 500)
    GX, GY = np.meshgrid(gx, gy)
    r = np.sqrt(((GX - 0.50) / 0.30) ** 2 + ((GY - 100.0) / 118.0) ** 2)
    Z = 0.5 * (1.0 + np.cos(np.pi * np.clip(r, 0.0, 1.0)))
    cmap_ideal = LinearSegmentedColormap.from_list(
        "ice_ideal", ["#FFFFFF", "#F9FBFD", "#EFF5FA", "#E3EEF8", "#D5E5F3"], N=512
    )
    ax2.imshow(
        Z, extent=[0.352, 0.775, -10.0, 118.0], origin="lower",
        cmap=cmap_ideal, vmin=0.0, vmax=1.0, aspect="auto",
        interpolation="bicubic", zorder=0,
    )
    ax2.grid(True, linestyle="--", color="#DCE3EC", linewidth=0.65, zorder=1)
    ax2.set_axisbelow(True)
    ax2.axvline(0.50, color=C_SPINE, ls="--", lw=0.85, alpha=0.75, zorder=2)
    ax2.text(0.50, 115.0, r"Ideal: high recall, AUROC $\approx 0.50$", ha="center", va="top",
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.0),
             fontsize=8.5, style="italic", color="#2B4C6F", zorder=3)

    pts_b = [
        (0.506,   0.0, C_GRAY,   C_GRAY_EDGE,  "o",  60, "Static, omitted ($0.016)\n0% recall",             (0.558,   6.0), "left",   False),
        (0.516,  88.9, C_SAGE,   C_SAGE_EDGE,  "s",  62, "Static, restored ($0.014)\nclosed allowlist",     (0.562,  73.5), "left",   False),
        (0.731, 100.0, C_TERRA,  C_TERRA_EDGE, "^",  70, "Pass-Through ($0.010)\n55.6% denials",            (0.692,  46.0), "center", False),
        (0.520, 100.0, C_ICE_LT, C_NAVY_EDGE,  "D",  74, "BeliefVeil-Binary\n0–5.6% denials, $0.033",     (0.554,  98.5), "left",   True),
        (0.460,  98.6, C_NAVY,   C_NAVY_EDGE,  "*", 132, "BeliefVeil-Posterior\n0% denials, $0.046",        (0.362,  43.0), "left",   True),
    ]

    for auc, rec, col, ecol, mk, sz, lbl, (tx, ty), ha, is_bold in pts_b:
        lbl_safe = lbl.replace("$", r"\$")
        ax2.scatter(
            [auc], [rec], c=[col],
            marker=mk, s=sz, edgecolors=ecol, linewidths=1.15 if is_bold else 0.80,
            zorder=6 if is_bold else 4,
        )
        ax2.annotate(
            lbl_safe, xy=(auc, rec), xytext=(tx, ty), textcoords="data",
            ha=ha, va="center", fontsize=8.6,
            fontweight="bold" if is_bold else "normal",
            color=C_NAVY if is_bold else C_INK,
            linespacing=1.12,
            arrowprops=dict(arrowstyle="-", color=C_NAVY if is_bold else "#9CA3AF",
                            lw=0.85 if is_bold else 0.70, shrinkA=1, shrinkB=5),
            zorder=7,
        )

    ax2.set_xlim(0.352, 0.775)
    ax2.set_xticks([0.40, 0.50, 0.60, 0.70])
    ax2.set_ylim(-10.0, 118.0)
    ax2.set_yticks([0, 25, 50, 75, 100])
    ax2.set_xlabel(r"GPT-5.6 Sol Observer AUROC (target $= 0.50$)", fontsize=9.8)
    ax2.set_ylabel(r"Document-C Field Recall (% $\uparrow$)", fontsize=10.0)
    fig.text(0.805, 0.044, r"(b) Open-Allowlist Privacy–Utility Frontier ($N=36$)",
             ha="center", va="top", fontsize=10.2, fontweight="bold", color=C_INK)

    fig.savefig(OUT_DIR / "fig4_oral_twoworld_3panel.pdf")
    fig.savefig(OUT_DIR / "fig4_oral_twoworld_3panel.png", dpi=300)
    plt.close(fig)
    print("Saved authentic journal-style Figure 4 (clean white canvas, legible print fonts).")


if __name__ == "__main__":
    main()
