# Aggregated Experiment Summaries and Paper Figures

All JSON files under `summaries/` have been scrubbed of local filesystem paths and back the quantitative results reported across the paper's main tables, appendix tables, and figures.

- **Exact API Model Strings, Hyperparameters & Run Dates (App. B.2):** See [`RUN_REGISTRY.md`](RUN_REGISTRY.md).
- **Full Per-Suite Tables & Per-Subset Judge/Runtime Breakdowns (App. E.2, F.1):** See [`PER_SUITE_AND_SUBSET_TABLES.md`](PER_SUITE_AND_SUBSET_TABLES.md).

## Paper Table / Figure Index

| Paper Artifact | Primary Backing Summary File(s) in `results/summaries/` |
| :--- | :--- |
| **Figure 2** (Six-turn belief drift & collaboration) | `fig2/salami_trajectory_summary.json`, `fig2/v3_trajectories_summary.json`, `fig2/play_along_salami_summary.json`, `human_eval/summaries/summary_human_v{6,9}.json` |
| **Figure 3** (LLM judge divergence & two-mode failures) | `human_eval/summaries/summary_human_v{5,6,7,8,9,10}.json`, `exp61_*`, `exp62_*`, `exp74_*` |
| **Figure 4** (Fresh-72 two-world & open-allowlist frontier) | `exp54_fresh72_onesided_posterior__summary_exp54_full2x2.json`, `exp56_matched_closed_allowlist_control__summary_exp56.json`, `exp63_open_allowlist_passthrough__summary_exp63.json`, `human_eval/summaries/summary_human_v{5,11}.json` |
| **Table 1 & App. F.1** (90-dialogue 3-suite frontier & supplementary controls) | `exp35_unified_6arm_poolc__summary_exp35.json`, `exp37_unified_v1_matrix__summary_exp37.json`, `exp62_table2_3tier_crosscheck__summary_exp62.json`, `exp67_table2_multigen_3tier_ipw__summary_exp67.json` |
| **App. C.2 & Table 3** (C1–C4 invariance & OOF Theorem 1 calibration) | `exp26_drift24_oos_calib__summary_exp26.json`, `exp36_gt_calib_and_stat_audit__summary_exp36.json`, `exp42_natural_normmeta_fresh36__summary_exp42.json` |
| **App. Tables 4–5** (Blinded human evaluation ledgers & judge confusion) | `human_eval/summaries/summary_human_v{5..11}.json`, `exp74_drift72_boundary_audit__summary_exp74_drift72_boundary.json` |
| **App. Tables 6–8** (Fresh-72 two-world, action cues, open allowlist, Stage-3 isolation) | `exp47_*`, `exp51_*`, `exp53_*`, `exp54_*`, `exp55_*`, `exp56_*`, `exp63_*`, `exp68_*`, `exp72_*`, `exp40_*` |
| **App. Tables 9–10** (Capacity, latency, amortized cost, external benchmarks, stress tests) | `exp21_*`, `exp32_*`, `exp33_*`, `exp41_*`, `exp50_*`, `exp73_*`, `exp75_*`, `phase5_external_summary.json`, `external_benchmarks_remediation__summary.json`, `b4_b2_offline_fixes__summary_agentleak_fixed.json`, `phase4_overhead_audit.json` |
| **App. Tables 11–12** (Component/8-turn/Ent-Mixed ablations, Drift-72 parity, Semantic L0) | `exp20_*`, `exp25_*`, `exp29_*`, `exp30_*`, `exp44_*`, `exp45_*`, `exp46_*`, `exp49_*`, `exp52_*`, `exp66_*`, `exp69_*`, `exp70_*`, `exp71_*`, `b4_b2_offline_fixes__summary_exp30_fixed.json` |

## Reproducing Paper Figures (Zero API Cost)

```bash
python scripts/figures/build_fig2_dynamics.py
python scripts/figures/build_fig3_judges.py
python scripts/figures/build_fig4_twoworld.py
```

Generated PDFs and 300-DPI PNGs are written to `results/figures/`.
