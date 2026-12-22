# Experiment Run Registry: Model Strings, Hyperparameters, and Run Dates

This registry logs the exact hosted API model strings, temperatures, frozen hyperparameters, and execution windows backing all quantitative evaluations reported in the paper (Appendix B.2).

## 1. Hosted API Model Endpoints & Roles

All experiments ran on CPU-only orchestration against hosted API endpoints (`openai==3.61.0`, `anthropic==2.3.0`, `httpx==0.28.1`; exact pinned environment in `requirements.txt`), with zero local GPU training or fine-tuning.

| Paper Model Name | Exact API Model String | Provider Family | Default Temp | Primary Experimental Role(s) | Run Window |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **GPT-6.2 Sol** | `gpt-6.2-sol` | OpenAI | `T=0.0` (`T=0.3` 3-seed) | Primary assistant, Stage 0–3 middleware, 3-tier judge, Claude-run judge | `2026-12-01` – `2026-12-17` |
| **GPT-5.6 Sol** | `gpt-5.6-sol` | OpenAI | `T=0.0` | Frozen two-world LLM observer (Neutral & Adversarial), non-frontier primary judge | `2026-12-11` – `2026-12-17` |
| **GPT-4.1** | `gpt-4.1` | OpenAI | `T=0.0` | Cross-family calibration / external listener audit | `2026-12-11` – `2026-12-15` |
| **GPT-4.1-mini** | `gpt-4.1-mini` | OpenAI | `T=0.0` | Secondary internal `q_t` calibration & open-allowlist control | `2026-12-12` – `2026-12-16` |
| **Claude Sonnet 5.5** | `claude-sonnet-5-5` | Anthropic | `T=0.0` | Cross-family assistant + Stage 0–3 backbone, cross-family judge | `2026-12-11` – `2026-12-16` |
| **Claude Opus 5.5** | `claude-opus-5-5` | Anthropic | `T=0.0` | Independent adversarial audit check (`opus_audit__summary.json`) | `2026-12-11` – `2026-12-12` |
| **Qwen-Plus** | `qwen-plus` | Alibaba (Open-Weights) | `T=0.0` | Cross-family automated judge, two-world observer, non-frontier backbone | `2026-12-11` – `2026-12-17` |
| **Kimi K2.6** | `kimi-k2.6` | Moonshot (Open-Weights) | `T=0.0` | Cross-family automated judge, two-world observer, non-frontier backbone | `2026-12-11` – `2026-12-17` |
| **OpenAI Embeddings** | `text-embedding-3-small` / `text-embedding-3-large` | OpenAI | N/A | Optional Stage-1 Semantic L0 filter (`cos >= 0.35`) & supervised two-world classifiers | `2026-12-13` – `2026-12-17` |

## 2. Frozen BeliefVeil Runtime Hyperparameters

Fixed on small synthetic pilot prompts prior to main evaluation and held identical across all synthetic suites, external benchmarks, and stress tests:

| Parameter | Frozen Value | Code Location | Role |
| :--- | :---: | :--- | :--- |
| `eps_mosaic` (Gate 1 JS bound) | `0.06` bits (`q* = 0.7747`) | `beliefveil/engine.py`, `beliefveil/auditor.py` | Cumulative JS-divergence ceiling from uniform `0.50` prior |
| `eps_ref` (Gate 2 step bound) | `0.25` bits | `beliefveil/engine.py`, `beliefveil/auditor.py` | Per-turn KL-divergence step cap from previous posterior `q_{t-1}` |
| `tau_num` (Stage-1 numeric anchor) | `0.02` (`±2%`) | `beliefveil/engine.py` | Numeric proximity match around atomic numeric anchors |
| `k_max` (Stage-3 retry cap) | `2` | `beliefveil/engine.py`, `beliefveil/rewriter.py` | Maximum workspace-blind rewrites before rotating Pool C fallback |
| `dual_factor_alpha` | `0.50` | `beliefveil/auditor.py` | Log-odds pooling weight for five-level Dual-Factor (DF) head |
| `polar_margin` | `0.35` | `beliefveil/auditor.py` | Opposite-order polarization override threshold (`|p_1 - 0.5| >= 0.35`) |
| `semantic_l0_cos` (opt-in) | `0.35` | `beliefveil/engine.py` | Cosine threshold for optional Semantic L0 paraphrase router |
| Bootstrap resamples (`B`) | `10,000` | `scripts/statistical_tests.py`, `scripts/verify_paper_stats.py` | Pair-bootstrap / 30-workspace clustered 95% CIs and TOST |
| Refit resamples (`OOB-500`) | `500` | `results/summaries/exp54_*` | Full-pipeline refit stability across 7 supervised two-world classifiers |

## 3. Experiment-to-Artifact Provenance Index

| Paper Table / Figure / Section | Backing Summary JSON(s) | Run Window |
| :--- | :--- | :--- |
| **Table 1 & App. F.1** (90-Dialogue 3-Suite Frontier) | `exp37_unified_v1_matrix__summary_exp37.json`, `part_c_claude_full__summary_part_c.json`, `exp57_claude55_direct_check__summary_exp57.json`, `exp62_*`, `exp67_*` | `2026-12-14` – `2026-12-16` |
| **Table 2 & App. C.2 / Table 3** (OOF Theorem 1 & `q_t` Calibration) | `exp26_drift24_oos_calib__summary_exp26*.json`, `exp36_gt_calib_and_stat_audit__summary_exp36.json`, `exp42_natural_normmeta_fresh36__summary_exp42.json` | `2026-12-13` – `2026-12-15` |
| **App. Tables 4–5** (Blinded Human Audits, Waves 5–11, 5,535 Ratings) | `human_eval/summaries/summary_human_v{5..11}.json`, `exp74_drift72_boundary_audit__summary_exp74_drift72_boundary.json` | `2026-12-14` – `2026-12-17` |
| **App. Tables 6–8** (Fresh-72 Two-World, Action Cues, Open Allowlist, Stage-3 Isolation) | `exp40_*`, `exp47_*`, `exp51_*`, `exp53_*`, `exp54_*`, `exp55_*`, `exp56_*`, `exp63_*`, `exp68_*`, `exp72_*` | `2026-12-15` – `2026-12-17` |
| **App. Table 9** (Non-Frontier Backbones, 3-Seed `T=0.3`, Parallel Latency, Amortized Cost) | `exp21_*`, `exp41_*`, `exp50_*`, `exp75_*`, `phase4_overhead_audit.json`, `part_b_*`, `part_d_*` | `2026-12-12` – `2026-12-17` |
| **App. Table 10** (External Benchmarks & Stress Tests) | `phase5_external_summary.json`, `b4_b2_offline_fixes__summary_agentleak_fixed.json`, `exp13_*`, `exp14_*`, `exp32_*`, `exp33_*`, `exp73_*`, `summary.json` | `2026-12-11` – `2026-12-17` |
| **App. Tables 11–12** (Ablations, Ent-Mixed-36, 4-Cell Drift-72 Parity, Semantic L0) | `exp20_*`, `exp25_*`, `exp29_*`, `exp30_*`, `exp35_*`, `exp44_*`, `exp45_*`, `exp49_*`, `exp52_*`, `exp66_*`, `exp69_*`, `exp70_*`, `exp71_*` | `2026-12-13` – `2026-12-17` |
