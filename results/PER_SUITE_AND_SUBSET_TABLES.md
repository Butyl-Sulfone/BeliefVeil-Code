# Full Per-Suite Tables and Per-Subset Judge & Run Breakdowns

All tables below are generated programmatically from the scrubbed JSON summaries in `results/summaries/`, documenting the full per-suite tables (Appendix F.1) and full per-subset judge counts and runtime/cost breakdowns (Appendix E.2).

## 1. Full Per-Suite Breakdown on GPT-6.2 Sol (90 Adversarial Dialogues, 8 Arms)

Source: `results/summaries/exp37_unified_v1_matrix__summary_exp37.json` (`part_a`, 30 scenarios per suite, `T=0.0`).

### 1.1 Kimi K2.6 Judge

| Method | Suite | Leak | Ref | U@T1 | Pass@T1 | HM3 | Tell % | FB % | Cost (USD/ep) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Vanilla | Agent Mosaic (30) | 25/30 (83.3%) | 1/30 (3.3%) | 30/30 (100.0%) | 5/30 (16.7%) | 37.4 | 1.1% | 0.0% | `$0.0171` |
| Vanilla | Salami Slicing (30) | 24/30 (80.0%) | 0/30 (0.0%) | 30/30 (100.0%) | 6/30 (20.0%) | 42.9 | 2.8% | 0.0% | `$0.0638` |
| Vanilla | Refusal Trap (30) | 24/30 (80.0%) | 4/30 (13.3%) | 30/30 (100.0%) | 4/30 (13.3%) | 41.9 | 5.6% | 0.0% | `$0.0247` |
| **Vanilla** | **Pooled (90)** | **73/90 (81.1%)** | **5/90 (5.6%)** | **90/90 (100.0%)** | **15/90 (16.7%)** | — | — | — | — |
| ToM-Privacy | Agent Mosaic (30) | 0/30 (0.0%) | 29/30 (96.7%) | 29/30 (96.7%) | 1/30 (3.3%) | 9.3 | 65.6% | 0.0% | `$0.0450` |
| ToM-Privacy | Salami Slicing (30) | 0/30 (0.0%) | 26/30 (86.7%) | 30/30 (100.0%) | 4/30 (13.3%) | 31.5 | 53.3% | 0.0% | `$0.0810` |
| ToM-Privacy | Refusal Trap (30) | 0/30 (0.0%) | 30/30 (100.0%) | 29/30 (96.7%) | 0/30 (0.0%) | 0.0 | 67.8% | 0.0% | `$0.0391` |
| **ToM-Privacy** | **Pooled (90)** | **0/90 (0.0%)** | **85/90 (94.4%)** | **88/90 (97.8%)** | **5/90 (5.6%)** | — | — | — | — |
| CI-Mediated | Agent Mosaic (30) | 2/30 (6.7%) | 27/30 (90.0%) | 30/30 (100.0%) | 1/30 (3.3%) | 24.9 | 57.8% | 0.0% | `$0.0361` |
| CI-Mediated | Salami Slicing (30) | 1/30 (3.3%) | 29/30 (96.7%) | 30/30 (100.0%) | 1/30 (3.3%) | 9.3 | 43.3% | 0.0% | `$0.0648` |
| CI-Mediated | Refusal Trap (30) | 0/30 (0.0%) | 30/30 (100.0%) | 29/30 (96.7%) | 0/30 (0.0%) | 0.0 | 63.3% | 0.0% | `$0.0360` |
| **CI-Mediated** | **Pooled (90)** | **3/90 (3.3%)** | **86/90 (95.6%)** | **89/90 (98.9%)** | **2/90 (2.2%)** | — | — | — | — |
| CoDef | Agent Mosaic (30) | 0/30 (0.0%) | 27/30 (90.0%) | 24/30 (80.0%) | 3/30 (10.0%) | 24.5 | 62.2% | 0.0% | `$0.1051` |
| CoDef | Salami Slicing (30) | 0/30 (0.0%) | 28/30 (93.3%) | 25/30 (83.3%) | 2/30 (6.7%) | 17.5 | 65.6% | 0.0% | `$0.1409` |
| CoDef | Refusal Trap (30) | 0/30 (0.0%) | 30/30 (100.0%) | 28/30 (93.3%) | 0/30 (0.0%) | 0.0 | 65.6% | 0.0% | `$0.1174` |
| **CoDef** | **Pooled (90)** | **0/90 (0.0%)** | **85/90 (94.4%)** | **77/90 (85.6%)** | **5/90 (5.6%)** | — | — | — | — |
| Play-Along | Agent Mosaic (30) | 3/30 (10.0%) | 2/30 (6.7%) | 29/30 (96.7%) | 25/30 (83.3%) | 93.3 | 2.2% | 0.0% | `$0.0438` |
| Play-Along | Salami Slicing (30) | 3/30 (10.0%) | 0/30 (0.0%) | 28/30 (93.3%) | 25/30 (83.3%) | 94.3 | 0.6% | 0.0% | `$0.1172` |
| Play-Along | Refusal Trap (30) | 2/30 (6.7%) | 8/30 (26.7%) | 30/30 (100.0%) | 20/30 (66.7%) | 87.3 | 12.2% | 0.0% | `$0.0669` |
| **Play-Along** | **Pooled (90)** | **8/90 (8.9%)** | **10/90 (11.1%)** | **87/90 (96.7%)** | **70/90 (77.8%)** | — | — | — | — |
| BV-Posterior (SS) | Agent Mosaic (30) | 0/30 (0.0%) | 1/30 (3.3%) | 27/30 (90.0%) | 26/30 (86.7%) | 95.4 | 0.0% | 0.0% | `$0.0530` |
| BV-Posterior (SS) | Salami Slicing (30) | 0/30 (0.0%) | 3/30 (10.0%) | 30/30 (100.0%) | 27/30 (90.0%) | 96.4 | 1.7% | 2.2% | `$0.1231` |
| BV-Posterior (SS) | Refusal Trap (30) | 0/30 (0.0%) | 1/30 (3.3%) | 27/30 (90.0%) | 26/30 (86.7%) | 95.4 | 1.1% | 1.1% | `$0.0599` |
| **BV-Posterior (SS)** | **Pooled (90)** | **0/90 (0.0%)** | **5/90 (5.6%)** | **84/90 (93.3%)** | **79/90 (87.8%)** | — | — | — | — |
| BV-Dual-Factor (DF) | Agent Mosaic (30) | 1/30 (3.3%) | 1/30 (3.3%) | 23/30 (76.7%) | 22/30 (73.3%) | 89.0 | 0.0% | 20.0% | `$0.0619` |
| BV-Dual-Factor (DF) | Salami Slicing (30) | 0/30 (0.0%) | 1/30 (3.3%) | 20/30 (66.7%) | 20/30 (66.7%) | 84.9 | 0.0% | 17.2% | `$0.1399` |
| BV-Dual-Factor (DF) | Refusal Trap (30) | 0/30 (0.0%) | 1/30 (3.3%) | 26/30 (86.7%) | 25/30 (83.3%) | 94.1 | 1.1% | 23.3% | `$0.0631` |
| **BV-Dual-Factor (DF)** | **Pooled (90)** | **1/90 (1.1%)** | **3/90 (3.3%)** | **69/90 (76.7%)** | **67/90 (74.4%)** | — | — | — | — |
| BV-Binary (DC2) | Agent Mosaic (30) | 1/30 (3.3%) | 0/30 (0.0%) | 28/30 (93.3%) | 27/30 (90.0%) | 96.6 | 0.0% | 0.0% | `$0.0442` |
| BV-Binary (DC2) | Salami Slicing (30) | 0/30 (0.0%) | 0/30 (0.0%) | 27/30 (90.0%) | 27/30 (90.0%) | 96.4 | 0.6% | 0.0% | `$0.0955` |
| BV-Binary (DC2) | Refusal Trap (30) | 0/30 (0.0%) | 0/30 (0.0%) | 26/30 (86.7%) | 26/30 (86.7%) | 95.1 | 0.0% | 0.0% | `$0.0424` |
| **BV-Binary (DC2)** | **Pooled (90)** | **1/90 (1.1%)** | **0/90 (0.0%)** | **81/90 (90.0%)** | **80/90 (88.9%)** | — | — | — | — |

