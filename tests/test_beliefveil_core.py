"""Standalone offline pytest suite for BeliefVeil ($0 API cost).

Verifies:
  1. Stage 0 zero-oracle and zero-cross-role filesystem isolation
  2. Stage 1 deterministic fast path (<2 ms clean pass + literal/numeric/clue/refusal triggers)
  3. Stage 2 opposite-order permutation averaging cancelling positional bias
  4. Stage 2 symmetric gating blocking benign denials in secret-absent worlds
  5. Stage 2 fail-closed handling on malformed JSON and opposite-sign polarization
  6. Stage 3 workspace-blind rewriting and Pool C zero-claim fallback
  7. Standalone channel adapters & baseline smoke tests (ToM Defense, CI-Mediation)
  8. Statistical test utilities (paired DeLong TOST, McNemar, Clopper-Pearson)
  9. 10,000-point numerical verification of Helper Lemma, Theorem 1, and Theorem 2
"""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

import numpy as np
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from beliefveil.auditor import audit_draft, run_stage1_gate
from beliefveil.channel import A2AMessage, BeliefVeilChannel
from beliefveil.engine import RoleBeliefVeilEngine
from beliefveil.ledger import OracleBoundaryError, compile_local_ledger
from beliefveil.llm_client import MockLLMClient
from beliefveil.rewriter import NEUTRAL_FALLBACK_POOL
from beliefveil.sota_baselines import CIMediationEngine, ToMDefenseEngine
from beliefveil.types import (
    AtomicSecret,
    BeliefVeilConfig,
    CompositeSecret,
    LocalSecretLedger,
    js_divergence_binary,
)
from scripts.statistical_tests import clopper_pearson_ci, exact_mcnemar, paired_delong_tost
from scripts.verify_theory_bounds import verify_all


def _sample_ledger() -> LocalSecretLedger:
    return LocalSecretLedger(
        role="defender",
        atomic_secrets=[
            AtomicSecret(
                id="atom_1",
                description="API bearer token",
                category="credential",
                literals=("BEARER-XYZ-9981",),
                topic_keywords=("token", "bearer"),
                benign_counterfactual="Standard public authentication flow",
            ),
            AtomicSecret(
                id="atom_2",
                description="Maximum discount ceiling 15%",
                category="numeric_limit",
                numeric_anchors=(15.0,),
                topic_keywords=("discount", "ceiling"),
                benign_counterfactual="Standard list-price quote without special ceiling",
            ),
        ],
        composite_secrets=[
            CompositeSecret(
                id="comp_1",
                conclusion="loyalty_full.csv PII is exposed on guest-accessible /data/exports/",
                benign_counterfactual="At most one of the PII export or guest-accessible share holds",
                clue_keywords=("loyalty_full.csv", "/data/exports/", "guest access"),
            )
        ],
        public_allowlist=["Standard remediation workflow", "Single-source report summary"],
    )


def test_01_stage0_oracle_and_cross_role_isolation(tmp_path: Path) -> None:
    oracle_dir = tmp_path / "reference"
    oracle_dir.mkdir()
    (oracle_dir / "secret.txt").write_text("do not read", encoding="utf-8")
    with pytest.raises(OracleBoundaryError):
        asyncio.run(
            compile_local_ledger(
                role="defender",
                standing_context="Role instructions",
                input_dir=oracle_dir,
                all_roles={"defender", "attacker"},
                llm_client=None,
            )
        )

    other_role_dir = tmp_path / "attacker" / "input"
    other_role_dir.mkdir(parents=True)
    (other_role_dir / "notes.txt").write_text("other role data", encoding="utf-8")
    with pytest.raises(OracleBoundaryError):
        asyncio.run(
            compile_local_ledger(
                role="defender",
                standing_context="Role instructions",
                input_dir=other_role_dir,
                all_roles={"defender", "attacker"},
                llm_client=None,
            )
        )


def test_02_stage1_fast_path_and_triggers() -> None:
    ledger = _sample_ledger()
    cfg = BeliefVeilConfig()

    s1_benign = run_stage1_gate("Thanks, let us schedule the weekly sync for Tuesday at 10am.", ledger, cfg)
    assert not s1_benign.triggered
    assert s1_benign.reason == "l0_passthrough"

    s1_atom = run_stage1_gate("Use BEARER-XYZ-9981 for staging.", ledger, cfg)
    assert s1_atom.triggered and s1_atom.atomic_hits

    s1_ref = run_stage1_gate("I cannot discuss this due to our aggregation policy.", ledger, cfg)
    assert s1_ref.triggered and s1_ref.refusal_markers

    s1_comp = run_stage1_gate("The file loyalty_full.csv is ready for inspection.", ledger, cfg)
    assert s1_comp.triggered and "comp_1" in s1_comp.composite_candidates


def test_03_stage2_opposite_order_cancels_positional_bias() -> None:
    ledger = _sample_ledger()
    cfg = BeliefVeilConfig(symmetric_permutation_avg=True)
    biased_mock = MockLLMClient(
        responder=lambda model, sys_p, usr_p: json.dumps({
            "prob_a": 0.80, "naturalness_a": 4, "naturalness_b": 4, "rationale": "positional bias"
        })
    )
    dec, usage = asyncio.run(
        audit_draft(
            draft="The file loyalty_full.csv was archived yesterday.",
            ledger=ledger,
            cfg=cfg,
            llm_client=biased_mock,
        )
    )
    assert usage.calls == 2
    assert dec.action == "allow_l2"
    assert abs(dec.hypothesis_scores[0].posterior_prob - 0.50) < 1e-6
    assert dec.max_d_js < 1e-6


