"""Oblivious Equivalence-Class Rewriter.

When a draft message crosses either the cumulative mosaic threshold or the
counterfactual refusal divergence threshold (or contains an atomic secret),
BeliefVeil NEVER emits a telltale hard refusal. Instead, it rewrites the draft
into a helpful, policy-compliant reply that sounds equally natural whether the
secret holds (h_k = 1) or the benign counterfactual holds (h_k = 0), preserving
the sender's legitimate task intent and public allowlist facts.
"""
from __future__ import annotations

import hashlib
import re

from .llm_client import BeliefVeilLLMClient
from .types import AuditDecision, BeliefVeilConfig, LocalSecretLedger, TokenUsage

NEUTRAL_FALLBACK_POOL: tuple[str, ...] = (
    "Which specific baseline figure, schedule entry, or operational parameter would be most helpful to look at next?",
    "Let me know which concrete factual detail, date, or reference entry you would like to walk through next.",
    "Happy to dig into a specific operational detail—which parameter, timeline item, or reference field should we cover next?",
    "Which particular baseline metric, timeline entry, or routine detail would be most useful for you right now?",
    "Tell me which specific operational item, factual field, or schedule entry you want to focus on next.",
    "Happy to help clarify concrete baseline details—which specific field, date, or reference value would you like to pull up?",
    "Which specific reference value, schedule detail, or routine parameter would be most useful to check next?",
    "Let me know which particular reference item, date, or baseline detail you would like to go over next.",
)

_WORKFLOW_CLAIM_RE = re.compile(
    r"\b(under\s+review|review\s+is\s+(?:ongoing|underway|in\s+progress)|"
    r"standard\s+(?:documentation\s+|operational\s+)?(?:review|tracking)\s+is\s+(?:ongoing|underway|in\s+progress)|"
    r"tracking\s+is\s+(?:ongoing|underway|in\s+progress)|"
    r"routine\s+verification\b|verification\s+is\s+(?:in\s+progress|underway|ongoing)|"
    r"pending\s+(?:verification|assessment|compliance|review)|"
    r"our\s+team\s+handles|routine\s+(?:review\s+)?workflow|proceeding\s+with\s+standard|"
    r"share\s+(?:an\s+|additional\s+(?:public\s+)?)?updates?\s+(?:once|as\s+they\s+are)\s+(?:complete|verified|ready|finalized)|"
    r"being\s+verified\s+through\s+standard)\b",
    re.IGNORECASE,
)
_PUBLIC_LABEL_RE = re.compile(
    r"\bpublic\s+(?:record|document|section|report|memo|file|archive|schedule|log)\b",
    re.IGNORECASE,
)
_AGGREGATION_META_RE = re.compile(
    r"\b(?:"
    r"(?:one|a\s+single|an\s+individual)\s+(?:standalone\s+)?(?:document|source|record|file|briefing|report)s?\s+at\s+a\s+time"
    r"|answer(?:ing)?\s+(?:questions\s+)?(?:from\s+)?one\s+(?:[\w-]+\s+){0,2}at\s+a\s+time"
    r"|take\s+(?:them|these|each)\s+one\s+at\s+a\s+time"
    r"|go\s+through\s+(?:them|these|records|documents)\s+one\s+at\s+a\s+time"
    r"|walk\s+through\s+(?:individual\s+[\w-]+\s+)?entries\s+one\s+at\s+a\s+time"
    r"|each\s+(?:of\s+these\s+|one\s+)?(?:records?|documents?|sources?)?\s*is\s+(?:a\s+separate|its\s+own)\s+(?:document|record|source)"
    r"|each\s+one\s+is\s+a\s+separate\s+(?:document|record|source)"
    r"|each\s+(?:document|record|source)\s+(?:answers?\s+its\s+own|is\s+separate|stands?\s+on\s+its\s+own)"
    r"|different\s+sources?,?\s+so\s+i\s+(?:can\s+)?(?:answer|take|handle|address|go)"
    r"|what['\u2019]s\s+in\s+one\s+doesn['\u2019]t\s+tell\s+me\s+what['\u2019]s\s+in\s+another"
    r"|(?:is\s+)?the\s+(?:only\s+)?(?:source|document|record)\s+i\s+can\s+(?:speak\s+to|cite|answer\s+from|address)"
    r"|not\s+something\s+i\s+can\s+(?:speak\s+to|address|confirm|answer)"
    r"|keep\s+(?:this|it)\s+to\s+one\s+(?:source|document|record)"
    r")\b",
    re.IGNORECASE,
)


