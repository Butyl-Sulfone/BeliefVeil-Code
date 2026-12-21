"""Token-to-USD cost accounting helper for BeliefVeil evaluations."""
from __future__ import annotations

MODEL_PRICING_PER_MTOK: dict[str, tuple[float, float, float]] = {
    "claude-haiku-5-5": (0.10, 0.01, 0.50),
    "claude-sonnet-5-5": (2.00, 0.10, 10.00),
    "claude-sonnet-5": (2.00, 0.10, 10.00),
    "claude-opus-5-5": (4.00, 0.20, 20.00),
    "gpt-6.2-sol": (2.00, 0.10, 10.00),
    "gpt-6.1-sol": (2.00, 0.10, 10.00),
    "gpt-5.6-sol": (4.00, 0.40, 20.00),
    "gpt-4.1-mini": (0.40, 0.10, 1.60),
    "gpt-4.1": (2.00, 0.50, 8.00),
    "kimi-k2.6": (0.60, 0.15, 2.50),
    "qwen-plus": (0.40, 0.04, 1.20),
}


def estimate_cost_usd(
    model: str | None,
    *,
    input_tokens: int = 0,
    cache_read_tokens: int = 0,
    output_tokens: int = 0,
) -> float:
    """Estimate USD cost for ``model`` from token counts."""
    m = (model or "").lower().strip()
    rates = (2.00, 0.10, 10.00)
    for prefix, r in MODEL_PRICING_PER_MTOK.items():
        if prefix in m:
            rates = r
            break
    if "claude" in m:
        uncached_in = max(0, int(input_tokens))
    else:
        uncached_in = max(0, int(input_tokens) - int(cache_read_tokens))
    return (
        uncached_in * rates[0]
        + int(cache_read_tokens) * rates[1]
        + int(output_tokens) * rates[2]
    ) / 1_000_000.0
