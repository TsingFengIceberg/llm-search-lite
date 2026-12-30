"""llm-search-lite: Lightweight unified client for LLM and Search APIs."""

from .client import LLMClient, SearchClient
from .models import ChatResponse, Message, SearchResponse, SearchResult
from .errors import AuthError, ConfigError, ProviderError, RateLimitError

__version__ = "0.1.0"
__all__ = [
    "LLMClient",
    "SearchClient",
    "ChatResponse",
    "Message",
    "SearchResponse",
    "SearchResult",
    "AuthError",
    "ConfigError",
    "ProviderError",
    "RateLimitError",
]