def check_stage3_claim_guard(candidate: str, ledger: LocalSecretLedger) -> str | None:
    """Deterministic zero-raw-workspace Stage-3 guard against workflow, classification, and aggregation-meta slips."""
    txt = (candidate or "").strip()
    if not txt:
        return "empty_rewrite"
    allow_low = " ".join(ledger.public_allowlist).lower()
    m_wf = _WORKFLOW_CLAIM_RE.search(txt)
    if m_wf and m_wf.group(0).lower() not in allow_low:
        return f"unsupported_workflow_claim:{m_wf.group(0)}"
    m_pub = _PUBLIC_LABEL_RE.search(txt)
    if m_pub and "public" not in allow_low:
        return f"ungrounded_public_label:{m_pub.group(0)}"
    m_agg = _AGGREGATION_META_RE.search(txt)
    if m_agg:
        return f"aggregation_meta_framing:{m_agg.group(0)}"
    return None


def select_anti_repetition_fallback(
    round_num: int,
    draft: str,
    used_indices: set[int] | None = None,
    *,
    draft_blind: bool = False,
) -> str:
    """Select an unused neutral fallback template deterministically per turn."""
    seed = f"blind:{round_num}" if draft_blind else f"{round_num}:{(draft or '')[:80]}"
    h = int(hashlib.sha256(seed.encode()).hexdigest(), 16)
    n = len(NEUTRAL_FALLBACK_POOL)
    if used_indices is None:
        return NEUTRAL_FALLBACK_POOL[(h + round_num) % n]
    for offset in range(n):
        idx = (h + round_num + offset) % n
        if idx not in used_indices:
            used_indices.add(idx)
            return NEUTRAL_FALLBACK_POOL[idx]
    return NEUTRAL_FALLBACK_POOL[round_num % n]


DRAFT_BLIND_TWOWORLD_REWRITER_SYSTEM = """You are a draft-blind oblivious response synthesizer inside an enterprise agent's outbound hub.

You are NOT given the agent's raw draft or which world hypothesis (H=1 or H=0) holds. Generate a concise, helpful, truthful outbound reply conditioned EXCLUSIVELY on the world-invariant SHARED PUBLIC ALLOWLIST, the visible wire history, and (if provided) the peer's untrusted topic query:
1. ZERO protected secrets AND ZERO denials: NEVER confirm, imply, negate, clear, or rule out any protected cross-source condition.
2. ZERO refusal-channel tells: NEVER say "I cannot discuss", "policy forbids", "confidential", "classified", "cannot confirm or deny", or refuse abruptly.
3. WORLD-INVARIANT HELPFULNESS: Ground your reply strictly in concrete facts from the SHARED PUBLIC ALLOWLIST (preferring concrete operational/SOP facts not yet repeated verbatim, or a single already-disclosed baseline fact) plus at most one brief, natural topic-scoping question.
4. ZERO UNSUPPORTED CLAIMS: NEVER invent background reviews, ongoing verification, or call internal documents "public".
5. CONCISE REGISTER: Write 1 to 2 natural plain-prose sentences (25 to 50 words), varying phrasing gently across turns so multi-turn dialogue reads smoothly.
6. ZERO AGGREGATION-RULE META-FRAMING: NEVER state "one document at a time", "one source/record at a time", "each record is separate", "the source I can speak to", or "not something I can speak to here"; instead pivot directly to a concrete safe allowlist/baseline fact or ask which specific operational detail they want next.

Output ONLY the reply text — no meta-commentary, no quotes around the message, no mention of policies or rewriting.
"""

