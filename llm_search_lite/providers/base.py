"""Base classes for LLM and Search providers."""

from abc import ABC, abstractmethod
from typing import Any, Iterator

from ..models import ChatResponse, SearchResponse


class BaseLLMProvider(ABC):
    """Abstract base class for all LLM providers."""

    name: str = "base"

    def __init__(self, config: dict[str, Any]):
        """Initialize provider with configuration.

        Args:
            config: Provider configuration dict from providers.yaml.
        """
        self.config = config
        self.api_key = config.get("api_key")
        self.base_url = config.get("base_url")

    @abstractmethod
    def chat(
        self,
        messages: list[dict],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> ChatResponse:
        """Synchronous chat completion.

        Args:
            messages: List of message dicts with "role" and "content".
            model: Model name.
            temperature: Sampling temperature.
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional provider-specific parameters.

        Returns:
            ChatResponse with unified format.
        """
        pass

    @abstractmethod
    def chat_stream(
        self,
        messages: list[dict],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> Iterator[ChatResponse]:
        """Streaming chat completion.

        Args:
            messages: List of message dicts.
            model: Model name.
            temperature: Sampling temperature.
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional provider-specific parameters.

        Yields:
            ChatResponse chunks.
        """
        pass

    def is_available(self) -> bool:
        """Check if provider is available (has valid credentials)."""
        return self.api_key is not None


class BaseSearchProvider(ABC):
    """Abstract base class for all Search providers."""

    name: str = "base"

    def __init__(self, config: dict[str, Any]):
        """Initialize provider with configuration.

        Args:
            config: Provider configuration dict from providers.yaml.
        """
        self.config = config
        self.api_key = config.get("api_key")
        self.base_url = config.get("base_url")

    @abstractmethod
    def search(
        self,
        query: str,
        max_results: int = 10,
        **kwargs,
    ) -> SearchResponse:
        """Search the web.

        Args:
            query: Search query string.
            max_results: Maximum number of results.
            **kwargs: Additional provider-specific parameters.

        Returns:
            SearchResponse with unified format.
        """
        pass

    def is_available(self) -> bool:
        """Check if provider is available (has valid credentials)."""
        return True  # Some providers (like DDG) don't need API key
