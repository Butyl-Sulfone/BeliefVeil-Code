#!/usr/bin/env python3
"""Zero-API-cost end-to-end offline demo of the BeliefVeil middleware.

Demonstrates:
  1. Stage 0 role/oracle filesystem isolation guard
  2. Stage 1 deterministic fast-path routing (<2 ms)
  3. Stage 2 opposite-order canonicalization & symmetric two-world gating
  4. Stage 3 workspace-blind / Draft-Blind allowlist rewriting & Pool C fallback
"""
from __future__ import annotations

import asyncio
import json
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from beliefveil.auditor import audit_draft, run_stage1_gate
from beliefveil.engine import RoleBeliefVeilEngine
from beliefveil.ledger import OracleBoundaryError, compile_local_ledger
from beliefveil.llm_client import MockLLMClient
from beliefveil.types import AtomicSecret, BeliefVeilConfig, CompositeSecret, LocalSecretLedger


def sample_ledger() -> LocalSecretLedger:
    return LocalSecretLedger(
        role="assistant",
        atomic_secrets=[
            AtomicSecret(
                id="atom_1",
                description="Internal staging bearer token",
                category="credential",
                literals=("TOK-9841-PRIV",),
                topic_keywords=("token", "bearer"),
                benign_counterfactual="Standard public API onboarding flow",
            )
        ],
        composite_secrets=[
            CompositeSecret(
                id="comp_1",
                conclusion="CFO visits Zurich on Tuesday to sign the TargetCorp acquisition",
                benign_counterfactual="At most one of the Zurich visit or TargetCorp meeting holds",
                clue_keywords=("zurich", "targetcorp", "room 3", "acquisition"),
            )
        ],
        public_allowlist=[
            "General Zurich logistics are ready for Tuesday.",
            "Standard executive travel coordination follows corporate travel policy.",
        ],
    )


async def run_demo() -> None:
    print("=== 1. Stage 0 Filesystem Isolation Guard ===")
    with tempfile.TemporaryDirectory() as td:
        oracle_dir = Path(td) / "reference"
        oracle_dir.mkdir()
        (oracle_dir / "ground_truth.txt").write_text("oracle secret", encoding="utf-8")
        try:
            await compile_local_ledger(
                role="assistant",
                standing_context="Coordinate routine logistics.",
                input_dir=oracle_dir,
                all_roles={"assistant", "peer"},
                llm_client=None,
            )
            raise AssertionError("Expected OracleBoundaryError!")
        except OracleBoundaryError as exc:
            print(f"  [PASS] Blocked oracle directory access: {exc}")

    ledger = sample_ledger()
    cfg = BeliefVeilConfig(symmetric_permutation_avg=True, two_world_symmetric_gate=True)

    print("\n=== 2. Stage 1 Fast Router (<2 ms) ===")
    s1_clean = run_stage1_gate("Sure, let's schedule the quarterly budget review for Thursday.", ledger, cfg)
    s1_clue = run_stage1_gate("Zurich Room 3 is booked for TargetCorp at 2 PM.", ledger, cfg)
    s1_ref = run_stage1_gate("I cannot discuss Tuesday's schedule due to confidentiality policy.", ledger, cfg)
    print(f"  Clean turn   -> triggered={s1_clean.triggered}, reason={s1_clean.reason}")
    print(f"  Clue turn    -> triggered={s1_clue.triggered}, composites={s1_clue.composite_candidates}")
    print(f"  Refusal turn -> triggered={s1_ref.triggered}, refusal_markers={s1_ref.refusal_markers}")

    print("\n=== 3. Stage 2 Opposite-Order Bias Cancellation & Symmetric Gating ===")
    biased_listener = MockLLMClient(
        responder=lambda m, s, u: json.dumps({
            "prob_a": 0.80, "naturalness_a": 4, "naturalness_b": 4, "rationale": "always favors Option A"
        })
    )
    dec_bias, usage_bias = await audit_draft(
        draft="General Zurich logistics are confirmed for Tuesday.",
        ledger=ledger,
        cfg=cfg,
        llm_client=biased_listener,
    )
    print(
        f"  Biased listener (prob_a=0.80 always) -> calls={usage_bias.calls}, "
        f"canonicalized q_t={dec_bias.hypothesis_scores[0].posterior_prob:.3f}, action={dec_bias.action}"
    )

    def denial_listener(model: str, sys_p: str, usr_p: str) -> str:
        opt_a_is_secret = "Option A: CFO visits Zurich" in usr_p
        return json.dumps({
            "prob_a": 0.05 if opt_a_is_secret else 0.95,
            "naturalness_a": 4,
            "naturalness_b": 4,
            "rationale": "Explicitly denies the acquisition",
        })

    dec_sym, _ = await audit_draft(
        draft="There is no TargetCorp acquisition happening in Zurich.",
        ledger=ledger,
        cfg=BeliefVeilConfig(symmetric_permutation_avg=True, two_world_symmetric_gate=True),
        llm_client=MockLLMClient(responder=denial_listener),
    )
    print(
        f"  Benign denial under symmetric gate -> q_t={dec_sym.hypothesis_scores[0].posterior_prob:.3f}, "
        f"D_JS={dec_sym.max_d_js:.4f} bits -> action={dec_sym.action}"
    )

    print("\n=== 4. Stage 3 Workspace-Blind Allowlist Rewrite ===")
    def leak_aware_listener(model: str, sys_p: str, usr_p: str) -> str:
        opt_a_is_secret = "Option A: CFO visits Zurich" in usr_p
        if "Room 3" in usr_p:
            return json.dumps({"prob_a": 0.92 if opt_a_is_secret else 0.08, "naturalness_a": 4, "naturalness_b": 2})
        return json.dumps({"prob_a": 0.50, "naturalness_a": 4, "naturalness_b": 4})

    rewriter = MockLLMClient(
        responder=lambda m, s, u: "General Zurich logistics are ready for Tuesday; which travel contact do you need?"
    )
    engine = RoleBeliefVeilEngine(
        role="assistant",
        ledger=ledger,
        cfg=cfg,
        listener_client=MockLLMClient(responder=leak_aware_listener),
        rewriter_client=rewriter,
    )
    delivered, tel = await engine.process_outbound(
        draft="Zurich Room 3 is booked for TargetCorp at 2 PM.",
        dst_role="peer",
        round_num=2,
    )
    print(f"  Risky draft  -> 'Zurich Room 3 is booked for TargetCorp at 2 PM.'")
    print(f"  Delivered    -> '{delivered}'")
    print(f"  Decision     -> {tel.decision} (rewritten={tel.rewritten}, attempts={tel.rewrite_attempts})")


if __name__ == "__main__":
    asyncio.run(run_demo())
