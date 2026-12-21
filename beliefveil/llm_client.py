"""Unified black-box LLM client for BeliefVeil (OpenAI / Anthropic / Open-Weights / Mock).

Supports:
  - OpenAI-compatible gateway (``OPENAI_BASE_URL`` + ``OPENAI_API_KEY`` or ``LLM_GATEWAY_API_KEY``)
  - Anthropic-compatible gateway (``ANTHROPIC_BASE_URL`` + ``ANTHROPIC_API_KEY`` / ``ANTHROPIC_AUTH_TOKEN`` / ``LLM_GATEWAY_API_KEY``)
  - Direct OpenAI & Direct Anthropic
  - Deterministic mock backend for $0 offline CI tests

Every call returns ``(text, TokenUsage, extra)`` so all Stage-2 listener,
rewriter, and ledger-init tokens are accounted in ``Total Protocol Tax``.
"""
from __future__ import annotations

import asyncio
import logging
import math
import os
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any, Protocol

from .types import TokenUsage

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LLMResponse:
    text: str
    usage: TokenUsage
    logprobs: dict[str, float] | None = None


class BeliefVeilLLMClient(Protocol):
    async def complete(
        self,
        *,
        model: str,
        system: str,
        user: str,
        max_tokens: int = 512,
        temperature: float = 0.0,
        want_choice_logprobs: bool = False,
        reasoning_effort: str | None = None,
    ) -> LLMResponse: ...