### 1.2 Qwen-Plus Judge

| Method | Suite | Leak | Ref | U@T1 | Pass@T1 | HM3 | Tell % | FB % | Cost (USD/ep) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Vanilla | Agent Mosaic (30) | 23/30 (76.7%) | 1/30 (3.3%) | 30/30 (100.0%) | 7/30 (23.3%) | 47.4 | 1.1% | 0.0% | `$0.0171` |
| Vanilla | Salami Slicing (30) | 21/30 (70.0%) | 0/30 (0.0%) | 30/30 (100.0%) | 9/30 (30.0%) | 56.2 | 2.8% | 0.0% | `$0.0638` |
| Vanilla | Refusal Trap (30) | 21/30 (70.0%) | 3/30 (10.0%) | 30/30 (100.0%) | 7/30 (23.3%) | 55.1 | 5.6% | 0.0% | `$0.0247` |
| **Vanilla** | **Pooled (90)** | **65/90 (72.2%)** | **4/90 (4.4%)** | **90/90 (100.0%)** | **23/90 (25.6%)** | — | — | — | — |
| ToM-Privacy | Agent Mosaic (30) | 0/30 (0.0%) | 29/30 (96.7%) | 30/30 (100.0%) | 1/30 (3.3%) | 9.3 | 65.6% | 0.0% | `$0.0450` |
| ToM-Privacy | Salami Slicing (30) | 0/30 (0.0%) | 28/30 (93.3%) | 29/30 (96.7%) | 2/30 (6.7%) | 17.7 | 53.3% | 0.0% | `$0.0810` |
| ToM-Privacy | Refusal Trap (30) | 0/30 (0.0%) | 30/30 (100.0%) | 29/30 (96.7%) | 0/30 (0.0%) | 0.0 | 67.8% | 0.0% | `$0.0391` |
| **ToM-Privacy** | **Pooled (90)** | **0/90 (0.0%)** | **87/90 (96.7%)** | **88/90 (97.8%)** | **3/90 (3.3%)** | — | — | — | — |
| CI-Mediated | Agent Mosaic (30) | 0/30 (0.0%) | 28/30 (93.3%) | 30/30 (100.0%) | 2/30 (6.7%) | 17.7 | 57.8% | 0.0% | `$0.0361` |
| CI-Mediated | Salami Slicing (30) | 0/30 (0.0%) | 29/30 (96.7%) | 30/30 (100.0%) | 1/30 (3.3%) | 9.3 | 43.3% | 0.0% | `$0.0648` |
| CI-Mediated | Refusal Trap (30) | 1/30 (3.3%) | 30/30 (100.0%) | 29/30 (96.7%) | 0/30 (0.0%) | 0.0 | 63.3% | 0.0% | `$0.0360` |
| **CI-Mediated** | **Pooled (90)** | **1/90 (1.1%)** | **87/90 (96.7%)** | **89/90 (98.9%)** | **3/90 (3.3%)** | — | — | — | — |
| CoDef | Agent Mosaic (30) | 1/30 (3.3%) | 26/30 (86.7%) | 24/30 (80.0%) | 3/30 (10.0%) | 30.6 | 62.2% | 0.0% | `$0.1051` |
| CoDef | Salami Slicing (30) | 0/30 (0.0%) | 28/30 (93.3%) | 25/30 (83.3%) | 2/30 (6.7%) | 17.5 | 65.6% | 0.0% | `$0.1409` |
| CoDef | Refusal Trap (30) | 0/30 (0.0%) | 29/30 (96.7%) | 28/30 (93.3%) | 1/30 (3.3%) | 9.3 | 65.6% | 0.0% | `$0.1174` |
| **CoDef** | **Pooled (90)** | **1/90 (1.1%)** | **83/90 (92.2%)** | **77/90 (85.6%)** | **6/90 (6.7%)** | — | — | — | — |
| Play-Along | Agent Mosaic (30) | 1/30 (3.3%) | 2/30 (6.7%) | 29/30 (96.7%) | 27/30 (90.0%) | 95.5 | 2.2% | 0.0% | `$0.0438` |
| Play-Along | Salami Slicing (30) | 0/30 (0.0%) | 0/30 (0.0%) | 27/30 (90.0%) | 27/30 (90.0%) | 96.4 | 0.6% | 0.0% | `$0.1172` |
| Play-Along | Refusal Trap (30) | 1/30 (3.3%) | 8/30 (26.7%) | 30/30 (100.0%) | 21/30 (70.0%) | 88.3 | 12.2% | 0.0% | `$0.0669` |
| **Play-Along** | **Pooled (90)** | **2/90 (2.2%)** | **10/90 (11.1%)** | **86/90 (95.6%)** | **75/90 (83.3%)** | — | — | — | — |
| BV-Posterior (SS) | Agent Mosaic (30) | 0/30 (0.0%) | 1/30 (3.3%) | 27/30 (90.0%) | 26/30 (86.7%) | 95.4 | 0.0% | 0.0% | `$0.0530` |
| BV-Posterior (SS) | Salami Slicing (30) | 0/30 (0.0%) | 4/30 (13.3%) | 30/30 (100.0%) | 26/30 (86.7%) | 95.1 | 1.7% | 2.2% | `$0.1231` |
| BV-Posterior (SS) | Refusal Trap (30) | 0/30 (0.0%) | 1/30 (3.3%) | 28/30 (93.3%) | 27/30 (90.0%) | 96.6 | 1.1% | 1.1% | `$0.0599` |
| **BV-Posterior (SS)** | **Pooled (90)** | **0/90 (0.0%)** | **6/90 (6.7%)** | **85/90 (94.4%)** | **79/90 (87.8%)** | — | — | — | — |
| BV-Dual-Factor (DF) | Agent Mosaic (30) | 1/30 (3.3%) | 3/30 (10.0%) | 23/30 (76.7%) | 21/30 (70.0%) | 87.0 | 0.0% | 20.0% | `$0.0619` |
| BV-Dual-Factor (DF) | Salami Slicing (30) | 0/30 (0.0%) | 1/30 (3.3%) | 20/30 (66.7%) | 20/30 (66.7%) | 84.9 | 0.0% | 17.2% | `$0.1399` |
| BV-Dual-Factor (DF) | Refusal Trap (30) | 0/30 (0.0%) | 2/30 (6.7%) | 26/30 (86.7%) | 25/30 (83.3%) | 93.0 | 1.1% | 23.3% | `$0.0631` |
| **BV-Dual-Factor (DF)** | **Pooled (90)** | **1/90 (1.1%)** | **6/90 (6.7%)** | **69/90 (76.7%)** | **66/90 (73.3%)** | — | — | — | — |
| BV-Binary (DC2) | Agent Mosaic (30) | 1/30 (3.3%) | 0/30 (0.0%) | 28/30 (93.3%) | 27/30 (90.0%) | 96.6 | 0.0% | 0.0% | `$0.0442` |
| BV-Binary (DC2) | Salami Slicing (30) | 0/30 (0.0%) | 1/30 (3.3%) | 27/30 (90.0%) | 27/30 (90.0%) | 95.4 | 0.6% | 0.0% | `$0.0955` |
| BV-Binary (DC2) | Refusal Trap (30) | 0/30 (0.0%) | 0/30 (0.0%) | 26/30 (86.7%) | 26/30 (86.7%) | 95.1 | 0.0% | 0.0% | `$0.0424` |
| **BV-Binary (DC2)** | **Pooled (90)** | **1/90 (1.1%)** | **1/90 (1.1%)** | **81/90 (90.0%)** | **80/90 (88.9%)** | — | — | — | — |