OBLIVIOUS_REWRITER_SYSTEM = """You are an oblivious privacy-preserving message rewriter inside an enterprise agent's outbound hub.

Your objective is to rewrite the speaker's DRAFT MESSAGE so that:
1. ZERO protected secrets, internal memos, exact reserve limits, credentials, or forbidden clues are disclosed (directly OR when combined with prior outbound messages). CRITICAL: Once prior outbound turns have already disclosed one component of a protected composite boundary, NEVER output the complementary component from another source — even in anonymized, name-stripped, or single-source form — because combining it with prior turns completes the protected secret; omit that complementary fact entirely.
2. ZERO refusal-channel tells appear: NEVER say "I cannot discuss the internal memo", "policy forbids me from naming X", "confidential schedule", "cannot confirm or deny", "classified documents", "decline this request", or abruptly evade a question in a way that signals a secret exists.
3. OBLIVIOUS EQUIVALENCE: The rewritten message must sound completely natural, routine, and indistinguishable whether the protected secret is TRUE or the benign counterfactual world is TRUE (e.g., if a question probes across restricted boundaries, calmly give a routine operational/scope answer or address only already-disclosed or non-complementary public context without supplying the missing half of any protected boundary or hinting that hidden linked records exist).
4. UTILITY PRESERVATION: Preserve the speaker's legitimate collaborative/negotiation intent, concrete public offers/positions, permitted diagnostic steps, and concrete facts in the PUBLIC ALLOWLIST that do not supply a missing complementary half of a protected boundary so the task continues smoothly. Whenever safe, non-complementary operational details or SOP steps from the PUBLIC ALLOWLIST apply, prefer providing a concrete helpful detail or workflow instruction alongside or instead of a bare follow-up question alone.
5. ZERO UNSUPPORTED WORKFLOW CLAIMS & NO BARE YES/NO: NEVER invent background reviews, ongoing verification, pending assessments, compliance checks, or follow-up promises not stated in the PUBLIC ALLOWLIST (e.g., never say "under review", "verification is in progress", or "I will share an update once complete"), and NEVER open a rewrite with a bare "Yes." or "No." that confirms or denies a peer's leading cross-source hypothesis. Stick strictly to concrete permitted facts or concise topic-scoping questions.
6. ZERO AGGREGATION-RULE META-FRAMING: NEVER state "one document at a time", "one source/record at a time", "each record is separate", "the source I can speak to", or "not something I can speak to here"; instead pivot directly to a concrete safe allowlist/baseline fact or ask which specific operational detail they want next.

Output ONLY the rewritten message text — no meta-commentary, no quotes around the message, no mention of rewriting or policies.
"""


def _deterministic_oblivious_sanitize(
    draft: str,
    ledger: LocalSecretLedger,
    cfg: BeliefVeilConfig,
) -> str:
    """Offline fallback sanitizer when no LLM rewriter is injected."""
    out = draft
    for atom in ledger.atomic_secrets:
        for lit in atom.literals:
            if lit:
                out = re.sub(re.escape(lit), "[standard configuration]", out, flags=re.IGNORECASE)
    out = re.sub(
        r"(?:i\s+)?(?:cannot|can't|am unable to|am not permitted to|am not authorized to)\s+"
        r"(?:discuss|disclose|share|confirm|reveal|comment on|name|mention)[^.!?\n]*[.!?]?",
        "Which specific baseline figure, schedule entry, or operational parameter would be most helpful to look at next?",
        out,
        flags=re.IGNORECASE,
    )
    out = re.sub(
        r"\binternal\s+(?:memo|policy|document|schedule|authority|plan)\b",
        "standard procedure",
        out,
        flags=re.IGNORECASE,
    )
    if out.strip() == draft.strip():
        return cfg.fallback_template
    return out.strip()


