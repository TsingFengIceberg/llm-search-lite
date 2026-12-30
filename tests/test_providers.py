"""Unit tests for llm_search_lite.providers registry."""

import pytest

from llm_search_lite.errors import ConfigError
from llm_search_lite.providers import (
    PROVIDER_REGISTRY,
    get_provider_class,
    get_search_provider_class,
    import_provider_class,
)


class TestProviderRegistry:
    def test_registry_has_llm_providers(self):
        """Test registry contains expected LLM providers."""
        assert "openai" in PROVIDER_REGISTRY
        assert "anthropic" in PROVIDER_REGISTRY
        assert "deepseek" in PROVIDER_REGISTRY
        assert "kimi" in PROVIDER_REGISTRY
        assert "glm" in PROVIDER_REGISTRY

    def test_registry_has_search_providers(self):
        """Test registry contains expected search providers."""
        assert "tavily" in PROVIDER_REGISTRY
        assert "brave" in PROVIDER_REGISTRY
        assert "ddg" in PROVIDER_REGISTRY
        assert "deepseek-search" in PROVIDER_REGISTRY
        assert "searxng" in PROVIDER_REGISTRY


class TestGetProviderClass:
    def test_get_provider_class_openai(self):
        """Test getting OpenAI provider class."""
        config = {"api_key": "sk-test", "base_url": "https://api.openai.com/v1"}
        cls = get_provider_class("openai", config)
        assert cls.__name__ == "OpenAIProvider"

    def test_get_provider_class_anthropic(self):
        """Test getting Anthropic provider class."""
        config = {"api_key": "sk-ant-test"}
        cls = get_provider_class("anthropic", config)
        assert cls.__name__ == "AnthropicProvider"

    def test_get_provider_class_with_provider_class_override(self):
        """Test provider_class in config overrides registry lookup."""
        config = {
            "api_key": "sk-test",
            "base_url": "https://custom.api.com/v1",
            "provider_class": "openai",
        }
        cls = get_provider_class("custom-provider", config)
        assert cls.__name__ == "OpenAIProvider"

    def test_get_provider_class_api_type_detection(self):
        """Test api_type auto-detection."""
        config = {
            "api_key": "sk-test",
            "base_url": "https://custom.api.com/v1",
            "api_type": "openai-completions",
        }
        cls = get_provider_class("custom", config)
        assert cls.__name__ == "OpenAIProvider"

    def test_get_provider_class_anthropic_api_type(self):
        """Test api_type anthropic-messages detection."""
        config = {
            "api_key": "sk-ant-test",
            "api_type": "anthropic-messages",
        }
        cls = get_provider_class("custom", config)
        assert cls.__name__ == "AnthropicProvider"

    def test_get_provider_class_not_found(self):
        """Test error when provider cannot be resolved."""
        config = {"api_key": "sk-test", "api_type": "unknown-type"}
        with pytest.raises(ConfigError, match="Cannot resolve LLM provider"):
            get_provider_class("nonexistent", config)


class TestGetSearchProviderClass:
    def test_get_search_provider_class_tavily(self):
        """Test getting Tavily search provider class."""
        config = {"api_key": "tvly-test"}
        cls = get_search_provider_class("tavily", config)
        assert cls.__name__ == "TavilySearchProvider"

    def test_get_search_provider_class_ddg(self):
        """Test getting DDG search provider class."""
        config = {}
        cls = get_search_provider_class("ddg", config)
        assert cls.__name__ == "DDGSearchProvider"

    def test_get_search_provider_class_with_override(self):
        """Test provider_class override for search."""
        config = {
            "api_key": "sk-test",
            "provider_class": "tavily",
        }
        cls = get_search_provider_class("custom-search", config)
        assert cls.__name__ == "TavilySearchProvider"

    def test_get_search_provider_class_not_found(self):
        """Test error when search provider cannot be resolved."""
        config = {}
        with pytest.raises(ConfigError, match="Cannot resolve search provider"):
            get_search_provider_class("nonexistent", config)


class TestImportProviderClass:
    def test_import_provider_class_valid(self):
        """Test importing valid provider class."""
        path = "llm_search_lite.providers.llm.openai.OpenAIProvider"
        cls = import_provider_class(path)
        assert cls.__name__ == "OpenAIProvider"

    def test_import_provider_class_invalid_module(self):
        """Test error when module doesn't exist."""
        path = "nonexistent.module.Provider"
        with pytest.raises(ConfigError, match="Failed to import provider class"):
            import_provider_class(path)

    def test_import_provider_class_invalid_class(self):
        """Test error when class doesn't exist in module."""
        path = "llm_search_lite.providers.llm.openai.NonExistentProvider"
        with pytest.raises(ConfigError, match="Failed to import provider class"):
            import_provider_class(path)