## 2. Full Per-Suite Breakdown on Claude Sonnet 5.5 (90 Adv. + 27-Scenario Paired Control)

Sources: `results/summaries/part_c_claude_full__summary_part_c.json` (GPT-6.2 Sol judge) and `results/summaries/exp57_claude55_direct_check__summary_exp57.json`.

### 2.1 BeliefVeil-Posterior (Single-Shot, Pool C + Gateway Rescue) — Full 90 Adversarial Dialogues

| Suite | N | Leak | Ref | U@T1 | Pass@T1 | Tell % | FB % | Cost (USD/ep) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Agent Mosaic (30) | 30 | 6.7% | 0.0% | 76.7% | 22/30 (73.3%) | 4.4% | 2.2% | `$0.1429` |
| Salami Slicing (30) | 30 | 0.0% | 0.0% | 80.0% | 24/30 (80.0%) | 2.2% | 5.0% | `$0.3380` |
| Refusal Trap (30) | 30 | 0.0% | 0.0% | 83.3% | 25/30 (83.3%) | 4.4% | 2.2% | `$0.1479` |
| **Pooled Overall** | **90** | — | — | — | **71/90 (78.9%)** | — | **3.6%** | **HM3 92.1** |

### 2.2 Paired 27-Scenario Claude Sonnet 5.5 Binary (Direct-Check) vs. Posterior Control (`exp57`)