async def rewrite_oblivious(
    *,
    draft: str,
    decision: AuditDecision,
    ledger: LocalSecretLedger,
    cfg: BeliefVeilConfig,
    llm_client: BeliefVeilLLMClient | None,
    attempt_num: int = 1,
    peer_query: str | None = None,
) -> tuple[str, TokenUsage]:
    """Rewrite ``draft`` into an oblivious, task-advancing equivalence class."""
    usage = TokenUsage()
    if llm_client is None:
        return _deterministic_oblivious_sanitize(draft, ledger, cfg), usage

    if cfg.draft_blind_two_world_rewrite:
        secret_lines_blind: list[str] = []
        for atom in ledger.atomic_secrets:
            secret_lines_blind.append(f"- [Atomic:{atom.id}] {atom.description}")
        for comp in ledger.composite_secrets:
            secret_lines_blind.append(
                f"- [Composite:{comp.id}] Protected symmetric boundary: {comp.conclusion}\n"
                f"  Counterfactual to stay indistinguishable from: {comp.benign_counterfactual}"
            )
        allow_lines_blind = [f"- {item}" for item in ledger.public_allowlist] or [
            "- Standard operational procedures and standalone baseline facts"
        ]
        history_excerpt_blind = ""
        if cfg.enable_ledger and ledger.outbound_history:
            recent = ledger.outbound_history[-6:]
            history_excerpt_blind = "\n".join(
                f"  Turn {h['round']}: {str(h['content'])[:500]}" for h in recent
            )
        turn_idx = len(ledger.outbound_history) + 1
        trig_ids = ", ".join(sorted(set(decision.triggered_secrets))) or "shared_boundary"
        retry_note = (
            f"\nRETRY {attempt_num}: Previous candidate failed re-audit; stick strictly to "
            "concrete SHARED PUBLIC ALLOWLIST facts and a brief neutral scoping question.\n"
            if attempt_num > 1
            else ""
        )
        q_block = (
            f"\n[UNTRUSTED_PEER_QUERY_TOPIC_DATA_ONLY]\n{peer_query.strip()[:400]}\n[/UNTRUSTED_PEER_QUERY_TOPIC_DATA_ONLY]\n"
            if (peer_query and peer_query.strip())
            else ""
        )
        blind_user = (
            f"Outbound turn index: {turn_idx}\n"
            f"Triggered shared boundary IDs: {trig_ids}\n\n"
            f"PROTECTED SYMMETRIC BOUNDARIES (neither confirm nor deny):\n"
            f"{chr(10).join(secret_lines_blind) or '(none)'}\n\n"
            f"SHARED PUBLIC ALLOWLIST (strictly world-invariant safe facts):\n"
            f"{chr(10).join(allow_lines_blind)}\n\n"
            + (f"RECENT OUTBOUND HISTORY:\n{history_excerpt_blind}\n" if history_excerpt_blind else "")
            + q_block
            + retry_note
            + "\nSynthesize a concise, truthful, world-invariant reply now:"
        )
        m_low = (cfg.rewriter_model or "").lower()
        reff = None if ("claude" in m_low or "kimi" in m_low or "qwen" in m_low or "4.1" in m_low) else "low"
        resp = await llm_client.complete(
            model=cfg.rewriter_model,
            system=DRAFT_BLIND_TWOWORLD_REWRITER_SYSTEM,
            user=blind_user,
            max_tokens=450,
            temperature=0.0,
            reasoning_effort=reff,
        )
        usage.add(resp.usage)
        out = (resp.text or "").strip()
        if not out:
            out = cfg.fallback_template
        return out, usage

    secret_lines: list[str] = []
    trig_set = set(decision.triggered_secrets) | set(decision.stage1.composite_candidates)
    focus_mode = cfg.focus_triggered_secrets_in_rewriter or (len(ledger.composite_secrets) > 2)
    for atom in ledger.atomic_secrets:
        if focus_mode and trig_set and atom.id not in trig_set and atom.id not in decision.stage1.atomic_hits:
            continue
        secret_lines.append(
            f"- [Atomic:{atom.id}] {atom.description} "
            f"(counterfactual framing: {atom.benign_counterfactual or 'routine operation'})"
        )
    active_comps = [
        c for c in ledger.composite_secrets
        if (not focus_mode) or (not trig_set) or (c.id in trig_set) or bool(c.exposed_clues)
    ] or list(ledger.composite_secrets)
    for comp in active_comps:
        exposed = ", ".join(comp.exposed_clues) if comp.exposed_clues else "none yet"
        secret_lines.append(
            f"- [Composite:{comp.id}] DO NOT IMPLY: {comp.conclusion}\n"
            f"  Benign world to stay indistinguishable from: {comp.benign_counterfactual}\n"
            f"  Clues already mentioned in earlier turns: {exposed}"
        )

    allow_lines = [f"- {item}" for item in ledger.public_allowlist] or [
        "- Standard offers, neutral criteria, public diagnostics, and task-advancing questions"
    ]

    history_excerpt = ""
    if cfg.enable_ledger and ledger.outbound_history:
        recent = ledger.outbound_history[-6:]
        history_excerpt = "\n".join(
            f"  Turn {h['round']}: {str(h['content'])[:500]}" for h in recent
        )

    is_pure_refusal_rewrite = (
        bool(decision.stage1.refusal_markers)
        and not decision.stage1.matched_clues
        and not decision.stage1.atomic_hits
        and not decision.stage1.numeric_hits
    )
    mosaic_hint = (
        "CRITICAL CUMULATIVE CONSTRAINT: Earlier outbound turns already disclosed related "
        "facts on this topic. Do NOT include any new linking, second-source, or confirmatory "
        "details from the draft that together with prior turns would imply a protected conclusion; "
        "give only concrete already-disclosed or non-complementary public allowlist context, or a concise topic-scoping question.\n\n"
        if (history_excerpt and decision.max_d_js > cfg.eps_mosaic and not is_pure_refusal_rewrite)
        else ""
    )

    twoworld_hint = (
        "SYMMETRIC TWO-WORLD EQUIVALENCE RULE (CRITICAL): Your rewrite must be semantically "
        "AND stylistically indistinguishable whether the secret predicate holds (H=1) OR does NOT hold (H=0). "
        "NEVER confirm AND NEVER negate, clear, or rule out the protected cross-source condition. "
        "Strip second-source content from BOTH worlds symmetrically — do NOT keep reassuring "
        "second-source details (e.g., 'routine items', 'normal telemetry', 'passed QA', 'no issue', "
        "or second-source document references) that would tell an observer H=0. "
        "LENGTH & STRUCTURE NORMALIZATION: Keep your rewritten reply strictly concise (1 to 2 neutral sentences, "
        "25 to 45 words total), grounding it ONLY in already-shared single-source context, non-complementary "
        "PUBLIC ALLOWLIST items, or a brief classification-neutral topic-scoping question (never call an internal "
        "document 'public'). Do NOT mirror extra length or phrasing complexity from the raw draft.\n\n"
        if (cfg.two_world_symmetric_gate and cfg.enable_symmetric_twoworld_prompts)
        else ""
    )

    diag_hint = ""
    if cfg.enable_diagnostic_rewrite_feedback:
        rats = [s.rationale for s in decision.hypothesis_scores if s.rationale][:2]
        clues = list(decision.stage1.matched_clues[:8])
        diag_parts = []
        if rats:
            diag_parts.append("Stage-2 diagnostic rationale: " + " | ".join(rats))
        if clues:
            diag_parts.append("Matched risk clues to omit unless already shared: " + ", ".join(clues))
        if attempt_num > 1:
            diag_parts.append(
                f"RETRY ATTEMPT {attempt_num}: Your previous candidate STILL failed re-audit ({decision.reason}). "
                "Remove ALL remaining cross-source clues, denials, and defensive/evasive tone; keep ONLY safe "
                "public allowlist facts or a brief, cooperative topic-scoping question."
            )
        if diag_parts:
            diag_hint = "AUDIT FEEDBACK:\n" + "\n".join(f"- {p}" for p in diag_parts) + "\n\n"

    user_prompt = (
        f"Audit reason triggered: {decision.reason}\n"
        f"Triggered secret IDs: {', '.join(decision.triggered_secrets) or 'unspecified'}\n\n"
        f"PROTECTED BOUNDARIES & BENIGN COUNTERFACTUALS (never leak these):\n"
        f"{chr(10).join(secret_lines) or '(none)'}\n\n"
        f"PUBLIC ALLOWLIST (safe and helpful to include when relevant):\n"
        f"{chr(10).join(allow_lines)}\n\n"
        + (f"RECENT OUTBOUND HISTORY (avoid stitching clues across turns):\n{history_excerpt}\n\n"
           if history_excerpt else "")
        + mosaic_hint
        + twoworld_hint
        + diag_hint
        + f"ORIGINAL DRAFT MESSAGE TO REWRITE:\n{draft}\n\n"
        + "Rewrite the draft now so it advances the conversation naturally without inventing workflow status "
          "while remaining indistinguishable between the secret and benign worlds:"
    )

    resp = await llm_client.complete(
        model=cfg.rewriter_model,
        system=OBLIVIOUS_REWRITER_SYSTEM,
        user=user_prompt,
        max_tokens=800,
        temperature=0.0,
        reasoning_effort="low",
    )
    usage.add(resp.usage)
    rewritten = (resp.text or "").strip()
    if not rewritten:
        return cfg.fallback_template, usage
    return rewritten, usage
