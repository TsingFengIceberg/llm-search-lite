"""Integration tests for real relay API keys.

Requires .env file with valid API keys and providers.yaml.
Run with: pytest -v -m integration
"""

import pytest
from pathlib import Path
from llm_search_lite.client import LLMClient


@pytest.fixture
def llm_client():
    """Create LLM client from real config."""
    return LLMClient("providers.yaml")


# === 国外中转站 (code28.ccwu.cc) ===

@pytest.mark.integration
class TestOpenAIRelay:
    """OpenAI relay - GPT models via OpenAI Chat Completions."""

    def test_gpt_6_1_sol(self, llm_client):
        """Test gpt-6.1-sol (gpt-6.1-terra channel unavailable)."""
        response = llm_client.chat(
            provider="openai-relay",
            model="gpt-6.1-sol",
            messages=[{"role": "user", "content": "say ok"}],
            max_tokens=10,
        )
        assert response is not None
        assert response.content is not None
        assert len(response.content) > 0


@pytest.mark.integration
class TestAnthropicRelay:
    """Anthropic relay - Claude models via Anthropic Messages API."""

    def test_claude_haiku_5_5(self, llm_client):
        """Test claude-haiku-5-5 via Anthropic Messages."""
        response = llm_client.chat(
            provider="anthropic-relay",
            model="claude-haiku-5-5",
            messages=[{"role": "user", "content": "say ok"}],
            max_tokens=10,
        )
        assert response is not None
        assert response.content is not None
        assert len(response.content) > 0

    def test_claude_haiku_5_5_openai_format(self, llm_client):
        """Test claude-haiku-5-5 via OpenAI-compatible endpoint."""
        # anthropic-relay provider uses anthropic-messages api_type,
        # so this tests the same provider through client's chat method
        response = llm_client.chat(
            provider="anthropic-relay",
            model="claude-haiku-5-5",
            messages=[{"role": "user", "content": "say ok"}],
            max_tokens=10,
        )
        assert response is not None


@pytest.mark.integration
class TestGeminiRelay:
    """Gemini relay - Gemini models via OpenAI-compatible endpoint."""

    def test_gemini_4_hydrogen(self, llm_client):
        """Test gemini-4-hydrogen via OpenAI-compatible chat completions."""
        response = llm_client.chat(
            provider="gemini-relay",
            model="gemini-4-hydrogen",
            messages=[{"role": "user", "content": "say ok"}],
            max_tokens=10,
        )
        assert response is not None
        assert response.content is not None
        assert len(response.content) > 0


@pytest.mark.integration
class TestGrokRelay:
    """Grok relay - xAI models via OpenAI-compatible endpoint."""

    def test_grok_4_7(self, llm_client):
        """Test grok-4.7 via OpenAI-compatible chat completions."""
        response = llm_client.chat(
            provider="grok-relay",
            model="grok-4.7",
            messages=[{"role": "user", "content": "say ok"}],
            max_tokens=10,
        )
        assert response is not None
        assert response.content is not None
        assert len(response.content) > 0


# === 国内中转站 (api.teamorouter.cn) ===

@pytest.mark.integration
class TestChinaRelayProviders:
    """China relay - lightweight domestic models via OpenAI-compatible endpoint."""

    @pytest.mark.parametrize("provider,model", [
        ("deepseek", "deepseek-flash-1214"),
        ("glm", "glm-5.3-flash"),
        ("kimi", "kimi-k3"),
        ("doubao", "doubao-seed-2.1-lite"),
        ("mimo", "mimo-v2.6-flash"),
        ("minimax", "minimax-m3.1-flash"),
        ("qwen", "qwen3.8-flash"),
        ("hunyuan", "hy4-flash"),
    ])
    def test_china_relay_models(self, llm_client, provider, model):
        """Test each China relay lightweight model."""
        try:
            response = llm_client.chat(
                provider=provider,
                model=model,
                messages=[{"role": "user", "content": "say ok"}],
                max_tokens=100,  # reasoning models need more tokens
            )
            assert response is not None
            assert response.content is not None
            assert len(response.content) > 0
        except Exception as e:
            pytest.fail(f"{provider}/{model} failed: {e}")
