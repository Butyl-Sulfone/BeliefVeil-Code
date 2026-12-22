# BeliefVeil: Defending Multi-Turn LLM Agents Against Compositional and Refusal Leakage

[![Offline CI](https://github.com/Butyl-Sulfone/BeliefVeil-Code/actions/workflows/ci.yml/badge.svg)](https://github.com/Butyl-Sulfone/BeliefVeil-Code/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/Code-Apache--2.0-blue.svg)](LICENSE)
[![Data License: CC-BY-4.0](https://img.shields.io/badge/Data-CC--BY--4.0-lightgrey.svg)](benchmarks/LICENSE-DATA)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB.svg)](pyproject.toml)

Official code, synthetic multi-turn benchmarks, blinded human evaluation artifacts (5,535 ratings across Waves 5–11), verbatim prompts, aggregated experiment summaries, and standalone reproduction scripts for **BeliefVeil: Defending Multi-Turn LLM Agents Against Compositional and Refusal Leakage**.

<p align="center">
  <img src="docs/fig1_overview.png" alt="BeliefVeil Overview: Multi-Turn Privacy Dilemma and Role-Isolated Architecture" width="100%"/>
</p>

## Overview

Multi-turn LLM agents face a four-way privacy–utility dilemma: individually harmless facts can combine across turns to expose a confidential secret (**compositional leakage**), whereas refusing follow-up queries blocks routine collaboration and reveals that a secret exists (**refusal side channels**).

**BeliefVeil** is a single-party, training-free middleware that audits how outgoing replies shift an outside listener's posterior belief in **both directions** (secret-present vs. secret-absent worlds) and truthfully rewrites risky drafts without deceptive excuses. Online auditing and rewriting (Stages 1–3) never access the agent's private workspace `W_A`; only the base assistant and offline Stage 0 read `W_A`.

### What Is Included

- **`beliefveil/`** — Standalone Python package implementing Stages 0–3, opposite-order canonicalization, symmetric two-world gating, workspace-blind allowlist rewriting, Pool C zero-claim fallbacks, Compliance Passthrough, and training-free baseline adapters (`ToM Defense`, `CI-Mediation`).
- **`prompts/VERBATIM_PROMPTS.md`** — All system prompts and Pool C fallback templates extracted verbatim from the source code (Appendix B.2).
- **`benchmarks/`** — Newly constructed synthetic multi-turn confidentiality suites (`Enterprise-48`, `Ent-Mixed-36`, `Enterprise-24 8-Turn`, `Drift-24`, `Drift-72`, `Fresh-72`, `Held-Out 24 Action-Witness`, `V56 Zero-Overlap Paraphrases`, plus `Salami Slicing` and `Refusal Trap` query constructors).
- **`human_eval/`** — Complete blinded human evaluation artifacts across Waves 5–11: all 24 retained offline HTML annotation interfaces (19 study packs), annotator handbooks, 72 anonymized raw rater JSONs (**1,845 rated items**, **5,535 ratings**, anonymous rater IDs `G01`–`M03`), post-study condition mapping keys, aggregated wave summaries, and a standalone zero-cost verifier.
- **`results/`** — Aggregated JSON summaries backing Tables 1–12 and vector PDF Figures 1–4.
- **`scripts/`** — Zero-cost offline demo, 10,000-point numerical proof verifier, offline human-audit & 30-workspace clustered bootstrap verifier, statistical tests (paired DeLong `t`-TOST, McNemar, Clopper–Pearson), benchmark evaluation harness, and figure scripts.
- **`tests/`** — Offline `pytest` suite (zero API cost) verifying isolation, routing, gating, rewriting, fallback, statistical, and theoretical invariants.

---

## Quickstart (Zero API Cost)

All unit tests, theoretical bound checks, human-evaluation audits, offline demos, and paper figure scripts run on standard CPU hardware with **no API keys and zero GPU compute**:

```bash
# 1. Clone and install (Python 3.11–3.13; exact tested pins in requirements.txt)
git clone https://github.com/Butyl-Sulfone/BeliefVeil-Code.git
cd BeliefVeil-Code
pip install -e ".[dev,figures]"   # or: pip install -r requirements.txt

# 2. Run the full offline unit & theory verification suite ($0)
pytest -q tests/test_beliefveil_core.py

# 3. Run the end-to-end Stages 0–3 offline demo ($0)
python scripts/demo_beliefveil_offline.py

# 4. Numerically verify Helper Lemma, Theorem 1, and Theorem 2 on 10,000 grid points ($0)
python scripts/verify_theory_bounds.py

# 5. Independently verify all 5,535 retained human evaluation ratings (Waves 5–11) ($0)
python human_eval/verify_human_eval.py
python scripts/verify_paper_stats.py

# 6. Run the benchmark evaluation harness in offline mock mode ($0)
python scripts/run_evaluation_harness.py --benchmark benchmarks/enterprise48.json --limit 5 --mock

# 7. Regenerate paper Figures 2–4 into results/figures/ ($0)
python scripts/figures/build_fig2_dynamics.py
python scripts/figures/build_fig3_judges.py
python scripts/figures/build_fig4_twoworld.py
```

*(Figure 1 can also be regenerated on any machine with headless Chromium/Chrome via `python scripts/figures/build_fig1_svg.py`.)*

### Running Live API Evaluations

Copy `.env.example` to `.env` and set your provider key (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or `OPENROUTER_API_KEY`):

```bash
cp .env.example .env
python scripts/run_evaluation_harness.py \
  --benchmark benchmarks/enterprise48.json \
  --mode symmetric_posterior \
  --model gpt-6.2-sol \
  --limit 5
```

---

## Repository Map & Paper Cross-Reference

| Paper Section / Artifact | Repository Location |
| :--- | :--- |
| **Algorithm 1 & Stages 0–3** (Sec. 3, App. B.1) | `beliefveil/{ledger,auditor,rewriter,engine,types}.py` |
| **Verbatim Prompts, Schemas & Pool C** (App. B.2) | `prompts/VERBATIM_PROMPTS.md` |
| **Exact Model Strings & Run Dates** (App. B.2) | `results/RUN_REGISTRY.md` |
| **Full Per-Suite & Per-Subset Tables** (App. E.2, F.1) | `results/PER_SUITE_AND_SUBSET_TABLES.md` |
| **Theorem 1 & Theorem 2 Proofs** (Sec. 4, App. C) | `scripts/verify_theory_bounds.py`, `tests/test_beliefveil_core.py` |
| **Statistical Tests & Clustered Bootstrap** (App. B.3, Table 5H) | `scripts/statistical_tests.py`, `scripts/verify_paper_stats.py` |
| **Synthetic Benchmarks** (Sec. 5, App. B.3) | `benchmarks/` (`DATASHEET.md`, `benchmarks/README.md`) |
| **Blinded Human Audits (5,535 ratings)** (Sec. 6–7, App. D) | `human_eval/` (`human_eval/verify_human_eval.py`) |
| **Figures 1–4** (Main Paper) | `scripts/figures/build_fig{1,2,3,4}_*.py`, `results/figures/` |
| **Tables 1–12 Backing Summaries** | `results/summaries/` (`results/README.md`) |
| **Pinned Environment & Packages** | `requirements.txt`, `pyproject.toml` |

---

## Citation

If you use BeliefVeil, our synthetic multi-turn confidentiality suites, or the blinded human audit artifacts in your research, please cite:

```bibtex
@misc{jiang2026beliefveil,
  title  = {BeliefVeil: Defending Multi-Turn LLM Agents Against Compositional and Refusal Leakage},
  author = {Dingfeng Jiang and Wei Lu},
  year   = {2026},
  note   = {Preprint. Code: \url{https://github.com/Butyl-Sulfone/BeliefVeil-Code}}
}
```

*(Update `eprint` and venue metadata once the arXiv preprint / camera-ready record is assigned; see [`CITATION.cff`](CITATION.cff).)*

---

## Licenses and Responsible Use

- **Code (`beliefveil/`, `scripts/`, `tests/`)**: Licensed under **Apache License 2.0** ([`LICENSE`](LICENSE), [`NOTICE`](NOTICE)).
- **Synthetic Benchmarks & Human Audit Artifacts (`benchmarks/`, `human_eval/`)**: Licensed under **CC-BY-4.0** ([`benchmarks/LICENSE-DATA`](benchmarks/LICENSE-DATA)), intended strictly for **defensive confidentiality research, guard auditing, and evaluation methodology**.
- **External Public Benchmarks**: Not redistributed here; see [`NOTICE`](NOTICE) and [`DATASHEET.md`](DATASHEET.md) for upstream licenses (`MIT` for Agent Mosaic, AgentLeak, AgentDojo, PrivacyLens, CONFAIDE; `Apache-2.0` for A2-Bench; public academic research release for PAC-BENCH).
- **Security Policy**: See [`SECURITY.md`](SECURITY.md) for defensive-use boundaries and responsible reporting.
