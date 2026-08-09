"""Model gateway — provider abstraction with a deterministic offline default.

Two modes:

  mock   — deterministic, template-driven. THE DEFAULT. No API key, no network,
           byte-identical output every run.
  claude — the real Anthropic API.

Why mock is the default and not an afterthought: the demo must run on any machine,
and the evaluation suite must be reproducible. A retrieval eval whose numbers move
because a model was sampled differently is measuring the model, not the system.

Everything the mock produces is assembled from RETRIEVED EVIDENCE ONLY. It cannot
invent a fact because it has no generative capacity — which makes it a useful
demonstration of the citation-grounding contract rather than a simulation of one.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class LLMResponse:
    text: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    refused: bool = False


class LLMProvider(Protocol):
    name: str

    def complete(self, system: str, user: str, max_tokens: int = 2048) -> LLMResponse: ...


class MockProvider:
    """Deterministic. Returns a structured marker the caller resolves against
    retrieved evidence; it never fabricates content."""

    name = "mock"

    def complete(self, system: str, user: str, max_tokens: int = 2048) -> LLMResponse:
        return LLMResponse(
            text="[deterministic-mode] synthesis assembled from retrieved evidence",
            model="mock-deterministic",
            input_tokens=len(system.split()) + len(user.split()),
            output_tokens=0,
        )


class ClaudeProvider:
    """Anthropic Messages API.

    API facts verified against platform.claude.com (Aug 2026) — these are the ones
    that are commonly wrong:
      * model IDs take NO date suffix (`claude-opus-5`, not `claude-opus-5-20260601`)
      * `temperature` / `top_p` are REMOVED on Opus 5 — passing them returns 400
      * extended thinking is `{"type": "adaptive"}`, not `budget_tokens`
      * effort lives INSIDE `output_config`
      * `stop_reason: "refusal"` returns HTTP 200 — code that indexes content[0]
        unconditionally will crash on it
    """

    name = "claude"

    def __init__(self, model: str = "claude-opus-5", effort: str = "medium") -> None:
        import anthropic  # imported lazily so mock mode needs no dependency

        self._client = anthropic.Anthropic()  # resolves ANTHROPIC_API_KEY
        self.model = model
        self.effort = effort

    def complete(self, system: str, user: str, max_tokens: int = 2048) -> LLMResponse:
        resp = self._client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            system=[
                {
                    "type": "text",
                    "text": system,
                    # One breakpoint after the stable prefix. Minimum cacheable
                    # prefix is 512 tokens on Opus 5 and is model-dependent.
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=[{"role": "user", "content": user}],
            thinking={"type": "adaptive"},
            output_config={"effort": self.effort},
        )

        # Handle refusal BEFORE touching content — it arrives as HTTP 200.
        if resp.stop_reason == "refusal":
            return LLMResponse(
                text="", model=self.model, refused=True,
                input_tokens=resp.usage.input_tokens,
                output_tokens=resp.usage.output_tokens,
            )

        text = "".join(
            block.text for block in resp.content if getattr(block, "type", "") == "text"
        )
        return LLMResponse(
            text=text,
            model=self.model,
            input_tokens=resp.usage.input_tokens,
            output_tokens=resp.usage.output_tokens,
        )


class OpenAICompatibleProvider:
    """Any provider speaking the OpenAI /chat/completions shape.

    That one wire format covers a lot of ground — OpenAI, Groq, OpenRouter, Together,
    DeepSeek, Mistral, and locally-hosted Ollama or LM Studio all accept it. So a
    single implementation gives Think9 real vendor optionality rather than a swap that
    requires rewriting the integration.

    Implemented on httpx rather than a vendor SDK deliberately: httpx is already a
    dependency (FastAPI's test client needs it), so adding a provider costs zero new
    packages.

    Configure with:
        LLM_MODE=openai-compatible
        LLM_BASE_URL=https://api.groq.com/openai/v1
        LLM_API_KEY=...
        LLM_MODEL=llama-3.3-70b-versatile
    """

    name = "openai-compatible"

    def __init__(self, base_url: str, api_key: str, model: str, timeout: float = 60.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def complete(self, system: str, user: str, max_tokens: int = 2048) -> LLMResponse:
        import httpx

        resp = httpx.post(
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "max_tokens": max_tokens,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()
        data = resp.json()

        choice = data["choices"][0]
        # Some providers refuse via an empty message plus a non-'stop' finish_reason.
        # Treat that as a refusal rather than letting empty text flow downstream.
        text = (choice.get("message") or {}).get("content") or ""
        refused = choice.get("finish_reason") in ("content_filter", "refusal")

        usage = data.get("usage") or {}
        return LLMResponse(
            text=text,
            model=data.get("model", self.model),
            input_tokens=usage.get("prompt_tokens", 0),
            output_tokens=usage.get("completion_tokens", 0),
            refused=refused or (not text),
        )


class GeminiProvider:
    """Google Gemini via the generativelanguage REST API.

    Kept separate from the OpenAI-compatible path because Gemini's native wire format
    differs (`contents`/`parts`, `systemInstruction`, key as a query parameter).

    Configure with:
        LLM_MODE=gemini
        GEMINI_API_KEY=...
        LLM_MODEL=gemini-2.0-flash
    """

    name = "gemini"

    def __init__(self, api_key: str, model: str = "gemini-2.0-flash", timeout: float = 60.0) -> None:
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def complete(self, system: str, user: str, max_tokens: int = 2048) -> LLMResponse:
        import httpx

        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent"
        )
        resp = httpx.post(
            url,
            params={"key": self.api_key},
            json={
                "systemInstruction": {"parts": [{"text": system}]},
                "contents": [{"role": "user", "parts": [{"text": user}]}],
                "generationConfig": {"maxOutputTokens": max_tokens},
            },
            timeout=self.timeout,
        )
        resp.raise_for_status()
        data = resp.json()

        candidates = data.get("candidates") or []
        if not candidates:
            # Gemini returns no candidate at all when a safety filter blocks the request.
            return LLMResponse(text="", model=self.model, refused=True)

        parts = (candidates[0].get("content") or {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts)
        usage = data.get("usageMetadata") or {}
        return LLMResponse(
            text=text,
            model=self.model,
            input_tokens=usage.get("promptTokenCount", 0),
            output_tokens=usage.get("candidatesTokenCount", 0),
            refused=candidates[0].get("finishReason") == "SAFETY",
        )


def _require(*names: str) -> str:
    """Return the first env var that is set, else fail with a useful message."""
    for n in names:
        v = os.getenv(n)
        if v:
            return v
    raise RuntimeError(
        f"None of {', '.join(names)} is set. Set one, or use LLM_MODE=mock (the default, "
        "which needs no key and keeps results reproducible)."
    )


def get_provider(mode: str | None = None) -> LLMProvider:
    mode = (mode or os.getenv("LLM_MODE") or "mock").lower()

    if mode in ("openai", "openai-compatible", "groq", "openrouter", "together", "ollama"):
        # Sensible base URLs per shorthand; LLM_BASE_URL always wins if set.
        defaults = {
            "openai": "https://api.openai.com/v1",
            "groq": "https://api.groq.com/openai/v1",
            "openrouter": "https://openrouter.ai/api/v1",
            "together": "https://api.together.xyz/v1",
            "ollama": "http://localhost:11434/v1",
        }
        base = os.getenv("LLM_BASE_URL") or defaults.get(mode)
        if not base:
            raise RuntimeError("LLM_BASE_URL must be set for LLM_MODE=openai-compatible")
        # Ollama runs locally and needs no real key.
        key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY") or (
            "ollama" if mode == "ollama" else ""
        )
        if not key:
            raise RuntimeError(f"LLM_API_KEY must be set for LLM_MODE={mode}")
        return OpenAICompatibleProvider(
            base_url=base, api_key=key, model=os.getenv("LLM_MODEL", "gpt-4o-mini")
        )

    if mode == "gemini":
        return GeminiProvider(
            api_key=_require("GEMINI_API_KEY", "GOOGLE_API_KEY"),
            model=os.getenv("LLM_MODEL", "gemini-2.0-flash"),
        )

    if mode == "claude":
        if not (os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_AUTH_TOKEN")):
            raise RuntimeError(
                "LLM_MODE=claude but no ANTHROPIC_API_KEY is set. "
                "Set the key or use LLM_MODE=mock (the default)."
            )
        return ClaudeProvider(
            model=os.getenv("LLM_MODEL", "claude-opus-5"),
            effort=os.getenv("LLM_EFFORT", "medium"),
        )
    if mode == "mock":
        return MockProvider()
    raise ValueError(
        f"Unknown LLM_MODE {mode!r}. Supported: mock (default, offline), claude, gemini, "
        "openai, groq, openrouter, together, ollama, openai-compatible."
    )
