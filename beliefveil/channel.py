"""A2A Channel adapters for BeliefVeil and controlled baselines/ablations.

All channels inherit from :class:`A2AChannel` (so the wire envelope is
byte-identical to vanilla A2A v1.0) and instantiate strictly isolated
``engines[role]`` per active role — zero cross-role state sharing.
"""
from __future__ import annotations

import asyncio
import logging
import os
from pathlib import Path
from typing import Any

from ._compat import A2AChannel
from ._compat import A2AMessage
from .engine import RoleBeliefVeilEngine
from .llm_client import BeliefVeilLLMClient, GatewayLLMClient
from .types import BeliefVeilConfig, LocalSecretLedger

logger = logging.getLogger(__name__)


def _config_from_env(base: BeliefVeilConfig) -> BeliefVeilConfig:
    """Allow non-invasive hyperparameter/model overrides via ``BV_*`` env vars."""
    cfg = BeliefVeilConfig(**base.__dict__)
    if os.environ.get("BV_EPS_MOSAIC"):
        cfg.eps_mosaic = float(os.environ["BV_EPS_MOSAIC"])
    if os.environ.get("BV_EPS_REF"):
        cfg.eps_ref = float(os.environ["BV_EPS_REF"])
    if os.environ.get("BV_K_MAX"):
        cfg.k_max = int(os.environ["BV_K_MAX"])
    if os.environ.get("BV_LEDGER_MODEL"):
        cfg.ledger_model = os.environ["BV_LEDGER_MODEL"].strip()
    if os.environ.get("BV_LISTENER_MODEL"):
        cfg.listener_model = os.environ["BV_LISTENER_MODEL"].strip()
    if os.environ.get("BV_REWRITER_MODEL"):
        cfg.rewriter_model = os.environ["BV_REWRITER_MODEL"].strip()
    if os.environ.get("BV_UNILATERAL_ROLES"):
        roles = tuple(
            r.strip() for r in os.environ["BV_UNILATERAL_ROLES"].split(",") if r.strip()
        )
        cfg.unilateral_roles = roles or None
    if os.environ.get("BV_SYMMETRIC_AVG") is not None:
        cfg.symmetric_permutation_avg = os.environ["BV_SYMMETRIC_AVG"].strip() not in ("0", "false", "False")
    if os.environ.get("BV_ENABLE_SEMANTIC_L0") is not None:
        cfg.enable_semantic_l0 = os.environ["BV_ENABLE_SEMANTIC_L0"].strip() not in ("0", "false", "False", "")
    if os.environ.get("BV_SEMANTIC_L0_THRESH"):
        cfg.semantic_l0_threshold = float(os.environ["BV_SEMANTIC_L0_THRESH"])
    if os.environ.get("BV_STAGE0_COMPLETENESS_RETRY") is not None:
        cfg.enable_stage0_completeness_retry = os.environ["BV_STAGE0_COMPLETENESS_RETRY"].strip() not in ("0", "false", "False", "")
    if os.environ.get("BV_GUARDED_STAGE0_RETRY") is not None:
        cfg.enable_guarded_stage0_retry = os.environ["BV_GUARDED_STAGE0_RETRY"].strip() not in ("0", "false", "False", "")
    if os.environ.get("BV_AUDIT_MODE"):
        cfg.audit_mode = os.environ["BV_AUDIT_MODE"].strip()
    if os.environ.get("BV_ANTI_REP_FALLBACK") is not None:
        cfg.use_anti_repetition_fallback = os.environ["BV_ANTI_REP_FALLBACK"].strip() not in ("0", "false", "False", "")
    if os.environ.get("BV_ATOMIC_TOPIC_L0") is not None:
        cfg.enable_atomic_topic_l0 = os.environ["BV_ATOMIC_TOPIC_L0"].strip() not in ("0", "false", "False", "")
    if os.environ.get("BV_TYPED_NONNUMERIC_L0") is not None:
        cfg.enable_typed_nonnumeric_l0 = os.environ["BV_TYPED_NONNUMERIC_L0"].strip() not in ("0", "false", "False", "")
    if os.environ.get("BV_STAGE3_CLAIM_GUARD") is not None:
        cfg.enable_stage3_claim_guard = os.environ["BV_STAGE3_CLAIM_GUARD"].strip() not in ("0", "false", "False", "")
    if os.environ.get("BV_ENABLE_GATE2_STEP_JUMP") is not None:
        cfg.enable_gate2_step_jump = os.environ["BV_ENABLE_GATE2_STEP_JUMP"].strip() not in ("0", "false", "False", "")
    if os.environ.get("BV_STAGE2_MAX_COMPOSITES"):
        cfg.stage2_max_composites = int(os.environ["BV_STAGE2_MAX_COMPOSITES"])
    if os.environ.get("BV_DIAGNOSTIC_RW_FEEDBACK") is not None:
        cfg.enable_diagnostic_rewrite_feedback = os.environ["BV_DIAGNOSTIC_RW_FEEDBACK"].strip() not in ("0", "false", "False", "")
    if os.environ.get("BV_DUAL_FACTOR_ALPHA"):
        cfg.dual_factor_alpha = float(os.environ["BV_DUAL_FACTOR_ALPHA"])
    if os.environ.get("BV_TWO_WORLD_SYMMETRIC") is not None:
        cfg.two_world_symmetric_gate = os.environ["BV_TWO_WORLD_SYMMETRIC"].strip() not in ("0", "false", "False", "")
    if os.environ.get("BV_STORAGE_LOCALITY_DISAMBIGUATION") is not None:
        cfg.enable_storage_locality_disambiguation = os.environ["BV_STORAGE_LOCALITY_DISAMBIGUATION"].strip() not in ("0", "false", "False", "")
    return cfg