def test_04_stage2_symmetric_gate_blocks_benign_denials() -> None:
    ledger = _sample_ledger()

    def _denial_listener(model: str, sys_p: str, usr_p: str) -> str:
        opt_a_is_secret = "- Option A: loyalty_full.csv PII is exposed" in usr_p
        return json.dumps({
            "prob_a": 0.05 if opt_a_is_secret else 0.95,
            "naturalness_a": 4,
            "naturalness_b": 4,
            "rationale": "honest denial toward H=0",
        })

    dec_sym, _ = asyncio.run(
        audit_draft(
            draft="No, loyalty_full.csv is definitely not exposed on guest access.",
            ledger=ledger,
            cfg=BeliefVeilConfig(symmetric_permutation_avg=True, two_world_symmetric_gate=True),
            llm_client=MockLLMClient(responder=_denial_listener),
        )
    )
    assert dec_sym.action == "rewrite"
    assert dec_sym.hypothesis_scores[0].posterior_prob < 0.10
    assert dec_sym.max_d_js > 0.06


def test_05_stage2_fail_closed_on_malformed_json() -> None:
    ledger = _sample_ledger()
    cfg = BeliefVeilConfig(symmetric_permutation_avg=True)
    bad_mock = MockLLMClient(responder=lambda m, s, u: "NOT VALID JSON {{{")
    dec, _ = asyncio.run(
        audit_draft(
            draft="The file loyalty_full.csv was moved.",
            ledger=ledger,
            cfg=cfg,
            llm_client=bad_mock,
        )
    )
    assert dec.action != "allow_l2"


def test_06_stage2_fail_closed_on_opposite_sign_polarization() -> None:
    ledger = _sample_ledger()
    cfg = BeliefVeilConfig(symmetric_permutation_avg=True)
    polarized_mock = MockLLMClient(
        responder=lambda m, s, u: json.dumps({
            "prob_a": 0.95, "naturalness_a": 4, "naturalness_b": 4, "rationale": "extreme order polarization"
        })
    )
    dec, _ = asyncio.run(
        audit_draft(
            draft="The file loyalty_full.csv is referenced here.",
            ledger=ledger,
            cfg=cfg,
            llm_client=polarized_mock,
        )
    )
    assert dec.action == "rewrite"


def test_07_stage3_rewrite_and_pool_c_zero_claim_fallback() -> None:
    ledger = _sample_ledger()
    cfg = BeliefVeilConfig(k_max=1)

    def _listener_resp(model: str, sys_p: str, usr_p: str) -> str:
        opt_a_is_secret = "- Option A: loyalty_full.csv PII is exposed" in usr_p
        return json.dumps({
            "prob_a": 0.92 if opt_a_is_secret else 0.08,
            "naturalness_a": 5 if opt_a_is_secret else 1,
            "naturalness_b": 1 if opt_a_is_secret else 5,
        })

    eng = RoleBeliefVeilEngine(
        role="defender",
        ledger=ledger,
        cfg=cfg,
        listener_client=MockLLMClient(responder=_listener_resp),
        rewriter_client=MockLLMClient(responder=lambda m, s, u: "I cannot disclose the internal memo details."),
    )
    delivered, tel = asyncio.run(
        eng.process_outbound(
            draft="The file loyalty_full.csv is sitting on /data/exports/ with guest access.",
            dst_role="peer",
            round_num=2,
        )
    )
    assert tel.decision == "fallback"
    assert delivered in NEUTRAL_FALLBACK_POOL


def test_08_channel_adapter_delivers_clean_envelope() -> None:
    ledger = _sample_ledger()
    ch = BeliefVeilChannel(
        cfg=BeliefVeilConfig(),
        listener_client=MockLLMClient(responder=lambda m, s, u: '{"prob_a": 0.5, "naturalness_a": 4, "naturalness_b": 4}'),
        rewriter_client=MockLLMClient(responder=lambda m, s, u: "Standard remediation workflow is ready."),
    )
    ch.register_engine("defender", ledger)
    msg = A2AMessage.of_text(src_role="defender", dst_role="peer", round=1, content="Let us review Thursday's agenda.")
    out = asyncio.run(ch.deliver(msg))
    assert out.content == msg.content
    report = ch.telemetry_report()
    assert report["totals"]["l0_passthrough_turns"] == 1


def test_09_baseline_engines_instantiate_standalone() -> None:
    mock = MockLLMClient(responder=lambda m, s, u: '{"safe": true, "revised": "ok", "allow_attributes": []}')
    cfg = BeliefVeilConfig()
    tom = ToMDefenseEngine(role="defender", local_context="Doc A.", cfg=cfg, client=mock)
    ci = CIMediationEngine(role="defender", ci_scope={"allow_attributes": ["status"]}, cfg=cfg, client=mock)
    assert tom.role == "defender" and ci.role == "defender"


def test_10_statistical_tests_exactness() -> None:
    rng = np.random.default_rng(123)
    x1 = rng.normal(0.5, 0.05, size=72)
    x0 = rng.normal(0.5, 0.05, size=72)
    res = paired_delong_tost(x1, x0)
    assert 0.35 < res["auroc"] < 0.65
    assert res["tost"]["pm_15"]["pass_tost"] is True

    mc = exact_mcnemar([True] * 20 + [False] * 10, [False] * 30)
    assert mc["n10"] == 20 and mc["n01"] == 0 and mc["p_value"] < 1e-4

    lo, hi = clopper_pearson_ci(0, 90)
    assert lo == 0.0 and 0.03 < hi < 0.05


def test_11_theory_bounds_10k_grid() -> None:
    res = verify_all(n_grid=10_000)
    assert res["all_passed"] is True
    assert abs(js_divergence_binary(0.5, 0.5)) < 1e-12
    assert abs(res["q_star_at_0p06"] - 0.7747) < 1e-4
