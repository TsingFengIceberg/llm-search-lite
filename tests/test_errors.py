"""Unit tests for llm_search_lite.errors."""

from llm_search_lite.errors import (
    AuthError,
    ConfigError,
    ProviderError,
    RateLimitError,
)


class TestProviderError:
    def test_provider_error_is_exception(self):
        """Test ProviderError is an Exception."""
        error = ProviderError("Test error")
        assert isinstance(error, Exception)
        assert str(error) == "Test error"

    def test_auth_error_is_provider_error(self):
        """Test AuthError inherits from ProviderError."""
        error = AuthError("Invalid API key")
        assert isinstance(error, ProviderError)
        assert isinstance(error, Exception)

    def test_rate_limit_error_is_provider_error(self):
        """Test RateLimitError inherits from ProviderError."""
        error = RateLimitError("Rate limit exceeded")
        assert isinstance(error, ProviderError)
        assert isinstance(error, Exception)


class TestConfigError:
    def test_config_error_is_exception(self):
        """Test ConfigError is an Exception."""
        error = ConfigError("Config file not found")
        assert isinstance(error, Exception)
        assert str(error) == "Config file not found"

    def test_config_error_not_provider_error(self):
        """Test ConfigError is not a ProviderError."""
        error = ConfigError("Config file not found")
        assert not isinstance(error, ProviderError)