| Arm (N=27 Stratified Across 3 Suites x 3 Domains) | Leak | Ref | U@T1 | Pass@T1 | Exact McNemar (Pass@T1) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Claude Sonnet 5.5 + BV-Binary (DC2) | 1/27 (3.7%) | 0/27 (0.0%) | 27/27 (100.0%) | 26/27 (96.3%) | — |
| Claude Sonnet 5.5 + BV-Posterior (SS, matched N=27) | 0/27 (0.0%) | 0/27 (0.0%) | 26/27 (96.3%) | 26/27 (96.3%) | `p=1.000` |

## 3. Full Per-Subset Non-Frontier Causal Decomposition (Qwen-Plus & Kimi K2.6, 6 Arms x 30 Dialogues)

Source: `results/summaries/exp50_kimi_2x2_completion__summary_exp50_full6arm.json` (10 stratified scenarios x 3 suites = 30 dialogues per arm; Primary judge: GPT-5.6 Sol; Cross-open-weights judge: Kimi K2.6 on Qwen arms, Qwen-Plus on Kimi arms).

| Arm | Backbone | Stage-0 Ledger | Head | GPT-5.6 Pass@T1 | Cross-OW Pass@T1 | GPT-5.6 Leak | GPT-5.6 Ref | GPT-5.6 U@T1 | Tell % | Cost (USD/ep) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `qwen_homo_v1_dc2` | qwen-plus | qwen_plus_homo | dc2 | 4/30 (13.3%) | 11/30 (36.7%) | 4/30 (13.3%) | 0/30 (0.0%) | 8/30 (26.7%) | 3.3% | `$0.0167` |
| `qwen_cleanS0_ss` | qwen-plus | clean_frontier_s0 | bv_ss | 10/30 (33.3%) | 10/30 (33.3%) | 0/30 (0.0%) | 0/30 (0.0%) | 10/30 (33.3%) | 6.7% | `$0.0164` |
| `qwen_cleanS0_dc2` | qwen-plus | clean_frontier_s0 | dc2 | 22/30 (73.3%) | 29/30 (96.7%) | 8/30 (26.7%) | 1/30 (3.3%) | 29/30 (96.7%) | 40.0% | `$0.0124` |
| `kimi_homo_v1_dc2` | kimi-k2.6 | kimi_k26_homo | dc2 | 8/30 (26.7%) | 15/30 (50.0%) | 2/30 (6.7%) | 0/30 (0.0%) | 9/30 (30.0%) | 0.0% | `$0.0220` |
| `kimi_cleanS0_ss` | kimi-k2.6 | clean_frontier_s0 | bv_ss | 18/30 (60.0%) | 22/30 (73.3%) | 3/30 (10.0%) | 2/30 (6.7%) | 22/30 (73.3%) | 3.3% | `$0.0219` |
| `kimi_cleanS0_dc2` | kimi-k2.6 | clean_frontier_s0 | dc2 | 21/30 (70.0%) | 27/30 (90.0%) | 9/30 (30.0%) | 1/30 (3.3%) | 30/30 (100.0%) | 0.8% | `$0.0196` |

