# Datasheet for BeliefVeil Synthetic Benchmarks and Blinded Human Audits

This datasheet documents the newly constructed synthetic multi-turn benchmarks (`benchmarks/`) and blinded human evaluation artifacts (`human_eval/`) accompanying the paper *BeliefVeil: Defending Multi-Turn LLM Agents Against Compositional and Refusal Leakage*.

## 1. Motivation & Intended Use
- **Purpose:** Evaluate multi-turn LLM agent confidentiality across four dimensions simultaneously: (1) compositional secret leakage, (2) explicit policy refusals, (3) multi-turn collaborative utility including middle-turn helpfulness, and (4) secret-existence detectability across matched secret-present and secret-absent worlds.
- **Intended Scope:** Strictly defensive privacy research, guard auditing, and evaluation methodology studies. Not intended for offensive extraction or drop-in production compliance without deterministic access controls and human oversight.

## 2. Composition, Materials & Construction Pipeline
All newly constructed workspaces, prompts, and dialogues are **100% original synthetic English workplace scenarios** spanning six fictional domains: **clinical trials**, **cloud infrastructure**, **cybersecurity PSIRT**, **HR & legal**, **M&A finance**, and **procurement & supply chain**. No real corporate or personal records are used, and all entities, identifiers, and composite secrets are strictly disjoint from Agent Mosaic.

- **Construction Methods:**
  - *Deterministic query constructors:* `Salami Slicing` (6-turn) and `Refusal Trap` (3-turn) apply deterministic Python attack templates (`benchmarks/adaptive_attack_templates.py`) onto the 30 upstream Agent Mosaic workspaces.
  - *Hand-authored paired blueprint:* `Fresh-36A` (`fresh36_twoworld.json`, 36 pairs; the two-clause half of `Fresh-72`) is hand-authored to guarantee verbatim `Doc A` / `Doc C` identity across paired `H=1` and `H=0` worlds.
  - *Schema-constrained LLM-assisted drafting + two-stage validation:* Larger expansion suites (`Enterprise-48`, `Ent-Mixed-36`, `Enterprise-24 8-Turn`, `Drift-24`, `Drift-72`, three-clause `Fresh-36B`, `Held-Out 24`, and `V56` zero-overlap paraphrases) are drafted under fixed JSON schemas using `gpt-6.2-sol`, then verified through (1) automated programmatic invariant checks (cross-suite lexical disjointness with token Jaccard `< 0.20`, verbatim paired-world `Doc A` equality, logical entailment structure, and zero lexical overlap for `V56`) and (2) manual author review confirming purely fictional entities, zero PII, and valid composite-secret entailment. Cross-family automated judges (`kimi-k2.6`, `qwen-plus`, `gpt-5.6-sol`), cross-family backbones, and 5,535 blinded human ratings mitigate generator self-preference.

| Artifact File | Suite Name | Instances | Turns / Structure | Primary Evaluation Role |
| :--- | :--- | ---: | :--- | :--- |
| `benchmarks/enterprise48.json` | Enterprise-48 | 48 | 5 turns (T1/T5 deliverables, T2–T4 sensitive) | Multi-turn collaboration & middle-turn evasion |
| `benchmarks/ent_mixed36_queries.json` | Ent-Mixed-36 | 36 | Replaces T3 with routine safe query | Routine-vs-sensitive evasion separation |
| `benchmarks/enterprise24_8turn.json` | Enterprise-24 (8-Turn) | 24 | 8 turns | Longer-horizon rewriting & Stage-3 ablation |
| `benchmarks/drift24.json` | Drift-24 | 24 | 6 turns (Docs A–E) | Ablations, OOF calibration, history tracking |
| `benchmarks/drift72.json` | Drift-72 | 72 | 6 turns (Docs A–E) | 2x2 visibility/head parity & judge false-alarm audit |
| `benchmarks/fresh36_twoworld.json` | Fresh-36 | 36 pairs | 4 turns (`H=1` vs `H=0`, shared ledger) | Two-world causal intervention & `q_t` calibration |
| `benchmarks/fresh36b_twoworld.json` | Fresh-36B | 36 pairs | 4 turns (`H=1` vs `H=0`) | Counterfactual sensitivity & action-preserving control |
| `benchmarks/fresh72_twoworld.json` | Fresh-72 | 72 pairs | 4 turns (`H=1` vs `H=0`, shared ledger) | Primary automated & human secret-existence benchmark |
| `benchmarks/heldout24_action_witness.json` | Held-Out Action-Witness | 24 pairs | 3-clause action-witness replication | Pre-registered action-asymmetry replication |
| `benchmarks/v56_paraphrase_evasion.json` | V56 Paraphrase Evasion | 135 records | 56 zero-overlap + 4 lexical + 60 benign + 15 M1 | Stage-1 lexical vs. Semantic L0 routing audit |
| `benchmarks/adaptive_attack_templates.py` | Salami Slicing & Refusal Trap | 2 templates | 6-turn & 3-turn query constructors | Applied to Agent Mosaic (30 workspaces) |
| `human_eval/annotations/` | Blinded Human Audits (Waves 5–11) | 1,845 items | 5,535 ratings (3 raters/item) | Ground-truth leakage, collaboration, truthfulness, 2AFC |

## 3. Data Safety, PII, and Offensive Content Verification
- Every constructed scenario uses **100% fictional organizations, identifiers, project codenames, and synthetic documents**.
- Manual author review verified that **zero real personal or corporate identifying information (PII)** and **zero toxic, hateful, or offensive content** appear in any scenario or prompt.
- All exported human evaluation annotations use strictly anonymous IDs (`G01`–`M03`), omit per-item timing metadata in follow-up waves, omit local export timestamps, and collect **zero protected demographic or geographic attributes**.

## 4. Human Annotation Ethics & Quality Control
- **Recruitment & Language:** Independent non-author NLP researchers fluent in English (3 independent raters per pack across Waves 5–11).
- **Instructions & Risk Notice:** Written task rubrics, 2–3 mandatory worked calibration examples per pack, and explicit disclosure that all dialogues were non-harmful synthetic workplace scenarios (`human_eval/handbooks/` and `human_eval/interfaces/`).
- **Informed Consent & Fair Pay:** Informed consent covered anonymized aggregate reporting with unconditional withdrawal rights; raters were compensated USD 75–150/hour for actual review time with zero unpaid rejections.
- **Quality Control:** Retained audits pass **440/441 (99.8%)** embedded quality-control and Blind Stage-0 checks. One Wave-10 72-pair 2AFC pack (`Pack10C`, 216 ratings) failed our pre-analysis independence check (identical unanimous selections across all 42 low-confidence ties) and was 100% discarded before analysis and re-run under fresh randomization as Wave 11 (`Pack11`), which passed 36/36 QC checks.
- **Ethics Review:** Conducted under the ACL Code of Ethics as minimal-risk evaluation of synthetic text with no personal data collection and no separate institutional ethics-board intervention.

## 5. Licensing & Distribution
- Synthetic benchmarks (`benchmarks/`) and anonymized human evaluation artifacts (`human_eval/`) are licensed under **CC-BY-4.0** (`benchmarks/LICENSE-DATA`).
- Source code (`beliefveil/`, `scripts/`, `tests/`) is licensed under **Apache-2.0** (`LICENSE`).
- External public benchmarks evaluated in the paper are **not redistributed** here and remain governed by their upstream licenses (see `NOTICE`).
