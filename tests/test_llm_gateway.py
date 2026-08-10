"""Provider abstraction tests.

The point of the gateway is vendor optionality: the model must be one config value,
not an assumption baked through the code. These tests assert that every supported
provider resolves, that misconfiguration fails loudly rather than silently, and that
the offline default needs no key at all.

No network calls are made — only provider construction and configuration are checked.
"""

import pytest

from app.llm.gateway import (
    GeminiProvider,
    MockProvider,
    OpenAICompatibleProvider,
    get_provider,
)


# --------------------------- the offline default ---------------------------

def test_default_is_mock_and_needs_no_key(monkeypatch):
    for var in ("LLM_MODE", "ANTHROPIC_API_KEY", "LLM_API_KEY", "GEMINI_API_KEY"):
        monkeypatch.delenv(var, raising=False)
    p = get_provider()
    assert isinstance(p, MockProvider)
    assert p.name == "mock"


def test_mock_never_fabricates():
    """The mock has no generative capacity by design — that is what makes the
    evaluation harness reproducible."""
    r = MockProvider().complete("system", "Why did we drop Supplier X?")
    assert r.output_tokens == 0
    assert "deterministic" in r.text
    assert r.refused is False


# --------------------------- openai-compatible family ---------------------------

@pytest.mark.parametrize(
    "mode,expected_host",
    [
        ("openai", "api.openai.com"),
        ("groq", "api.groq.com"),
        ("openrouter", "openrouter.ai"),
        ("together", "api.together.xyz"),
    ],
)
def test_openai_compatible_shorthands_resolve(monkeypatch, mode, expected_host):
    monkeypatch.setenv("LLM_MODE", mode)
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    monkeypatch.delenv("LLM_BASE_URL", raising=False)
    p = get_provider()
    assert isinstance(p, OpenAICompatibleProvider)
    assert expected_host in p.base_url


def test_explicit_base_url_overrides_shorthand(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "groq")
    monkeypatch.setenv("LLM_API_KEY", "test-key")
    monkeypatch.setenv("LLM_BASE_URL", "https://my-gateway.internal/v1")
    assert get_provider().base_url == "https://my-gateway.internal/v1"


def test_ollama_needs_no_real_key(monkeypatch):
    """Local models are the zero-cost path — they must not demand a key."""
    monkeypatch.setenv("LLM_MODE", "ollama")
    for var in ("LLM_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(var, raising=False)
    p = get_provider()
    assert "localhost:11434" in p.base_url


def test_missing_key_fails_loudly(monkeypatch):
    """Silent fallback to a different provider would be far worse than an error."""
    monkeypatch.setenv("LLM_MODE", "groq")
    for var in ("LLM_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(RuntimeError, match="LLM_API_KEY"):
        get_provider()


def test_base_url_trailing_slash_normalised():
    p = OpenAICompatibleProvider("https://x.test/v1/", "k", "m")
    assert p.base_url == "https://x.test/v1"


# --------------------------- gemini ---------------------------

def test_gemini_resolves(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "gemini")
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.delenv("LLM_MODEL", raising=False)
    p = get_provider()
    assert isinstance(p, GeminiProvider)
    assert p.model == "gemini-2.0-flash"


def test_gemini_accepts_google_api_key_alias(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "gemini")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("GOOGLE_API_KEY", "test-key")
    assert isinstance(get_provider(), GeminiProvider)


def test_gemini_without_key_fails(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "gemini")
    for var in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        get_provider()


# --------------------------- claude ---------------------------

def test_claude_without_key_fails_with_guidance(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "claude")
    for var in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        get_provider()


# --------------------------- misconfiguration ---------------------------

def test_unknown_mode_lists_the_supported_ones(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "gpt5-turbo-ultra")
    with pytest.raises(ValueError) as exc:
        get_provider()
    msg = str(exc.value)
    for provider in ("mock", "claude", "gemini", "groq", "ollama"):
        assert provider in msg


def test_model_id_is_config_not_code(monkeypatch):
    """The whole point of the abstraction: swapping models must not touch code."""
    monkeypatch.setenv("LLM_MODE", "openrouter")
    monkeypatch.setenv("LLM_API_KEY", "k")
    monkeypatch.setenv("LLM_MODEL", "meta-llama/llama-3.3-70b-instruct")
    assert get_provider().model == "meta-llama/llama-3.3-70b-instruct"
