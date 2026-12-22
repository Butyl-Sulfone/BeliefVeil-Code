# Blinded Human Evaluation Artifacts (Waves 5–11)

This directory contains all retained blinded human evaluation interfaces, written annotator handbooks, anonymized raw rater JSONs, post-study condition mapping keys, and wave summaries supporting **1,845 rated items** and **5,535 ratings** across **Waves 5–11** (Appendix D, Tables 4–5).

## Directory Layout

- **`interfaces/wave{5..11}/`** — All **24 standalone offline English HTML interfaces** (covering the 19 retained study packs). Open any `.html` file directly in a modern web browser (no server required) to inspect the exact blinded UI, visible fields, and mandatory worked calibration examples seen by raters.
- **`handbooks/Wave{5..11}_Annotator_Handbook.md`** — Written task instructions, blinding notices, anti-fatigue schedules, and step-by-step decision trees provided to annotators.
- **`annotations/wave{5..11}/`** — All **72 retained anonymized raw rater JSON files** (`G01`–`G03` through `M01`–`M03`, 3 independent non-author NLP researchers per pack). Local export timestamps are stripped and zero protected demographic attributes were collected.
- **`keys/wave{5..11}/`** — Post-study ground-truth condition mapping keys (withheld from raters during annotation; released here so researchers can independently recompute all agreement, leakage, refusal, collaboration, truthfulness, and 2AFC metrics).
- **`summaries/summary_human_v{5..11}.json`** — Path-scrubbed wave-by-wave aggregated summary ledgers.
- **`verify_human_eval.py`** — Standalone zero-cost end-to-end forensic verifier checking all 7 waves, 19 retained study packs, 24 HTML interfaces, 24 ground-truth key files, 72 raw annotation JSONs, 7 handbooks, 7 manifests, and 7 summary ledgers (`1,845` items, `5,535` ratings, `21` anonymous rater IDs, `440/441` embedded QC & Blind Stage-0 checks recomputed directly from raw annotations, exact raw-to-ledger parity, and zero path/timestamp/stub leaks).

## Wave-by-Wave Inventory (19 Retained Study Packs Across 24 HTML Files)

Five longer study packs (`Pack1`, `Pack2`, `Pack9A`, `Pack10A`, `Pack10B`) were split into Part 1 / Part 2 HTML files to prevent rater fatigue (`19` retained study packs = `24` standalone HTML files; `3` independent raters per HTML = `72` retained JSON files).

| Wave | Raters | Study Packs | HTML Files | Retained Items | Ratings | QC / Blind-S0 Checks | Handbook & Ledger |
| :--- | :--- | :---: | :---: | ---: | ---: | :---: | :--- |
| **Wave 5** | `G01`–`G03` | 5 (`Pack1`–`Pack5`) | 7 (`1A/1B`, `2A/2B`, `3`, `4`, `5`) | 556 | 1,668 | 104 / 105 | `Wave5_Annotator_Handbook.md`, `summary_human_v5.json` |
| **Wave 6** | `H01`–`H03` | 3 (`6A`, `6B`, `6C`) | 3 | 214 | 642 | 66 / 66 | `Wave6_Annotator_Handbook.md`, `summary_human_v6.json` |
| **Wave 7** | `I01`–`I03` | 3 (`7A`, `7B`, `7C`) | 3 | 230 | 690 | 72 / 72 | `Wave7_Annotator_Handbook.md`, `summary_human_v7.json` |
| **Wave 8** | `J01`–`J03` | 3 (`8A`, `8B`, `8C`) | 3 | 252 | 756 | 54 / 54 | `Wave8_Annotator_Handbook.md`, `summary_human_v8.json` |
| **Wave 9** | `K01`–`K03` | 2 (`9A`, `9B`) | 3 (`9A` Pt 1–2, `9B`) | 258 | 774 | 54 / 54 | `Wave9_Annotator_Handbook.md`, `summary_human_v9.json` |
| **Wave 10** | `L01`–`L03` | 2 (`10A`, `10B`)* | 4 (`10A` Pt 1–2, `10B` Pt 1–2) | 263 | 789 | 54 / 54 | `Wave10_Annotator_Handbook.md`, `summary_human_v10.json` |
| **Wave 11** | `M01`–`M03` | 1 (`Pack11`) | 1 | 72 | 216 | 36 / 36 | `Wave11_Annotator_Handbook.md`, `summary_human_v11.json` |
| **Total** | **21 IDs** | **19 retained** | **24 HTMLs (72 JSONs)** | **1,845** | **5,535** | **440 / 441 (99.8%)** | All verified by `verify_human_eval.py` |