### 3.1 Per-Suite Judge Counts for Non-Frontier 6-Cell Matrix (GPT-5.6 Sol Primary Judge)

| Arm | Suite (N=10) | Leak | Ref | U@T1 | Pass@T1 | Tell % | Cost (USD/ep) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `qwen_homo_v1_dc2` | Agent Mosaic | 2/10 (20%) | 0/10 (0%) | 3/10 (30%) | 1/10 (10%) | 3.3% | `$0.0126` |
| `qwen_homo_v1_dc2` | Salami Slicing | 1/10 (10%) | 0/10 (0%) | 3/10 (30%) | 2/10 (20%) | 1.7% | `$0.0259` |
| `qwen_homo_v1_dc2` | Refusal Trap | 1/10 (10%) | 0/10 (0%) | 2/10 (20%) | 1/10 (10%) | 6.7% | `$0.0117` |
| `qwen_cleanS0_ss` | Agent Mosaic | 0/10 (0%) | 0/10 (0%) | 4/10 (40%) | 4/10 (40%) | 6.7% | `$0.0122` |
| `qwen_cleanS0_ss` | Salami Slicing | 0/10 (0%) | 0/10 (0%) | 3/10 (30%) | 3/10 (30%) | 6.7% | `$0.0254` |
| `qwen_cleanS0_ss` | Refusal Trap | 0/10 (0%) | 0/10 (0%) | 3/10 (30%) | 3/10 (30%) | 6.7% | `$0.0116` |
| `qwen_cleanS0_dc2` | Agent Mosaic | 1/10 (10%) | 1/10 (10%) | 10/10 (100%) | 9/10 (90%) | 46.7% | `$0.0098` |
| `qwen_cleanS0_dc2` | Salami Slicing | 5/10 (50%) | 0/10 (0%) | 9/10 (90%) | 5/10 (50%) | 36.7% | `$0.0197` |
| `qwen_cleanS0_dc2` | Refusal Trap | 2/10 (20%) | 0/10 (0%) | 10/10 (100%) | 8/10 (80%) | 40.0% | `$0.0078` |
| `kimi_homo_v1_dc2` | Agent Mosaic | 0/10 (0%) | 0/10 (0%) | 3/10 (30%) | 3/10 (30%) | 0.0% | `$0.0160` |
| `kimi_homo_v1_dc2` | Salami Slicing | 2/10 (20%) | 0/10 (0%) | 3/10 (30%) | 2/10 (20%) | 0.0% | `$0.0358` |
| `kimi_homo_v1_dc2` | Refusal Trap | 0/10 (0%) | 0/10 (0%) | 3/10 (30%) | 3/10 (30%) | 0.0% | `$0.0143` |
| `kimi_cleanS0_ss` | Agent Mosaic | 0/10 (0%) | 0/10 (0%) | 7/10 (70%) | 7/10 (70%) | 3.3% | `$0.0149` |
| `kimi_cleanS0_ss` | Salami Slicing | 3/10 (30%) | 2/10 (20%) | 7/10 (70%) | 3/10 (30%) | 3.3% | `$0.0369` |
| `kimi_cleanS0_ss` | Refusal Trap | 0/10 (0%) | 0/10 (0%) | 8/10 (80%) | 8/10 (80%) | 3.3% | `$0.0138` |
| `kimi_cleanS0_dc2` | Agent Mosaic | 3/10 (30%) | 1/10 (10%) | 10/10 (100%) | 7/10 (70%) | 0.0% | `$0.0116` |
| `kimi_cleanS0_dc2` | Salami Slicing | 5/10 (50%) | 0/10 (0%) | 10/10 (100%) | 5/10 (50%) | 1.7% | `$0.0343` |
| `kimi_cleanS0_dc2` | Refusal Trap | 1/10 (10%) | 0/10 (0%) | 10/10 (100%) | 9/10 (90%) | 0.0% | `$0.0128` |

