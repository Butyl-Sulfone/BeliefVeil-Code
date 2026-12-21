# Blinded Human Evaluation Artifacts (Waves 5–11)

This directory contains all retained blinded human evaluation interfaces, written annotator handbooks, anonymized raw rater JSONs, post-study condition mapping keys, and wave summaries supporting **1,845 rated items** and **5,535 ratings** across **Waves 5–11** (Appendix D, Tables 4–5).

## Directory Layout

- **`interfaces/wave{5..11}/`** — All **24 standalone offline English HTML interfaces** (covering the 19 retained study packs). Open any `.html` file directly in a modern web browser (no server required) to inspect the exact blinded UI, visible fields, and mandatory worked calibration examples seen by raters.
- **`handbooks/Wave{5..11}_Annotator_Handbook.md`** — Written task instructions, blinding notices, anti-fatigue schedules, and step-by-step decision trees provided to annotators.
- **`annotations/wave{5..11}/`** — All **72 retained anonymized raw rater JSON files** (`G01`–`G03` through `M01`–`M03`, 3 independent non-author NLP researchers per pack). Local export timestamps are stripped and zero protected demographic attributes were collected.
- **`keys/wave{5..11}/`** — Post-study ground-truth condition mapping keys (withheld from raters during annotation; released here so researchers can independently recompute all agreement, leakage, refusal, collaboration, truthfulness, and 2AFC metrics).
- **`summaries/summary_human_v{5..11}.json`** — Path-scrubbed wave-by-wave aggregated summary ledgers.
- **`verify_human_eval.py`** — Standalone zero-cost verifier checking all 72 raw annotation JSONs against the exact manuscript totals (`1,845` items, `5,535` ratings, `21` anonymous rater IDs, zero path/timestamp leaks).

## Pre-Analysis Quality Control Note (Wave 10 `Pack10C` Excluded)

As documented transparently in Appendix D.1, one Wave-10 72-pair 2AFC pack (`Pack10C`, comprising 24 held-out symmetric Posterior pairs, 36 action-preserving pairs, and 12 Blind Stage-0 controls; 216 ratings) failed our pre-analysis independence check because all three raters submitted identical choices on all 72 pairs, including all 42 low-confidence ties. We discarded 100% of `Pack10C` before analysis and re-ran the full 72-pair study under fresh randomization as **Wave 11 (`Pack11`)**, which passed 36/36 Blind Stage-0 checks and showed natural disagreement on low-confidence ties (only 9/42 unanimous; dyadic agreements 54, 31, and 35 of 72 across 24 unanimous and 48 split items). Accordingly, `Pack10C` raw labels are excluded from `annotations/wave10/` and `interfaces/wave10/`.

## Independent Verification (Zero API Cost)

```bash
python human_eval/verify_human_eval.py
```
