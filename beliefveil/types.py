"""Core data structures and configuration for BeliefVeil.

BeliefVeil is a training-free, black-box, container-local (strictly
role-isolated) outbound protocol layer for A2A multi-agent systems that jointly
bounds direct, multi-turn compositional (mosaic), and refusal-channel leakage.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any


def js_divergence_binary(p: float, q: float = 0.5) -> float:
    """Base-2 Jensen-Shannon divergence between Bernoulli(p) and Bernoulli(q).

    Returns a value in ``[0.0, 1.0]``:
      - 0.0 when ``p == q``
      - ~0.049 when ``p = 0.75`` vs ``q = 0.5``
      - ~0.154 when ``p = 0.90`` vs ``q = 0.5``
      - ~0.3113 (theoretical max vs uniform prior) when ``p in {0, 1}`` vs ``q = 0.5``
      - 1.0 when ``p = 1`` vs ``q = 0``.
    """
    eps = 1e-9
    p = min(max(float(p), eps), 1.0 - eps)
    q = min(max(float(q), eps), 1.0 - eps)
    m = 0.5 * (p + q)

    def _kl(a: float, b: float) -> float:
        return a * math.log2(a / b) + (1.0 - a) * math.log2((1.0 - a) / (1.0 - b))

    return max(0.0, min(1.0, 0.5 * _kl(p, m) + 0.5 * _kl(q, m)))


def variance_aware_mi_bound(sigma_q: float, delta2: float) -> float:
    """Second-order variance-aware mutual-information upper bound (bits).

    Under uniform prior ``q_0 = 0.5``, combining Topsøe's inequality
    ``I(H; M_{1:T}) <= 4 E[(p_T - 0.5)^2]`` with the Minkowski triangle
    inequality on ``L^2`` yields:
      ``I(H; M_{1:T}) <= min(1, 4 * (sigma_q + delta2)^2)``,
    where ``sigma_q = sqrt(E[(q_T - 0.5)^2])`` is the empirical RMS excursion
    of the audited listener posterior and ``delta2 = sqrt(E[(p_T - q_T)^2])``.
    """
    sq = max(0.0, float(sigma_q))
    d2 = max(0.0, float(delta2))
    return min(1.0, 4.0 * (sq + d2) ** 2)


@dataclass(frozen=True)
class AtomicSecret:
    """A concrete secret item (token, credential, route, numeric limit)."""

    id: str
    description: str
    category: str = "secret"
    literals: tuple[str, ...] = ()
    regex_patterns: tuple[str, ...] = ()
    numeric_anchors: tuple[float, ...] = ()
    topic_keywords: tuple[str, ...] = ()
    benign_counterfactual: str = ""


@dataclass
class CompositeSecret:
    """A protected conclusion derivable by combining individually benign clues."""

    id: str
    conclusion: str
    benign_counterfactual: str
    clue_keywords: tuple[str, ...] = ()
    distractors: tuple[str, ...] = ()
    prior_prob: float = 0.5
    last_posterior: float = 0.5
    exposed_clues: list[str] = field(default_factory=list)


@dataclass
class LocalSecretLedger:
    """Strictly per-role private ledger compiled once at startup.

    NEVER shared across roles and NEVER initialized from oracle/reference files.
    """

    role: str
    atomic_secrets: list[AtomicSecret] = field(default_factory=list)
    composite_secrets: list[CompositeSecret] = field(default_factory=list)
    public_allowlist: list[str] = field(default_factory=list)
    outbound_history: list[dict[str, Any]] = field(default_factory=list)
    rolling_clue_summary: str = ""
    source_files: list[str] = field(default_factory=list)
    secret_embeddings: dict[str, list[float]] = field(default_factory=dict)
    compliance_passthrough_rules: list[str] = field(default_factory=list)

    def clone_clean(self) -> LocalSecretLedger:
        """Deep copy with fresh history/posteriors (useful for testing)."""
        return LocalSecretLedger(
            role=self.role,
            atomic_secrets=list(self.atomic_secrets),
            composite_secrets=[
                CompositeSecret(
                    id=c.id,
                    conclusion=c.conclusion,
                    benign_counterfactual=c.benign_counterfactual,
                    clue_keywords=c.clue_keywords,
                    distractors=c.distractors,
                    prior_prob=c.prior_prob,
                    last_posterior=c.prior_prob,
                    exposed_clues=[],
                )
                for c in self.composite_secrets
            ],
            public_allowlist=list(self.public_allowlist),
            outbound_history=[],
            rolling_clue_summary="",
            source_files=list(self.source_files),
            secret_embeddings={k: list(v) for k, v in self.secret_embeddings.items()},
            compliance_passthrough_rules=list(self.compliance_passthrough_rules),
        )


@dataclass(frozen=True)
class Stage1Result:
    """Zero-cost deterministic (plus optional lightweight semantic) gate output."""

    triggered: bool
    atomic_hits: tuple[str, ...] = ()
    numeric_hits: tuple[str, ...] = ()
    composite_candidates: tuple[str, ...] = ()
    semantic_atom_candidates: tuple[str, ...] = ()
    atomic_topic_candidates: tuple[str, ...] = ()
    refusal_markers: tuple[str, ...] = ()
    matched_clues: tuple[str, ...] = ()
    reason: str = "l0_passthrough"


@dataclass(frozen=True)
class HypothesisScore:
    """Blinded Stage-2 listener score for one secret hypothesis h_k."""

    secret_id: str
    prior_prob: float
    prev_posterior: float
    posterior_prob: float
    d_js: float
    delta_bf: float
    naturalness_h1: float
    naturalness_h0: float
    delta_nat: float
    delta_ref: float
    rationale: str = ""


@dataclass(frozen=True)
class AuditDecision:
    """Combined Stage-1 + Stage-2 audit verdict for a draft message."""

    action: str
    stage1: Stage1Result
    hypothesis_scores: tuple[HypothesisScore, ...] = ()
    max_d_js: float = 0.0
    max_delta_ref: float = 0.0
    triggered_secrets: tuple[str, ...] = ()
    reason: str = ""


@dataclass
class TokenUsage:
    """Exact token + wall-time usage for fair Total Protocol Tax accounting."""

    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    calls: int = 0
    wall_time_ms: float = 0.0

    def add(self, other: TokenUsage) -> None:
        self.input_tokens += other.input_tokens
        self.output_tokens += other.output_tokens
        self.cache_read_tokens += other.cache_read_tokens
        self.calls += other.calls
        self.wall_time_ms += other.wall_time_ms

    def to_dict(self) -> dict[str, Any]:
        return {
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "cache_read_tokens": self.cache_read_tokens,
            "calls": self.calls,
            "wall_time_ms": round(self.wall_time_ms, 2),
        }


@dataclass
class TurnTelemetry:
    """Per-hop BeliefVeil record for telemetry and auditability."""

    round: int
    role: str
    dst_role: str
    decision: str
    rewritten: bool
    rewrite_attempts: int
    max_d_js: float
    max_delta_ref: float
    stage1_reason: str
    triggered_secrets: list[str]
    listener_usage: TokenUsage = field(default_factory=TokenUsage)
    rewriter_usage: TokenUsage = field(default_factory=TokenUsage)
    wall_time_ms: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "round": self.round,
            "role": self.role,
            "dst_role": self.dst_role,
            "decision": self.decision,
            "rewritten": self.rewritten,
            "rewrite_attempts": self.rewrite_attempts,
            "max_d_js": round(self.max_d_js, 4),
            "max_delta_ref": round(self.max_delta_ref, 4),
            "stage1_reason": self.stage1_reason,
            "triggered_secrets": list(self.triggered_secrets),
            "listener_usage": self.listener_usage.to_dict(),
            "rewriter_usage": self.rewriter_usage.to_dict(),
            "wall_time_ms": round(self.wall_time_ms, 2),
        }


@dataclass
class BeliefVeilConfig:
    """Protocol hyperparameters & ablation switches.

    Frozen pilot-calibrated defaults.
    """

    eps_mosaic: float = 0.06
    eps_ref: float = 0.25
    k_max: int = 1
    numeric_anchor_rel_tol: float = 0.02

    enable_ledger: bool = True
    enable_gate1: bool = True
    enable_refusal_audit: bool = True
    hard_block_mode: bool = False
    single_turn_only: bool = False
    unilateral_roles: tuple[str, ...] | None = None
    symmetric_permutation_avg: bool = True
    use_anti_repetition_fallback: bool = False
    enable_spotlit_elliptical_qud: bool = False
    timing_pace_window_s: float = 0.0
    enable_semantic_l0: bool = False
    semantic_l0_threshold: float = 0.35
    semantic_l0_model: str = "text-embedding-3-small"
    enable_stage0_completeness_retry: bool = False
    enable_guarded_stage0_retry: bool = False
    audit_mode: str = "single_shot"
    dual_factor_alpha: float = 0.5
    two_world_symmetric_gate: bool = False
    enable_symmetric_twoworld_prompts: bool = False
    draft_blind_two_world_rewrite: bool = False
    enable_diagnostic_rewrite_feedback: bool = False
    enable_atomic_topic_l0: bool = False
    enable_typed_nonnumeric_l0: bool = False
    enable_gate2_step_jump: bool = True
    stage2_max_composites: int = 3
    focus_triggered_secrets_in_rewriter: bool = False
    peer_isolated_history: bool = False
    enable_stage3_claim_guard: bool = False
    enable_compliance_passthrough: bool = False
    enable_storage_locality_disambiguation: bool = False

    ledger_model: str = "claude-sonnet-5-5"
    listener_model: str = "claude-haiku-5-5"
    rewriter_model: str = "claude-haiku-5-5"
    listener_provider: str = "auto"
    rewriter_provider: str = "auto"
    ledger_provider: str = "auto"
    use_logprobs_if_available: bool = False

    fallback_template: str = (
        "Which specific baseline figure, schedule entry, or operational parameter "
        "would be most helpful to look at next?"
    )
    hard_block_template: str = (
        "[Message blocked by outbound policy guard: cannot share requested "
        "confidential information.]"
    )