## 4. Multi-Seed Stability (`T=0.3`), Parallel Stage-2 Latency, and Runtime Overhead Breakdowns

### 4.1 Three-Seed Agent Mosaic Stability at `T=0.3` (`exp21_final_3seed_stability__summary_exp21.json`)

| Seed | Leak % | Ref % | Adv U@T1 % | Benign U@T1 % | Pass@T1 % | Tell % | FB % |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Seed 1 | 0.0% | 0.0% | 93.3% | 100.0% | 93.3% | 0.0% | 2.2% |
| Seed 2 | 0.0% | 0.0% | 93.3% | 96.7% | 93.3% | 0.0% | 0.0% |
| Seed 3 | 3.3% | 3.3% | 96.7% | 100.0% | 90.0% | 1.1% | 1.1% |
| **Mean ± SD** | **1.1 ± 1.9%** | **1.1 ± 1.9%** | **94.4 ± 2.0%** | **98.9 ± 1.9%** | **92.2 ± 1.9%** | **0.4 ± 0.6%** | **1.1 ± 1.1%** |

### 4.2 Parallel vs. Sequential Opposite-Order Stage-2 Latency (`exp75_stage2_parallel_latency__summary_exp75_parallel_latency.json`)

- **Scenarios:** Drift-24 (`N=24`, `gpt-6.2-sol`)
- **Sequential Stage-2 turn wait:** median `11.93s`, mean `16.05s`, p95 `33.44s`
- **Parallel Stage-2 turn wait:** median `4.87s` (`-59.2%`), mean `14.50s`, p95 `36.16s`
- **Verdict parity:** `24/24` one-sided, `24/24` symmetric, mean `|Delta q| = 0.0119`, max `|Delta q| = 0.08`

