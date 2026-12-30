"""Exception types for llm-search-lite."""


class ProviderError(Exception):
    """Base exception for provider-related errors."""
    pass


class AuthError(ProviderError):
    """API key is invalid or expired."""
    pass


class RateLimitError(ProviderError):
    """Rate limit exceeded."""
    pass


class ConfigError(Exception):
    """Configuration file is invalid or missing."""
    pass
