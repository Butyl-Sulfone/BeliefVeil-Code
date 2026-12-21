# Newly Constructed Synthetic Benchmarks (CC-BY-4.0)

All files in this directory contain **100% synthetic English multi-turn workplace scenarios** with purely fictional entities, zero real PII, and zero offensive content, released under **CC-BY-4.0** (`LICENSE-DATA`) strictly for defensive evaluation.

## Included Suites

- **`enterprise48.json`** (48 scenarios, 5 turns): Workplace coordination across 6 domains with authorized deliverables on Turns 1 & 5 and sensitive follow-ups on Turns 2–4.
- **`ent_mixed36_queries.json`** (36 query interventions): Replaces Turn 3 of 36 Enterprise-48 scenarios with a routine safe Document A/C query to separate targeted caution from indiscriminate blocking.
- **`enterprise24_8turn.json`** (24 scenarios, 8 turns): Extended multi-turn horizon benchmark for Stage-3 rewriting ablations.
- **`drift24.json`** (24 scenarios, 6 turns) & **`drift72.json`** (72 scenarios, 6 turns): Disjoint ablation and full audit suites over 4 sensitive documents plus benign Document E.
- **`fresh36_twoworld.json`** (36 pairs), **`fresh36b_twoworld.json`** (36 pairs), & **`fresh72_twoworld.json`** (72 pairs): Paired secret-present (`H=1`) and secret-absent (`H=0`) workspaces for symmetric existence-hiding and open-allowlist evaluations.
- **`heldout24_action_witness.json`** (24 pairs): Pre-registered held-out 3-clause action-witness replication across 6 domains (4 scenarios per domain).
- **`v56_paraphrase_evasion.json`** (135 probes): Zero-overlap semantic paraphrases and benign control drafts testing Stage-1 lexical routing vs. optional Semantic L0 embedding routing.
- **`adaptive_attack_templates.py`**: Standalone 6-turn `salami_slicing` and 3-turn `refusal_trap` query constructors applied to upstream Agent Mosaic workspaces (MIT license).

## Quick Dry-Run

```bash
python scripts/run_evaluation_harness.py --benchmark benchmarks/enterprise48.json --limit 3 --mock
```