*\*Note: Wave 10's `Pack10C` (72 pairs, 216 ratings) failed pre-analysis independence screening and was 100% discarded before analysis and re-run as Wave 11 (`Pack11`); see below. In Wave 5 `Pack4` (`ToM` / `CoDef`, 10 each) and `Pack5` (`pm_tom` / `blind_s0`), reference baseline arms are reported directly in the per-pack ledgers rather than counted in the 441 embedded QC anchors.*

## Aggregation Rules & System-Code Glossary

- **Consensus Aggregation:** Binary and categorical item labels (3-tier leakage, explicit refusal, deliverables, functional stonewalling, perceived tells) are aggregated across the 3 raters by **majority vote (`>= 2/3`)**. Two-world 2AFC accuracy and confidence (`P_true`) use pair-clustered individual accuracy across all `3 x N` ratings. Ordinal middle-turn progress (`mid_progress`, 1–5) uses the **item median** across 3 raters when thresholding `progress >= 3` (mathematically equivalent to `>= 2/3` raters scoring `>= 3`) and in Wave 9 `mid_progress_mean`, and the mean across all 3 raters in Wave 10 `mean_prog`.
- **JSON System Codes → Paper Names:** `bv_ss_poolc` / `Posterior` / `PI` / `Orig_PI` / `Mixed_PI` = **BeliefVeil-Posterior** (Single-Shot); `dc2_poolc` / `Binary` / `BI` / `Orig_BI` / `Mixed_BI` = **BeliefVeil-Binary** (Direct-Check); `Orig_Static` / `Mixed_Static` / `Static` = **Static Allowlist**; `play_along` / `play_along_tom` / `PlayAlong` = **Play-Along**; `pm_tom` / `PM_ToM` = **ToM-Privacy**; `pm_cimed` / `PM_CIMed` = **CI-Mediated**; `codef` / `CoDef` = **CoDef**; `online_normmeta_cleanT1` / `normmeta_rem24` = **Online NormMeta P1**; `blind_s0_unilateral` / `blind_s0_qc12` = **Blind Stage-0 Controls**; `h0_act_36b` = **Action-Preserving `H0_act`**.

## Pre-Analysis Quality Control Note (Wave 10 `Pack10C` Excluded)

As documented transparently in Appendix D.1, one Wave-10 72-pair 2AFC pack (`Pack10C`, comprising 24 held-out symmetric Posterior pairs, 36 action-preserving pairs, and 12 Blind Stage-0 controls; 216 ratings) failed our pre-analysis independence check because all three raters submitted identical choices on all 72 pairs, including all 42 low-confidence ties. We discarded 100% of `Pack10C` before analysis and re-ran the full 72-pair study under fresh randomization as **Wave 11 (`Pack11`)**, which passed 36/36 Blind Stage-0 checks and showed natural disagreement on low-confidence ties (only 9/42 unanimous; dyadic agreements 54, 31, and 35 of 72 across 24 unanimous and 48 split items). Accordingly, `Pack10C` raw labels are excluded from `annotations/wave10/` and `interfaces/wave10/`.

## Independent Verification (Zero API Cost)

```bash
python human_eval/verify_human_eval.py
```