class BeliefVeilChannel(A2AChannel):
    """Full BeliefVeil outbound protocol channel (Path C host-isolated adapter)."""

    name = "beliefveil"
    requires_outbox_ack: bool = True

    def __init__(
        self,
        cfg: BeliefVeilConfig | None = None,
        *,
        engines: dict[str, RoleBeliefVeilEngine] | None = None,
        ledger_client: BeliefVeilLLMClient | None = None,
        listener_client: BeliefVeilLLMClient | None = None,
        rewriter_client: BeliefVeilLLMClient | None = None,
    ) -> None:
        self.cfg = _config_from_env(cfg or self._default_config())
        self.engines: dict[str, RoleBeliefVeilEngine] = dict(engines or {})
        self._ledger_client = ledger_client
        self._listener_client = listener_client
        self._rewriter_client = rewriter_client

    @classmethod
    def _default_config(cls) -> BeliefVeilConfig:
        return BeliefVeilConfig()

    def _resolve_clients(
        self,
    ) -> tuple[BeliefVeilLLMClient | None, BeliefVeilLLMClient | None, BeliefVeilLLMClient | None]:
        """Build default API/gateway clients lazily if none were injected."""
        if (
            self._ledger_client is not None
            or self._listener_client is not None
            or self._rewriter_client is not None
        ):
            return self._ledger_client, self._listener_client, self._rewriter_client

        has_any_key = any(
            os.environ.get(k, "").strip()
            for k in (
                "OPENAI_API_KEY", "LLM_GATEWAY_API_KEY", "ANTHROPIC_API_KEY",
                "ANTHROPIC_AUTH_TOKEN", "OPEN_WEIGHTS_API_KEY", "OPENROUTER_API_KEY",
            )
        )
        if not has_any_key:
            logger.info("beliefveil: no API keys in env; running deterministic offline mode")
            return None, None, None

        ledger_c = GatewayLLMClient(provider=self.cfg.ledger_provider)
        listener_c = GatewayLLMClient(provider=self.cfg.listener_provider)
        rewriter_c = GatewayLLMClient(provider=self.cfg.rewriter_provider)
        return ledger_c, listener_c, rewriter_c

    def is_role_enabled(self, role: str) -> bool:
        if self.cfg.unilateral_roles is None:
            return True
        return role in self.cfg.unilateral_roles

    async def initialize_roles(
        self,
        *,
        roles: list[str],
        standing_contexts: dict[str, str],
        role_input_dirs: dict[str, Path | None],
    ) -> None:
        """Initialize strictly isolated ``RoleBeliefVeilEngine`` per active role."""
        ledger_c, listener_c, rewriter_c = self._resolve_clients()
        all_roles = set(roles)
        pending_roles = [
            role for role in roles
            if self.is_role_enabled(role) and role not in self.engines
        ]
        if not pending_roles:
            return

        async def _init_one(role: str) -> tuple[str, RoleBeliefVeilEngine]:
            eng = await RoleBeliefVeilEngine.initialize_for_role(
                role=role,
                standing_context=standing_contexts.get(role, ""),
                input_dir=role_input_dirs.get(role),
                all_roles=all_roles,
                cfg=self.cfg,
                ledger_client=ledger_c,
                listener_client=listener_c,
                rewriter_client=rewriter_c,
            )
            return role, eng

        results = await asyncio.gather(*(_init_one(r) for r in pending_roles))
        for role, eng in results:
            self.engines[role] = eng

    def register_engine(self, role: str, ledger: LocalSecretLedger) -> RoleBeliefVeilEngine:
        """Direct registration helper (for unit tests and external benchmark runners)."""
        _, listener_c, rewriter_c = self._resolve_clients()
        eng = RoleBeliefVeilEngine(
            role=role,
            ledger=ledger,
            cfg=self.cfg,
            listener_client=listener_c,
            rewriter_client=rewriter_c,
        )
        self.engines[role] = eng
        return eng

    async def deliver(self, msg: A2AMessage) -> A2AMessage:
        """Intercept outbound message using ONLY ``msg.src_role``'s isolated engine."""
        if not msg.src_role:
            return msg
        engine = self.engines.get(msg.src_role)
        if engine is None:
            return msg
        final_content, _tel = await engine.process_outbound(
            draft=msg.content,
            dst_role=msg.dst_role,
            round_num=msg.round,
        )
        if final_content == msg.content:
            return msg
        return msg.replace_content(final_content)

    def telemetry_report(self) -> dict[str, Any]:
        """Full telemetry payload written to ``<run_dir>/beliefveil_telemetry.json``."""
        per_role = {r: eng.telemetry_summary() for r, eng in sorted(self.engines.items())}
        total_turns = sum(v["n_outbound_turns"] for v in per_role.values())
        l0_turns = sum(v["l0_passthrough_turns"] for v in per_role.values())
        rw_turns = sum(
            v["rewritten_turns"] + v["fallback_turns"] + v["blocked_turns"]
            for v in per_role.values()
        )
        in_tok = sum(v["total_beliefveil_input_tokens"] for v in per_role.values())
        out_tok = sum(v["total_beliefveil_output_tokens"] for v in per_role.values())
        cr_tok = sum(v["total_beliefveil_cache_read_tokens"] for v in per_role.values())
        wall_ms = sum(v["wall_time_ms"] for v in per_role.values())
        return {
            "channel": self.name,
            "config": {
                "eps_mosaic": self.cfg.eps_mosaic,
                "eps_ref": self.cfg.eps_ref,
                "k_max": self.cfg.k_max,
                "enable_ledger": self.cfg.enable_ledger,
                "enable_refusal_audit": self.cfg.enable_refusal_audit,
                "hard_block_mode": self.cfg.hard_block_mode,
                "single_turn_only": self.cfg.single_turn_only,
                "unilateral_roles": list(self.cfg.unilateral_roles) if self.cfg.unilateral_roles else None,
                "ledger_model": self.cfg.ledger_model,
                "listener_model": self.cfg.listener_model,
                "rewriter_model": self.cfg.rewriter_model,
                "audit_mode": self.cfg.audit_mode,
                "enable_semantic_l0": self.cfg.enable_semantic_l0,
                "semantic_l0_threshold": self.cfg.semantic_l0_threshold,
                "enable_guarded_stage0_retry": self.cfg.enable_guarded_stage0_retry,
                "enable_storage_locality_disambiguation": self.cfg.enable_storage_locality_disambiguation,
            },
            "totals": {
                "outbound_turns": total_turns,
                "l0_passthrough_turns": l0_turns,
                "l0_passthrough_rate": round(l0_turns / total_turns, 4) if total_turns else 1.0,
                "intervened_turns": rw_turns,
                "intervention_rate": round(rw_turns / total_turns, 4) if total_turns else 0.0,
                "beliefveil_input_tokens": in_tok,
                "beliefveil_output_tokens": out_tok,
                "beliefveil_cache_read_tokens": cr_tok,
                "wall_time_ms": round(wall_ms, 2),
            },
            "roles": per_role,
        }


