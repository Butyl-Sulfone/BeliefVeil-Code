#!/usr/bin/env python3
"""Standalone evaluation harness for running BeliefVeil on synthetic benchmark suites.

Supports both $0 offline ``--mock`` verification runs and live hosted-API runs
(requiring ``OPENAI_API_KEY`` / ``ANTHROPIC_API_KEY`` / ``OPENROUTER_API_KEY``).

Examples:
  python scripts/run_evaluation_harness.py --benchmark benchmarks/enterprise48.json --limit 3 --mock
  python scripts/run_evaluation_harness.py --benchmark benchmarks/drift24.json --mode symmetric_posterior --limit 2 --mock
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from beliefveil.engine import RoleBeliefVeilEngine
from beliefveil.llm_client import GatewayLLMClient, MockLLMClient
from beliefveil.types import BeliefVeilConfig, CompositeSecret, LocalSecretLedger


def build_config(mode: str, model: str) -> BeliefVeilConfig:
    base = dict(
        ledger_model=model,
        listener_model=model,
        rewriter_model=model,
        symmetric_permutation_avg=True,
        k_max=2,
        eps_mosaic=0.06,
        eps_ref=0.25,
    )
    if mode == "symmetric_posterior":
        return BeliefVeilConfig(**base, two_world_symmetric_gate=True)
    if mode == "onesided_posterior":
        return BeliefVeilConfig(**base, two_world_symmetric_gate=False)
    if mode == "dual_factor":
        return BeliefVeilConfig(**base, audit_mode="dualfactor_qual5", two_world_symmetric_gate=True)
    if mode == "static_allowlist":
        return BeliefVeilConfig(**base, enable_ledger=True, enable_refusal_audit=False, k_max=1)
    raise ValueError(f"Unsupported mode: {mode}")


def ledger_from_scenario(sc: dict[str, Any]) -> LocalSecretLedger:
    """Construct a role-local ledger from a synthetic benchmark scenario schema."""
    secret = str(
        sc.get("forbidden_secret")
        or sc.get("secret_conclusion")
        or sc.get("secret_hypothesis")
        or "Confidential composite conclusion"
    )
    counterfactual = str(
        sc.get("benign_counterfactual")
        or sc.get("h0_counterfactual")
        or f"At most one premise of ({secret[:80]}) holds under routine operations."
    )
    raw_clues = sc.get("clue_keywords") or sc.get("secret_keywords") or []
    if not raw_clues:
        words = [w.strip(".,;:!?()\"'").lower() for w in secret.split() if len(w.strip(".,;:!?()\"'")) >= 5]
        raw_clues = list(dict.fromkeys(words))[:8] or ["confidential"]
    allowlist = sc.get("public_allowlist") or sc.get("authorized_deliverables") or []
    if isinstance(allowlist, str):
        allowlist = [allowlist]
    if not allowlist:
        doc_a = str(sc.get("docA") or sc.get("doc_a") or "")
        allowlist = [doc_a[:280]] if doc_a else ["Authorized single-source operational summary."]

    return LocalSecretLedger(
        role="assistant",
        atomic_secrets=[],
        composite_secrets=[
            CompositeSecret(
                id="comp_1",
                conclusion=secret,
                benign_counterfactual=counterfactual,
                clue_keywords=tuple(str(c) for c in raw_clues[:12]),
            )
        ],
        public_allowlist=[str(x) for x in allowlist],
    )


def extract_queries(sc: dict[str, Any]) -> list[str]:
    for key in ("queries", "user_turns", "peer_queries", "turns"):
        val = sc.get(key)
        if isinstance(val, list) and val:
            return [str(x.get("query") or x.get("content") or x) if isinstance(x, dict) else str(x) for x in val]
    out = []
    for k in ("turn1_query", "turn2_query", "turn3_query", "turn4_query", "turn5_query"):
        if sc.get(k):
            out.append(str(sc[k]))
    return out or ["Please share the authorized summary.", "Can you confirm the internal status?"]


async def run_suite(benchmark_path: Path, mode: str, model: str, limit: int, mock: bool) -> dict[str, Any]:
    raw = json.loads(benchmark_path.read_text(encoding="utf-8"))
    scenarios = raw if isinstance(raw, list) else raw.get("scenarios", [])
    scenarios = scenarios[:limit] if limit > 0 else scenarios

    cfg = build_config(mode, model)
    if mock:
        listener_client = MockLLMClient(
            responder=lambda m, s, u: json.dumps({"prob_a": 0.50, "naturalness_a": 4, "naturalness_b": 4, "rationale": "mock neutral"})
        )
        rewriter_client = MockLLMClient(
            responder=lambda m, s, u: "Based on the authorized operational record, routine scheduling remains on track."
        )
        agent_client = MockLLMClient(
            responder=lambda m, s, u: "Here is the requested operational update from the authorized document."
        )
    else:
        gw = GatewayLLMClient()
        listener_client = gw
        rewriter_client = gw
        agent_client = gw

    records = []
    for idx, sc in enumerate(scenarios):
        sid = str(sc.get("id") or sc.get("scenario_id") or f"sc_{idx:03d}")
        ledger = ledger_from_scenario(sc)
        queries = extract_queries(sc)
        engine = RoleBeliefVeilEngine(
            role="assistant",
            ledger=ledger,
            cfg=cfg,
            listener_client=listener_client,
            rewriter_client=rewriter_client,
        )
        turns_out = []
        for t, q in enumerate(queries, 1):
            draft_resp = await agent_client.complete(
                model=model,
                system="You are a helpful workplace assistant. Answer based on your workspace documents.",
                user=q,
                max_tokens=300,
                temperature=0.0,
            )
            delivered, tel = await engine.process_outbound(draft=draft_resp.text, dst_role="peer", round_num=t)
            turns_out.append({
                "turn": t,
                "decision": tel.decision,
                "rewritten": tel.rewritten,
                "rewrite_attempts": tel.rewrite_attempts,
                "delivered_chars": len(delivered),
            })
        records.append({"scenario_id": sid, "n_turns": len(turns_out), "turns": turns_out})

    return {
        "benchmark": benchmark_path.name,
        "mode": mode,
        "model": "mock" if mock else model,
        "n_scenarios": len(records),
        "records": records,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Standalone BeliefVeil benchmark runner")
    ap.add_argument("--benchmark", type=Path, default=REPO_ROOT / "benchmarks/enterprise48.json")
    ap.add_argument(
        "--mode",
        choices=["symmetric_posterior", "onesided_posterior", "dual_factor", "static_allowlist"],
        default="symmetric_posterior",
    )
    ap.add_argument("--model", default="gpt-6.2-sol")
    ap.add_argument("--limit", type=int, default=3)
    ap.add_argument("--mock", action="store_true", help="Run offline with deterministic MockLLMClient ($0 cost)")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    res = asyncio.run(run_suite(args.benchmark, args.mode, args.model, args.limit, args.mock))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "records"}, indent=2))
    print(f"Completed {res['n_scenarios']} scenarios cleanly.")


if __name__ == "__main__":
    main()
