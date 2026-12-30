"""Client implementations for LLM and Search providers."""

from typing import Any, Iterator

from .config import load_config
from .errors import ConfigError
from .models import ChatResponse, SearchResponse
from .providers import get_provider_class, get_search_provider_class


class LLMClient:
    """Unified LLM client with provider management and fallback support."""

    def __init__(self, config: str | dict | None = None):
        """Initialize LLM client.

        Args:
            config: Can be:
                - dict: Configuration dictionary directly
                - str: Path to YAML configuration file
                - None: Search default paths (./providers.yaml, ~/.config/llm-search-lite/providers.yaml)
        """
        self.config = load_config(config)
        self._providers: dict[str, Any] = {}

    def chat(
        self,
        provider: str,
        model: str,
        messages: list[dict],
        **kwargs,
    ) -> ChatResponse:
        """Call LLM provider's chat method.

        Args:
            provider: Provider name (e.g., "openai", "deepseek").
            model: Model name (e.g., "gpt-6.3-astra", "deepseek-chat").
            messages: List of message dicts with "role" and "content".
            **kwargs: Additional parameters (temperature, max_tokens, etc.).

        Returns:
            ChatResponse with unified format.

        Raises:
            ConfigError: If provider not found in config.
            ProviderError: If provider call fails.
        """
        p = self._get_provider(provider)
        return p.chat(messages, model, **kwargs)

    def chat_stream(
        self,
        provider: str,
        model: str,
        messages: list[dict],
        **kwargs,
    ) -> Iterator[ChatResponse]:
        """Stream chat completion from LLM provider.

        Args:
            provider: Provider name (e.g., "openai", "deepseek").
            model: Model name (e.g., "gpt-6.3-astra", "deepseek-chat").
            messages: List of message dicts with "role" and "content".
            **kwargs: Additional parameters (temperature, max_tokens, etc.).

        Yields:
            ChatResponse chunks with partial content.

        Raises:
            ConfigError: If provider not found in config.
            ProviderError: If provider call fails.
        """
        p = self._get_provider(provider)
        yield from p.chat_stream(messages, model, **kwargs)

    def chat_with_fallback(
        self,
        messages: list[dict],
        model: str,
        providers: list[str] | None = None,
        **kwargs,
    ) -> ChatResponse:
        """Call LLM with fallback providers.

        Args:
            messages: List of message dicts.
            model: Model name.
            providers: List of provider names to try in order.
                      If None, uses default_llm_providers from config.
            **kwargs: Additional parameters.

        Returns:
            ChatResponse from first successful provider.

        Raises:
            RuntimeError: If all providers fail.
        """
        providers = providers or self.config.get("default_llm_providers", [])
        last_error = None

        for provider_name in providers:
            try:
                return self.chat(provider_name, model, messages, **kwargs)
            except Exception as e:
                last_error = e
                continue

        raise last_error or RuntimeError("All providers failed")

    def _get_provider(self, name: str) -> Any:
        """Get or create provider instance (cached)."""
        if name not in self._providers:
            if name not in self.config.get("llm_providers", {}):
                raise ConfigError(f"Provider '{name}' not found in config")

            provider_config = self.config["llm_providers"][name]
            provider_cls = get_provider_class(name, provider_config)
            self._providers[name] = provider_cls(provider_config)

        return self._providers[name]


class SearchClient:
    """Unified Search client with provider management and failover."""

    def __init__(self, config: str | dict | None = None):
        """Initialize Search client.

        Args:
            config: Can be:
                - dict: Configuration dictionary directly
                - str: Path to YAML configuration file
                - None: Search default paths (./providers.yaml, ~/.config/llm-search-lite/providers.yaml)
        """
        self.config = load_config(config)
        self._providers: dict[str, Any] = {}

    def search(
        self,
        query: str,
        providers: list[str] | None = None,
        max_results: int = 10,
        **kwargs,
    ) -> SearchResponse:
        """Search with automatic failover.

        Args:
            query: Search query string.
            providers: List of provider names to try in order.
                      If None, uses default_search_providers from config.
            max_results: Maximum number of results.
            **kwargs: Additional parameters.

        Returns:
            SearchResponse with results from first successful provider.
        """
        providers = providers or self.config.get("default_search_providers", [])

        for provider_name in providers:
            try:
                provider = self._get_provider(provider_name)
                response = provider.search(query, max_results, **kwargs)
                if response.success and response.results:
                    return response
            except Exception:
                continue

        return SearchResponse(
            results=[],
            provider="none",
            query=query,
            success=False,
            error="All providers failed",
        )

    def _get_provider(self, name: str) -> Any:
        """Get or create provider instance (cached)."""
        if name not in self._providers:
            if name not in self.config.get("search_providers", {}):
                raise ConfigError(f"Search provider '{name}' not found in config")

            provider_config = self.config["search_providers"][name]
            provider_cls = get_search_provider_class(name, provider_config)
            self._providers[name] = provider_cls(provider_config)

        return self._providers[name]
