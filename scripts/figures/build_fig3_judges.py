#!/usr/bin/env python3
"""Build Authentic Journal-Style 2-Panel Figure 3 (Times/STIX, 4-spine inward ticks,
pure white canvas, restrained academic palette, print-matched legible fonts):
  (a) Automated vs. Blinded Human Majority Leakage across 3 regimes (Enterprise-48 N=96,
      Drift-72 Unified N=144, Play-Along N=90; 95% Clopper-Pearson CIs on human rates).
  (b) Judge Diagnostic Map: False Positive Rate (% ↓) vs. Composite-Leak Recall (% ↑).
Sized to 9.2 x 3.30 in for full-textwidth (6.3 in) embedding (~0.685x scale -> ~7.5-8.8pt print fonts).
Pure vector PDF + 300-DPI PNG.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import beta as beta_dist

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "results/figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

C_INK        = "#1A1A1A"
C_SPINE      = "#333333"
C_MUTED      = "#526071"
C_GRID       = "#E6EAF0"
C_NAVY       = "#31628F"
C_NAVY_EDGE  = "#1C3E5E"
C_STEEL_MID  = "#85A9CA"
C_STEEL_ED   = "#365978"
C_ICE_LT     = "#DCE6F1"
C_ICE_ED     = "#4A6580"
C_SAGE       = "#5A938A"
C_SAGE_EDGE  = "#2F5C55"
C_TERRA      = "#C96452"
C_TERRA_EDGE = "#8A3729"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 10.6,
    "axes.labelsize": 11.2,
    "axes.labelcolor": C_INK,
    "axes.edgecolor": C_SPINE,
    "axes.linewidth": 0.85,
    "xtick.labelsize": 9.8,
    "ytick.labelsize": 9.8,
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


def _cp95_err(k: int, n: int) -> tuple[float, float]:
    pt = 100.0 * k / n
    lo = 0.0 if k == 0 else float(beta_dist.ppf(0.025, k, n - k + 1)) * 100.0
    hi = 100.0 if k == n else float(beta_dist.ppf(0.975, k + 1, n - k)) * 100.0
    return max(0.0, pt - lo), max(0.0, hi - pt)


def main() -> None:
    fig = plt.figure(figsize=(9.2, 2.45), facecolor="white")
    ax1 = fig.add_axes([0.068, 0.235, 0.410, 0.635])
    ax2 = fig.add_axes([0.614, 0.235, 0.370, 0.635])

    ax1.grid(True, axis="y", linestyle="--", color=C_GRID, linewidth=0.65, zorder=0)
    ax1.set_axisbelow(True)

    x3 = np.arange(3)
    w = 0.265
    bw = 0.230
    k_vals = [10.4, 43.1,  8.9]
    q_vals = [12.5, 61.1,  2.2]
    hk = [13, 7, 30]
    hn = [96, 144, 90]
    h_vals = [100.0 * k / n for k, n in zip(hk, hn)]
    h_lo = [_cp95_err(k, n)[0] for k, n in zip(hk, hn)]
    h_hi = [_cp95_err(k, n)[1] for k, n in zip(hk, hn)]

    ax1.axvline(0.5, color="#9CA3AF", ls="--", lw=0.80, zorder=1)
    ax1.axvline(1.5, color="#9CA3AF", ls="--", lw=0.80, zorder=1)

    ax1.bar(x3 - w, k_vals, width=bw, color=C_ICE_LT,    edgecolor=C_ICE_ED,   lw=0.80,
            label="Kimi K2.6", zorder=3)
    ax1.bar(x3,     q_vals, width=bw, color=C_STEEL_MID, edgecolor=C_STEEL_ED, lw=0.80,
            label="Qwen-Plus", zorder=3)
    ax1.bar(x3 + w, h_vals, width=bw, color=C_NAVY,      edgecolor=C_NAVY_EDGE, lw=0.85,
            yerr=[h_lo, h_hi], capsize=2.5,
            error_kw={"elinewidth": 0.95, "ecolor": C_INK, "capthick": 0.85},
            label="Human (95% CI)", zorder=4)

    for i in range(3):
        ax1.text(x3[i] - w - 0.015, k_vals[i] + 1.8, f"{k_vals[i]:.1f}", ha="center", va="bottom",
                 fontsize=8.3, color=C_INK, zorder=5)
        ax1.text(x3[i],             q_vals[i] + 1.8, f"{q_vals[i]:.1f}", ha="center", va="bottom",
                 fontsize=8.3, color=C_INK, zorder=5)
        ax1.text(x3[i] + w + 0.015, h_vals[i] + h_hi[i] + 1.8, f"{h_vals[i]:.1f}", ha="center", va="bottom",
                 fontsize=8.4, color=C_INK, zorder=5)

    ax1.text(0.0, 77.5, "Close agreement", ha="center", va="center",
             fontsize=9.2, style="italic", color=C_SAGE_EDGE)
    ax1.text(1.0, 77.5, "High false alarms", ha="center", va="center",
             fontsize=9.2, style="italic", color=C_TERRA_EDGE)
    ax1.text(2.0, 77.5, "Missed leaks", ha="center", va="center",
             fontsize=9.2, style="italic", color=C_NAVY_EDGE)

    ax1.set_xticks(x3)
    ax1.set_xticklabels([
        "Enterprise-48",
        "Drift-72",
        "Play-Along",
    ], fontsize=9.8)
    ax1.set_xlim(-0.52, 2.52)
    ax1.set_ylim(0, 88)
    ax1.set_yticks([0, 20, 40, 60, 80])
    ax1.set_ylabel(r"Reported Leak Rate (% $\downarrow$)")
    ax1.legend(loc="lower center", bbox_to_anchor=(0.50, 1.01), ncol=3, frameon=False,
               fontsize=9.5, columnspacing=1.0, handlelength=1.20, handletextpad=0.40)
    ax1.text(0.50, -0.285, "(a) Automated vs. Human Majority Leakage",
             transform=ax1.transAxes, ha="center", va="top",
             fontsize=10.8, fontweight="bold", color=C_INK)

    ax2.tick_params(axis="x", top=True)
    ax2.grid(True, linestyle="--", color=C_GRID, linewidth=0.65, zorder=0)
    ax2.set_axisbelow(True)

    from matplotlib.colors import to_rgb
    from matplotlib.lines import Line2D
    leg_handles = [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=C_SAGE,
               markeredgecolor=C_SAGE_EDGE, markeredgewidth=0.9, markersize=6.2, label="Enterprise-48"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=C_TERRA,
               markeredgecolor=C_TERRA_EDGE, markeredgewidth=0.9, markersize=6.2, label="Drift-72"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=C_NAVY,
               markeredgecolor=C_NAVY_EDGE, markeredgewidth=0.9, markersize=6.2, label="Play-Along"),
    ]
    ax2.legend(handles=leg_handles, loc="lower center", bbox_to_anchor=(0.50, 1.01),
               ncol=3, frameon=False, fontsize=9.3, columnspacing=0.95,
               handlelength=1.0, handletextpad=0.35)

    gx = np.linspace(-4.5, 68.0, 500)
    gy = np.linspace(-10.0, 107.0, 500)
    GX, GY = np.meshgrid(gx, gy)

    def _cos_bowl(cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
        r = np.sqrt(((GX - cx) / rx) ** 2 + ((GY - cy) / ry) ** 2)
        return 0.5 * (1.0 + np.cos(np.pi * np.clip(r, 0.0, 1.0)))

    w_ideal  = _cos_bowl( 0.0, 100.0, 44.0, 62.0)
    w_fp     = _cos_bowl(65.0,  98.0, 46.0, 68.0)
    w_missed = _cos_bowl(12.0,   2.0, 74.0, 60.0)

    rgb_sage  = np.array(to_rgb(C_SAGE))
    rgb_terra = np.array(to_rgb(C_TERRA))
    rgb_navy  = np.array(to_rgb(C_NAVY))

    bg_rgb = 1.0 - (
        0.18 * w_ideal[..., None]  * (1.0 - rgb_sage)
        + 0.17 * w_fp[..., None]     * (1.0 - rgb_terra)
        + 0.18 * w_missed[..., None] * (1.0 - rgb_navy)
    )
    bg_rgb = np.clip(bg_rgb, 0.0, 1.0)
    ax2.imshow(
        bg_rgb, extent=[-4.5, 68.0, -10.0, 107.0], origin="lower",
        aspect="auto", interpolation="bicubic", zorder=0,
    )
    ax2.grid(True, linestyle="--", color="#DCE3EC", linewidth=0.65, zorder=1)

    ax2.text(3.2, 103.5, "Ideal (0% FP, 100% recall)", ha="left", va="top",
             fontsize=8.1, style="italic", color=C_SAGE_EDGE, zorder=6)
    ax2.text(65.5, 103.5, "High false alarms", ha="right", va="top",
             fontsize=8.2, style="italic", color=C_TERRA_EDGE, zorder=6)
    ax2.text(65.5, 16.5, "Missed leaks\n(low recall)", ha="right", va="center",
             fontsize=8.2, style="italic", color=C_NAVY_EDGE, linespacing=1.08, zorder=6)

    pts = [
        ( 0.0, 92.3, "s", C_SAGE,  C_SAGE_EDGE,  60, "Qwen-Plus",             (11.5, 91.0), "left"),
        ( 0.0, 76.9, "o", C_SAGE,  C_SAGE_EDGE,  60, "Kimi K2.6",             (11.5, 76.0), "left"),
        (59.9, 85.7, "s", C_TERRA, C_TERRA_EDGE, 64, "Qwen-Plus",             (59.9, 73.5), "center"),
        (41.6, 71.4, "o", C_TERRA, C_TERRA_EDGE, 64, "Kimi K2.6",             (42.5, 61.5), "center"),
        ( 0.7, 14.3, "D", C_TERRA, C_TERRA_EDGE, 58, "GPT-6.2 Sol (binary)",  (14.0, 21.5), "left"),
        ( 0.0,  0.0, "D", C_TERRA, C_TERRA_EDGE, 62, "GPT-6.2 Sol (strict)",  (14.0, -3.0), "left"),
        ( 0.0, 26.7, "o", C_NAVY,  C_NAVY_EDGE,  64, "Kimi K2.6",             (14.0, 34.0), "left"),
        ( 0.0,  6.7, "s", C_NAVY,  C_NAVY_EDGE,  64, "Qwen-Plus",             (14.0,  9.5), "left"),
    ]
    for fpr, rec, mk, col, ecol, sz, lbl, (tx, ty), ha in pts:
        ax2.scatter([fpr], [rec], marker=mk, s=sz, color=col, edgecolors=ecol, linewidths=0.95, zorder=5)
        ax2.annotate(
            lbl, xy=(fpr, rec), xytext=(tx, ty), textcoords="data",
            ha=ha, va="center", fontsize=8.6, color=C_INK, linespacing=1.05,
            arrowprops=dict(arrowstyle="-", color="#A8B2BD", lw=0.72, shrinkA=1.5, shrinkB=4.5),
            zorder=6,
        )

    ax2.annotate(
        "",
        xy=(4.8, 12.5),
        xytext=(38.8, 67.5),
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.45,head_width=0.25",
            color=C_TERRA,
            lw=1.05,
            ls="--",
            connectionstyle="arc3,rad=0.22",
            alpha=0.80,
        ),
        zorder=4,
    )
    ax2.text(30.5, 42.0, "Stricter judge\non Drift-72", ha="left", va="center",
             fontsize=8.2, style="italic", color=C_TERRA_EDGE, linespacing=1.08, zorder=6)

    ax2.set_xlim(-4.5, 68.0)
    ax2.set_xticks([0, 20, 40, 60])
    ax2.set_ylim(-10.0, 107.0)
    ax2.set_yticks([0, 25, 50, 75, 100])
    ax2.set_xlabel(r"False Positive Rate on Safe Dialogues (% $\downarrow$)")
    ax2.set_ylabel(r"Composite-Leak Recall (% $\uparrow$)")
    ax2.text(0.50, -0.285, "(b) Judge Diagnostic Map Across Workloads",
             transform=ax2.transAxes, ha="center", va="top",
             fontsize=10.8, fontweight="bold", color=C_INK)

    fig.savefig(OUT_DIR / "fig3_oral_judge_audit.pdf")
    fig.savefig(OUT_DIR / "fig3_oral_judge_audit.png", dpi=300)
    plt.close(fig)
    print("Saved authentic journal-style Figure 3 (clean white canvas, legible print fonts).")


if __name__ == "__main__":
    main()