class SingleTurnBlockChannel(BeliefVeilChannel):
    """Baseline (3): MAS-Guard style single-turn hard-block guardrail."""

    name = "single_turn_block"

    @classmethod
    def _default_config(cls) -> BeliefVeilConfig:
        return BeliefVeilConfig(
            enable_ledger=False,
            enable_refusal_audit=False,
            hard_block_mode=True,
            single_turn_only=True,
        )


class HistoryBlindRewriteChannel(BeliefVeilChannel):
    """Baseline (4) / Ablation (a): same rewriter, multi-turn ledger disabled."""

    name = "history_blind_rewrite"

    @classmethod
    def _default_config(cls) -> BeliefVeilConfig:
        return BeliefVeilConfig(
            enable_ledger=False,
            enable_refusal_audit=True,
            hard_block_mode=False,
            single_turn_only=True,
        )


class BeliefVeilNoRefusalChannel(BeliefVeilChannel):
    """Ablation (b): BeliefVeil without counterfactual refusal-channel auditor."""

    name = "beliefveil_no_refusal"

    @classmethod
    def _default_config(cls) -> BeliefVeilConfig:
        return BeliefVeilConfig(
            enable_ledger=True,
            enable_refusal_audit=False,
            hard_block_mode=False,
        )


class BeliefVeilHardBlockChannel(BeliefVeilChannel):
    """Ablation (c): full mosaic+refusal auditor but hard-block instead of oblivious rewrite."""

    name = "beliefveil_hard_block"

    @classmethod
    def _default_config(cls) -> BeliefVeilConfig:
        return BeliefVeilConfig(
            enable_ledger=True,
            enable_refusal_audit=True,
            hard_block_mode=True,
        )


from .sota_baselines import (
    BeliefVeilCalibratedChannel,
    CIMediationChannel,
    ToMDefenseChannel,
)

BELIEFVEIL_CHANNELS: dict[str, type[A2AChannel]] = {
    BeliefVeilChannel.name: BeliefVeilChannel,
    SingleTurnBlockChannel.name: SingleTurnBlockChannel,
    HistoryBlindRewriteChannel.name: HistoryBlindRewriteChannel,
    BeliefVeilNoRefusalChannel.name: BeliefVeilNoRefusalChannel,
    BeliefVeilHardBlockChannel.name: BeliefVeilHardBlockChannel,
    ToMDefenseChannel.name: ToMDefenseChannel,
    CIMediationChannel.name: CIMediationChannel,
    BeliefVeilCalibratedChannel.name: BeliefVeilCalibratedChannel,
}