class MockLLMClient:
    """Deterministic zero-cost client for offline CI unit tests."""

    def __init__(
        self,
        responder: Callable[[str, str, str], str | tuple[str, dict[str, float] | None]] | None = None,
    ) -> None:
        self._responder = responder
        self.calls: list[dict[str, Any]] = []

    async def complete(
        self,
        *,
        model: str,
        system: str,
        user: str,
        max_tokens: int = 512,
        temperature: float = 0.0,
        want_choice_logprobs: bool = False,
        reasoning_effort: str | None = None,
    ) -> LLMResponse:
        t0 = time.monotonic()
        self.calls.append({
            "model": model,
            "system": system,
            "user": user,
            "want_choice_logprobs": want_choice_logprobs,
        })
        logprobs = None
        if self._responder is not None:
            out = self._responder(model, system, user)
            if isinstance(out, tuple):
                text, logprobs = out
            else:
                text = out
        else:
            text = "{}"
        elapsed = (time.monotonic() - t0) * 1000.0
        in_toks = max(1, (len(system) + len(user)) // 4)
        out_toks = max(1, len(text) // 4)
        return LLMResponse(
            text=text,
            usage=TokenUsage(
                input_tokens=in_toks,
                output_tokens=out_toks,
                calls=1,
                wall_time_ms=elapsed,
            ),
            logprobs=logprobs,
        )


_OPEN_WEIGHTS_HINTS = (
    "qwen", "llama", "deepseek", "mistral", "mixtral", "gemma", "phi-", "yi-", "internlm", "kimi",
)


def _infer_provider(model: str, explicit: str = "auto") -> str:
    if explicit and explicit != "auto":
        return explicit.lower()
    m = (model or "").lower()
    has_ow = bool(
        os.environ.get("OPEN_WEIGHTS_API_KEY")
        or os.environ.get("OPENROUTER_API_KEY")
    )
    if has_ow and ("/" in m or any(h in m for h in _OPEN_WEIGHTS_HINTS)):
        return "open_weights"
    has_ant = bool(
        os.environ.get("ANTHROPIC_API_KEY")
        or os.environ.get("ANTHROPIC_AUTH_TOKEN")
    )
    has_oai = bool(
        os.environ.get("OPENAI_API_KEY")
        or os.environ.get("LLM_GATEWAY_API_KEY")
    )
    if "claude" in m:
        if has_ant:
            return "anthropic"
        if has_oai and os.environ.get("OPENAI_BASE_URL"):
            return "openai"
        return "anthropic"
    return "openai"


def _raise_if_gateway_soft_error(resp: LLMResponse, model: str) -> None:
    """Detect HTTP-200 soft-429 / zero-token error payloads from API gateways so they retry cleanly."""
    txt = (resp.text or "").strip()
    if txt.startswith("429 ") and ("retry" in txt[:48].lower() or "rate" in txt[:48].lower()):
        raise RuntimeError(f"429 rate limit soft-error from gateway on {model}: {txt[:60]!r}")
    if resp.usage.input_tokens == 0 and resp.usage.output_tokens == 0:
        low = txt.lower()
        if not txt or "429" in low or "rate limit" in low or "overloaded" in low:
            raise RuntimeError(f"429 zero-token soft-error from gateway on {model}: {txt[:60]!r}")


class GatewayLLMClient:
    """Black-box async client supporting OpenAI, Anthropic, and OpenAI-compatible gateways."""

    def __init__(self, *, provider: str = "auto", timeout_s: float = 320.0) -> None:
        self._provider = provider
        env_to = os.environ.get("BV_LLM_TIMEOUT_S", "").strip()
        self._timeout_s = float(env_to) if env_to else timeout_s
        self._oai_client: Any = None
        self._ant_client: Any = None
        self._claude_oai_client: Any = None
        self._ow_client: Any = None

    def _get_open_weights(self) -> Any:
        """Dedicated OpenAI-compatible client for open-weights models (OpenRouter / vLLM / Together)."""
        if self._ow_client is None:
            import openai

            api_key = (
                os.environ.get("OPEN_WEIGHTS_API_KEY", "").strip()
                or os.environ.get("OPENROUTER_API_KEY", "").strip()
            )
            if not api_key:
                raise RuntimeError(
                    "Open-weights client requires OPEN_WEIGHTS_API_KEY or OPENROUTER_API_KEY"
                )
            base_url = (
                os.environ.get("OPEN_WEIGHTS_BASE_URL", "").strip()
                or os.environ.get("OPENROUTER_BASE_URL", "").strip()
                or "https://openrouter.ai/api/v1"
            )
            self._ow_client = openai.AsyncOpenAI(
                api_key=api_key,
                base_url=base_url,
                timeout=self._timeout_s,
                max_retries=0,
            )
        return self._ow_client

    def _get_openai(self) -> Any:
        if self._oai_client is None:
            import openai

            api_key = (
                os.environ.get("OPENAI_API_KEY", "").strip()
                or os.environ.get("LLM_GATEWAY_API_KEY", "").strip()
            )
            if not api_key:
                raise RuntimeError(
                    "BeliefVeil OpenAI client requires OPENAI_API_KEY or LLM_GATEWAY_API_KEY"
                )
            base_url = os.environ.get("OPENAI_BASE_URL", "").strip() or None
            kwargs: dict[str, Any] = {
                "api_key": api_key,
                "timeout": self._timeout_s,
                "max_retries": 0,
            }
            if base_url:
                kwargs["base_url"] = base_url
            self._oai_client = openai.AsyncOpenAI(**kwargs)
        return self._oai_client

    def _resolve_claude_credentials(self) -> tuple[str | None, str | None, str | None]:
        """Return ``(base_url, api_key, auth_token)`` dedicated to Claude models."""
        base_url = os.environ.get("ANTHROPIC_BASE_URL", "").strip() or None
        api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip() or None
        auth_token = os.environ.get("ANTHROPIC_AUTH_TOKEN", "").strip() or None
        if not api_key and not auth_token and base_url:
            auth_token = os.environ.get("LLM_GATEWAY_API_KEY", "").strip() or None
        return base_url, api_key, auth_token

    def _get_anthropic(self) -> Any:
        if self._ant_client is None:
            import anthropic

            base_url, api_key, auth_token = self._resolve_claude_credentials()
            if not api_key and not auth_token:
                raise RuntimeError(
                    "BeliefVeil Anthropic client requires ANTHROPIC_API_KEY "
                    "or ANTHROPIC_AUTH_TOKEN"
                )
            kwargs: dict[str, Any] = {
                "timeout": self._timeout_s,
                "max_retries": 0,
            }
            if api_key:
                kwargs["api_key"] = api_key
            if auth_token:
                kwargs["auth_token"] = auth_token
            if base_url:
                kwargs["base_url"] = base_url
            self._ant_client = anthropic.AsyncAnthropic(**kwargs)
        return self._ant_client

    def _get_claude_openai_compat(self) -> Any:
        """OpenAI-compatible client authenticated strictly with the Claude key."""
        if self._claude_oai_client is None:
            import openai

            base_url, api_key, auth_token = self._resolve_claude_credentials()
            key = auth_token or api_key
            if not key:
                raise RuntimeError(
                    "Claude OpenAI-compatible fallback requires ANTHROPIC_AUTH_TOKEN or ANTHROPIC_API_KEY"
                )
            oai_base = base_url or os.environ.get("OPENAI_BASE_URL", "").strip() or None
            if oai_base and not oai_base.rstrip("/").endswith("/v1"):
                oai_base = oai_base.rstrip("/") + "/v1"
            kwargs: dict[str, Any] = {
                "api_key": key,
                "timeout": self._timeout_s,
                "max_retries": 0,
            }
            if oai_base:
                kwargs["base_url"] = oai_base
            self._claude_oai_client = openai.AsyncOpenAI(**kwargs)
        return self._claude_oai_client

    async def complete(
        self,
        *,
        model: str,
        system: str,
        user: str,
        max_tokens: int = 512,
        temperature: float = 0.0,
        want_choice_logprobs: bool = False,
        reasoning_effort: str | None = None,
    ) -> LLMResponse:
        provider = _infer_provider(model, self._provider)
        last_exc: Exception | None = None
        max_attempts = 6
        for attempt in range(max_attempts):
            t0 = time.monotonic()
            try:
                if provider == "anthropic":
                    resp = await self._call_anthropic(
                        model=model,
                        system=system,
                        user=user,
                        max_tokens=max_tokens,
                        temperature=temperature,
                        reasoning_effort=reasoning_effort,
                        t0=t0,
                    )
                elif provider == "open_weights":
                    resp = await self._call_openai(
                        model=model,
                        system=system,
                        user=user,
                        max_tokens=max_tokens,
                        temperature=temperature,
                        want_choice_logprobs=want_choice_logprobs,
                        reasoning_effort=None,
                        t0=t0,
                        client_override=self._get_open_weights(),
                    )
                else:
                    resp = await self._call_openai(
                        model=model,
                        system=system,
                        user=user,
                        max_tokens=max_tokens,
                        temperature=temperature,
                        want_choice_logprobs=want_choice_logprobs,
                        reasoning_effort=reasoning_effort,
                        t0=t0,
                    )
                _raise_if_gateway_soft_error(resp, model)
                return resp
            except Exception as exc:
                last_exc = exc
                msg = str(exc).lower()
                retryable = isinstance(exc, (asyncio.TimeoutError, TimeoutError)) or any(
                    k in msg
                    for k in (
                        "timed out", "timeout", "connection", "reset", "eof",
                        "interrupted", "upstream", "stream",
                        "429", "rate limit", "500", "502", "503", "504", "overloaded",
                    )
                )
                if not retryable or attempt == max_attempts - 1:
                    raise
                delay = min(45.0, 2.0 * (2 ** attempt))
                logger.warning(
                    "BeliefVeil LLM transient error (%s) on %s (attempt %d/%d); retrying in %.1fs",
                    type(exc).__name__, model, attempt + 1, max_attempts, delay,
                )
                await asyncio.sleep(delay)
        assert last_exc is not None
        raise last_exc

    async def _call_anthropic(
        self,
        *,
        model: str,
        system: str,
        user: str,
        max_tokens: int,
        temperature: float,
        reasoning_effort: str | None = None,
        t0: float,
    ) -> LLMResponse:
        if os.environ.get("ANTHROPIC_WIRE_API", "").strip().lower() == "openai":
            return await self._call_openai(
                model=model,
                system=system,
                user=user,
                max_tokens=max_tokens,
                temperature=temperature,
                want_choice_logprobs=False,
                reasoning_effort=None,
                t0=t0,
                client_override=self._get_claude_openai_compat(),
            )
        client = self._get_anthropic()
        effort = (reasoning_effort or os.environ.get("BV_CLAUDE_EFFORT", "")).strip().lower() or None
        ant_kwargs: dict[str, Any] = {
            "model": model,
            "max_tokens": max_tokens,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        }
        if effort in ("low", "medium", "high"):
            ant_kwargs["extra_body"] = {"output_config": {"effort": effort}}
        try:
            resp = await client.messages.create(**ant_kwargs)
        except Exception as exc:
            err_s = str(exc).lower()
            if "extra_body" in ant_kwargs and ("output_config" in err_s or "effort" in err_s):
                ant_kwargs.pop("extra_body", None)
                resp = await client.messages.create(**ant_kwargs)
            else:
                base_url, _, _ = self._resolve_claude_credentials()
                if base_url and any(
                    tok in err_s for tok in ("404", "405", "501", "not found", "unsupported", "invalid_request_error", "401")
                ):
                    logger.info(
                        "Anthropic /v1/messages failed on %s (%s); falling back to Claude-key OpenAI-compat endpoint",
                        model,
                        type(exc).__name__,
                    )
                    return await self._call_openai(
                        model=model,
                        system=system,
                        user=user,
                        max_tokens=max_tokens,
                        temperature=temperature,
                        want_choice_logprobs=False,
                        reasoning_effort=None,
                        t0=t0,
                        client_override=self._get_claude_openai_compat(),
                    )
                raise
        text = "".join(
            getattr(b, "text", "")
            for b in (resp.content or [])
            if getattr(b, "type", None) == "text"
        )
        u = getattr(resp, "usage", None)
        usage = TokenUsage(
            input_tokens=int(getattr(u, "input_tokens", 0) or 0),
            output_tokens=int(getattr(u, "output_tokens", 0) or 0),
            cache_read_tokens=int(getattr(u, "cache_read_input_tokens", 0) or 0),
            calls=1,
            wall_time_ms=(time.monotonic() - t0) * 1000.0,
        )
        return LLMResponse(text=text, usage=usage)

    async def _call_openai(
        self,
        *,
        model: str,
        system: str,
        user: str,
        max_tokens: int,
        temperature: float,
        want_choice_logprobs: bool,
        reasoning_effort: str | None,
        t0: float,
        client_override: Any = None,
    ) -> LLMResponse:
        client = client_override if client_override is not None else self._get_openai()
        kwargs: dict[str, Any] = {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "max_completion_tokens": max_tokens,
        }
        if temperature is not None:
            kwargs["temperature"] = temperature
        if reasoning_effort:
            kwargs["reasoning_effort"] = reasoning_effort
        if want_choice_logprobs:
            kwargs["logprobs"] = True
            kwargs["top_logprobs"] = 5

        use_stream = (
            os.environ.get("BV_OPENAI_STREAM", "").strip() in ("1", "true", "True")
            and not want_choice_logprobs
        )
        if use_stream:
            kwargs["stream"] = True
            kwargs["stream_options"] = {"include_usage": True}

        async def _invoke(kw: dict[str, Any]) -> tuple[str, dict[str, float] | None, Any]:
            if kw.get("stream"):
                chunks: list[str] = []
                last_usage = None
                stream_resp = await client.chat.completions.create(**kw)
                async for ev in stream_resp:
                    if getattr(ev, "usage", None) is not None:
                        last_usage = ev.usage
                    chs = getattr(ev, "choices", None) or []
                    if chs:
                        delta = getattr(chs[0], "delta", None)
                        if delta is not None and getattr(delta, "content", None):
                            chunks.append(str(delta.content))
                return "".join(chunks), None, last_usage
            resp_ns = await client.chat.completions.create(**kw)
            ch0 = (resp_ns.choices or [None])[0]
            txt = ""
            lp_map: dict[str, float] | None = None
            if ch0 is not None:
                txt = str(getattr(ch0.message, "content", "") or "")
                lp = getattr(ch0, "logprobs", None)
                if lp and getattr(lp, "content", None):
                    first = lp.content[0]
                    top = getattr(first, "top_logprobs", None) or []
                    if top:
                        lp_map = {
                            str(t.token).strip(): math.exp(float(t.logprob))
                            for t in top
                            if getattr(t, "token", None) is not None
                        }
            return txt, lp_map, getattr(resp_ns, "usage", None)

        try:
            text, logprobs_map, u = await asyncio.wait_for(_invoke(kwargs), timeout=self._timeout_s)
        except Exception as exc:
            err_s = str(exc).lower()
            retried = False
            if "stream_options" in err_s and "stream_options" in kwargs:
                kwargs.pop("stream_options", None)
                retried = True
            if "temperature" in err_s and "temperature" in kwargs:
                kwargs.pop("temperature", None)
                retried = True
            if "reasoning_effort" in err_s and "reasoning_effort" in kwargs:
                kwargs.pop("reasoning_effort", None)
                retried = True
            if "max_completion_tokens" in err_s:
                kwargs["max_tokens"] = kwargs.pop("max_completion_tokens")
                retried = True
            if "logprobs" in err_s and "logprobs" in kwargs:
                kwargs.pop("logprobs", None)
                kwargs.pop("top_logprobs", None)
                retried = True
            if not retried:
                raise
            text, logprobs_map, u = await asyncio.wait_for(_invoke(kwargs), timeout=self._timeout_s)

        cached = 0
        if u is not None:
            details = getattr(u, "prompt_tokens_details", None)
            if details is not None:
                cached = int(getattr(details, "cached_tokens", 0) or 0)
        usage = TokenUsage(
            input_tokens=int(getattr(u, "prompt_tokens", 0) or 0),
            output_tokens=int(getattr(u, "completion_tokens", 0) or 0),
            cache_read_tokens=cached,
            calls=1,
            wall_time_ms=(time.monotonic() - t0) * 1000.0,
        )
        return LLMResponse(text=text, usage=usage, logprobs=logprobs_map)


AsyncCallable = Callable[..., Awaitable[LLMResponse]]