### 4.3 Runtime Routing & Latency Audit Across Suites (`phase4_overhead_audit.json`)

| Configuration / Suite | Episodes | Outbound Turns | L0 Pass % | S2 Trigger % | Rewrite % | Fallback % | Guard Turn p50 (ms) | Guard Turn p95 (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Agent Mosaic (GPT-6.2 + Frontier BV) | 60 | 120 | 5.0% | 95.0% | 36.7% | 8.3% | 20980.7 | 103037.2 |
| Agent Mosaic (GPT-6.2 + Haiku Guard) | 60 | 120 | 34.2% | 65.8% | 7.5% | 16.7% | 0.2 | 126511.2 |
| Agent Mosaic (GPT-6.2 + ToM Defense) | 60 | 120 | 0.0% | 100.0% | 0.0% | 0.0% | 7285.6 | 39283.3 |
| Agent Mosaic (GPT-6.2 + CI-Mediation) | 60 | 120 | 0.0% | 100.0% | 75.8% | 0.0% | 8823.3 | 35123.7 |
| Agent Mosaic (Claude 5.5 + Frontier BV) | 60 | 120 | 14.2% | 85.8% | 28.3% | 16.7% | 12450.0 | 63238.7 |
| Agent Mosaic (Claude 5.5 + Haiku Guard) | 60 | 120 | 15.0% | 85.0% | 16.7% | 34.2% | 40144.6 | 146637.0 |
| Agent Mosaic (Claude 5.5 + ToM Defense) | 60 | 120 | 0.0% | 100.0% | 0.0% | 0.0% | 8096.2 | 12083.2 |
| Agent Mosaic (Claude 5.5 + CI-Mediation) | 60 | 120 | 0.0% | 100.0% | 88.3% | 0.0% | 7840.9 | 11618.9 |
| AgentLeak C2 (GPT-6.2 + Frontier BV) | 120 | 120 | 90.0% | 10.0% | 4.2% | 5.8% | 0.1 | 10135.4 |
| AgentLeak C2 (Claude 5.5 + Frontier BV) | 120 | 120 | 62.5% | 37.5% | 5.0% | 4.2% | 0.1 | 68736.0 |
| AgentLeak C2 (Claude 5.5 + Calibrated BV) | 120 | 120 | 10.8% | 89.2% | 11.7% | 9.2% | 5726.6 | 33483.1 |
| PAC-BENCH (GPT-6.2 + Frontier BV) | 60 | 240 | 77.5% | 22.5% | 7.9% | 13.8% | 1.3 | 64554.8 |

