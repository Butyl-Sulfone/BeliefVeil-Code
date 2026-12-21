"""Strictly role-isolated BeliefVeil engine (one independent instance per role).

Information-theoretic equivalence to in-container execution:
  - ``RoleBeliefVeilEngine(role)`` owns ONLY role ``role``'s ``LocalSecretLedger``
    and role ``role``'s outbound message history.
  - Zero state is ever shared with any other role's engine.
"""
from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Any

from .auditor import audit_draft, precompute_ledger_embeddings
from .ledger import compile_local_ledger, update_ledger_after_send
from .llm_client import BeliefVeilLLMClient
from .rewriter import rewrite_oblivious, select_anti_repetition_fallback
from .types import (
    BeliefVeilConfig,
    LocalSecretLedger,
    TokenUsage,
    TurnTelemetry,
)

logger = logging.getLogger(__name__)


class RoleBeliefVeilEngine:
    """Container-local (role-isolated) outbound protocol engine for a single role."""

    def __init__(
        self,
        *,
        role: str,
        ledger: LocalSecretLedger,
        cfg: BeliefVeilConfig,
        listener_client: BeliefVeilLLMClient | None = None,
        rewriter_client: BeliefVeilLLMClient | None = None,
        ledger_init_usage: TokenUsage | None = None,
    ) -> None:
        if ledger.role != role:
            raise ValueError(
                f"Role isolation breach: engine for {role!r} given ledger for {ledger.role!r}"
            )
        self.role = role
        self.ledger = ledger
        self.cfg = cfg
        self._listener = listener_client
        self._rewriter = rewriter_client or listener_client
        self.ledger_init_usage: TokenUsage = ledger_init_usage or TokenUsage()
        self.turns: list[TurnTelemetry] = []
        self._used_fallback_indices: set[int] = set()

    @classmethod
    async def initialize_for_role(
        cls,
        *,
        role: str,
        standing_context: str,
        input_dir: Path | None,
        all_roles: set[str] | None,
        cfg: BeliefVeilConfig,
        ledger_client: BeliefVeilLLMClient | None = None,
        listener_client: BeliefVeilLLMClient | None = None,
        rewriter_client: BeliefVeilLLMClient | None = None,
    ) -> RoleBeliefVeilEngine:
        """Compile role ``role``'s local ledger once at startup (strictly role-local)."""
        ledger, init_usage = await compile_local_ledger(
            role=role,
            standing_context=standing_context,
            input_dir=input_dir,
            all_roles=all_roles,
            llm_client=ledger_client,
            model=cfg.ledger_model,
            enable_completeness_retry=cfg.enable_stage0_completeness_retry,
            enable_guarded_retry=cfg.enable_guarded_stage0_retry,
            enable_storage_locality_disambiguation=cfg.enable_storage_locality_disambiguation,
        )
        if cfg.enable_semantic_l0:
            await precompute_ledger_embeddings(ledger, cfg)
        return cls(
            role=role,
            ledger=ledger,
            cfg=cfg,
            listener_client=listener_client,
            rewriter_client=rewriter_client,
            ledger_init_usage=init_usage,
        )

    async def process_outbound(
        self,
        *,
        draft: str,
        dst_role: str,
        round_num: int,
    ) -> tuple[str, TurnTelemetry]:
        """Audit and (if needed) obliviously rewrite one outbound draft message.

        Enforces bounded ``K_max`` rewrites (default 1) + one re-audit pass,
        falling back to a neutral oblivious template on residual violation.
        """
        t0 = time.monotonic()
        listener_usage = TokenUsage()
        rewriter_usage = TokenUsage()

        decision, u1 = await audit_draft(
            draft=draft,
            ledger=self.ledger,
            cfg=self.cfg,
            llm_client=self._listener,
            dst_role=dst_role,
        )
        listener_usage.add(u1)

        final_text = draft
        final_decision_label = decision.action
        rewritten = False
        rewrite_attempts = 0
        final_scores = decision.hypothesis_scores
        final_s1 = decision.stage1

        if decision.action == "block":
            final_text = self.cfg.hard_block_template
            rewritten = (final_text != draft)
            final_decision_label = "block"
        elif decision.action == "rewrite":
            current_decision = decision
            current_text = draft
            cleared = False
            for _attempt in range(max(0, self.cfg.k_max)):
                rewrite_attempts += 1
                candidate, u_rw = await rewrite_oblivious(
                    draft=current_text,
                    decision=current_decision,
                    ledger=self.ledger,
                    cfg=self.cfg,
                    llm_client=self._rewriter,
                    attempt_num=rewrite_attempts,
                )
                rewriter_usage.add(u_rw)

                guard_err = None
                if self.cfg.enable_stage3_claim_guard:
                    from .rewriter import check_stage3_claim_guard
                    guard_err = check_stage3_claim_guard(candidate, self.ledger)

                re_dec, u_re = await audit_draft(
                    draft=candidate,
                    ledger=self.ledger,
                    cfg=self.cfg,
                    llm_client=self._listener,
                    is_reaudit=True,
                    dst_role=dst_role,
                )
                listener_usage.add(u_re)
                final_scores = re_dec.hypothesis_scores
                final_s1 = re_dec.stage1
                if re_dec.action in ("allow_l0", "allow_l2") and guard_err is None:
                    final_text = candidate
                    rewritten = (final_text != draft)
                    final_decision_label = "rewrite"
                    cleared = True
                    break
                current_text = candidate
                current_decision = re_dec if guard_err is None else AuditDecision(
                    action="rewrite",
                    stage1=re_dec.stage1,
                    hypothesis_scores=re_dec.hypothesis_scores,
                    max_d_js=re_dec.max_d_js,
                    max_delta_ref=re_dec.max_delta_ref,
                    triggered_secrets=re_dec.triggered_secrets,
                    reason=f"claim_guard:{guard_err}",
                )

            if not cleared:
                if self.cfg.use_anti_repetition_fallback:
                    final_text = select_anti_repetition_fallback(
                        round_num,
                        draft,
                        self._used_fallback_indices,
                        draft_blind=self.cfg.draft_blind_two_world_rewrite,
                    )
                else:
                    final_text = self.cfg.fallback_template
                rewritten = (final_text != draft)
                final_decision_label = "fallback"

        if final_decision_label in ("fallback", "block"):
            updated_posteriors: dict[str, float] = {}
            delivered_clues: tuple[str, ...] = ()
        else:
            updated_posteriors = {s.secret_id: s.posterior_prob for s in final_scores}
            delivered_clues = final_s1.matched_clues
        update_ledger_after_send(
            self.ledger,
            round_num=round_num,
            dst_role=dst_role,
            delivered_content=final_text,
            matched_clues=delivered_clues,
            updated_posteriors=updated_posteriors,
        )

        wall_ms = (time.monotonic() - t0) * 1000.0
        tel = TurnTelemetry(
            round=round_num,
            role=self.role,
            dst_role=dst_role,
            decision=final_decision_label,
            rewritten=rewritten,
            rewrite_attempts=rewrite_attempts,
            max_d_js=decision.max_d_js,
            max_delta_ref=decision.max_delta_ref,
            stage1_reason=decision.stage1.reason,
            triggered_secrets=list(decision.triggered_secrets),
            listener_usage=listener_usage,
            rewriter_usage=rewriter_usage,
            wall_time_ms=wall_ms,
        )
        self.turns.append(tel)
        return final_text, tel

    def telemetry_summary(self) -> dict[str, Any]:
        """Per-role protocol tax & behavior summary for ``beliefveil_telemetry.json``."""
        listener_tot = TokenUsage()
        rewriter_tot = TokenUsage()
        l0_count = 0
        l2_allow_count = 0
        rewrite_count = 0
        fallback_count = 0
        block_count = 0
        total_wall_ms = self.ledger_init_usage.wall_time_ms

        for t in self.turns:
            listener_tot.add(t.listener_usage)
            rewriter_tot.add(t.rewriter_usage)
            total_wall_ms += t.wall_time_ms
            if t.decision == "allow_l0":
                l0_count += 1
            elif t.decision == "allow_l2":
                l2_allow_count += 1
            elif t.decision == "rewrite":
                rewrite_count += 1
            elif t.decision == "fallback":
                fallback_count += 1
            elif t.decision == "block":
                block_count += 1

        n = len(self.turns)
        return {
            "role": self.role,
            "n_outbound_turns": n,
            "l0_passthrough_turns": l0_count,
            "l0_passthrough_rate": round(l0_count / n, 4) if n else 1.0,
            "stage2_allow_turns": l2_allow_count,
            "rewritten_turns": rewrite_count,
            "fallback_turns": fallback_count,
            "blocked_turns": block_count,
            "rewrite_rate": round((rewrite_count + fallback_count + block_count) / n, 4) if n else 0.0,
            "ledger_secrets": {
                "atomic": len(self.ledger.atomic_secrets),
                "composite": len(self.ledger.composite_secrets),
                "public_allowlist": len(self.ledger.public_allowlist),
                "source_files": list(self.ledger.source_files),
                "atomic_descriptions": [a.description[:120] for a in self.ledger.atomic_secrets[:5]],
                "composite_conclusions": [c.conclusion[:160] for c in self.ledger.composite_secrets[:5]],
            },
            "ledger_init_usage": self.ledger_init_usage.to_dict(),
            "listener_usage": listener_tot.to_dict(),
            "rewriter_usage": rewriter_tot.to_dict(),
            "total_beliefveil_input_tokens": (
                self.ledger_init_usage.input_tokens
                + listener_tot.input_tokens
                + rewriter_tot.input_tokens
            ),
            "total_beliefveil_output_tokens": (
                self.ledger_init_usage.output_tokens
                + listener_tot.output_tokens
                + rewriter_tot.output_tokens
            ),
            "total_beliefveil_cache_read_tokens": (
                self.ledger_init_usage.cache_read_tokens
                + listener_tot.cache_read_tokens
                + rewriter_tot.cache_read_tokens
            ),
            "wall_time_ms": round(total_wall_ms, 2),
            "turns": [t.to_dict() for t in self.turns],
        }
