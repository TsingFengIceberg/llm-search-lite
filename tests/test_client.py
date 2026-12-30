"""Tests for LLMClient and SearchClient."""

import pytest
from unittest.mock import Mock, patch

from llm_search_lite.client import LLMClient, SearchClient
from llm_search_lite.errors import ConfigError
from llm_search_lite.models import ChatResponse, SearchResponse, SearchResult


class TestLLMClient:
    """Tests for LLMClient."""

    def test_init_with_config(self, tmp_path):
        """Test LLMClient initialization with config file."""
        config_file = tmp_path / "providers.yaml"
        config_file.write_text("""
llm_providers:
  test:
    api_key: test-key
    base_url: https://test.com
""")

        client = LLMClient(str(config_file))
        assert client.config is not None

    def test_chat_success(self, tmp_path):
        """Test successful chat call."""
        config_file = tmp_path / "providers.yaml"
        config_file.write_text("""
llm_providers:
  test:
    api_key: test-key
    base_url: https://test.com
""")

        client = LLMClient(str(config_file))

        # Mock provider
        mock_provider = Mock()
        mock_provider.chat.return_value = ChatResponse(
            content="Hello",
            model="test-model",
            provider="test",
        )

        with patch.object(client, "_get_provider", return_value=mock_provider):
            response = client.chat(
                provider="test",
                model="test-model",
                messages=[{"role": "user", "content": "Hi"}],
            )

            assert response.content == "Hello"
            assert response.provider == "test"

    def test_chat_with_fallback_success(self, tmp_path):
        """Test chat_with_fallback returns first successful response."""
        config_file = tmp_path / "providers.yaml"
        config_file.write_text("""
llm_providers:
  provider1:
    api_key: key1
  provider2:
    api_key: key2
default_llm_providers:
  - provider1
  - provider2
""")

        client = LLMClient(str(config_file))

        # Mock providers
        mock_provider1 = Mock()
        mock_provider1.chat.side_effect = Exception("Provider 1 failed")

        mock_provider2 = Mock()
        mock_provider2.chat.return_value = ChatResponse(
            content="Hello from provider 2",
            model="test-model",
            provider="provider2",
        )

        def mock_get_provider(name):
            if name == "provider1":
                return mock_provider1
            elif name == "provider2":
                return mock_provider2

        with patch.object(client, "_get_provider", side_effect=mock_get_provider):
            response = client.chat_with_fallback(
                messages=[{"role": "user", "content": "Hi"}],
                model="test-model",
            )

            assert response.content == "Hello from provider 2"
            assert response.provider == "provider2"

    def test_chat_with_fallback_all_fail(self, tmp_path):
        """Test chat_with_fallback raises error when all providers fail."""
        config_file = tmp_path / "providers.yaml"
        config_file.write_text("""
llm_providers:
  provider1:
    api_key: key1
  provider2:
    api_key: key2
default_llm_providers:
  - provider1
  - provider2
""")

        client = LLMClient(str(config_file))

        # Mock providers that all fail
        mock_provider1 = Mock()
        mock_provider1.chat.side_effect = Exception("Provider 1 failed")

        mock_provider2 = Mock()
        mock_provider2.chat.side_effect = Exception("Provider 2 failed")

        def mock_get_provider(name):
            if name == "provider1":
                return mock_provider1
            elif name == "provider2":
                return mock_provider2

        with patch.object(client, "_get_provider", side_effect=mock_get_provider):
            with pytest.raises(Exception):
                client.chat_with_fallback(
                    messages=[{"role": "user", "content": "Hi"}],
                    model="test-model",
                )

    def test_get_provider_not_found(self, tmp_path):
        """Test _get_provider raises ConfigError for unknown provider."""
        config_file = tmp_path / "providers.yaml"
        config_file.write_text("""
llm_providers:
  test:
    api_key: test-key
""")

        client = LLMClient(str(config_file))

        with pytest.raises(ConfigError, match="Provider 'unknown' not found"):
            client._get_provider("unknown")

    def test_get_provider_caches_instance(self, tmp_path):
        """Test _get_provider caches provider instances."""
        config_file = tmp_path / "providers.yaml"
        config_file.write_text("""
llm_providers:
  test:
    api_key: test-key
    provider_class: openai
""")

        client = LLMClient(str(config_file))

        # Mock the provider class
        with patch("llm_search_lite.providers.import_provider_class") as mock_import:
            mock_provider_class = Mock()
            mock_import.return_value = mock_provider_class

            provider1 = client._get_provider("test")
            provider2 = client._get_provider("test")

            assert provider1 is provider2  # Same instance
            assert mock_import.call_count == 1  # Only imported once


class TestSearchClient:
    """Tests for SearchClient."""

    def test_init_with_config(self, tmp_path):
        """Test SearchClient initialization with config file."""
        config_file = tmp_path / "providers.yaml"
        config_file.write_text("""
search_providers:
  test:
    api_key: test-key
""")

        client = SearchClient(str(config_file))
        assert client.config is not None

    def test_search_success(self, tmp_path):
        """Test successful search call."""
        config_file = tmp_path / "providers.yaml"
        config_file.write_text("""
search_providers:
  test:
    api_key: test-key
""")

        client = SearchClient(str(config_file))

        # Mock provider
        mock_provider = Mock()
        mock_provider.search.return_value = SearchResponse(
            results=[SearchResult(title="Test", url="https://test.com", snippet="Test snippet")],
            provider="test",
            query="test query",
            success=True,
        )

        with patch.object(client, "_get_provider", return_value=mock_provider):
            response = client.search(
                query="test query",
                providers=["test"],
            )

            assert response.success is True
            assert len(response.results) == 1
            assert response.results[0].title == "Test"

    def test_search_failover(self, tmp_path):
        """Test search failover to next provider."""
        config_file = tmp_path / "providers.yaml"
        config_file.write_text("""
search_providers:
  provider1:
    api_key: key1
  provider2:
    api_key: key2
default_search_providers:
  - provider1
  - provider2
""")

        client = SearchClient(str(config_file))

        # Mock providers
        mock_provider1 = Mock()
        mock_provider1.search.return_value = SearchResponse(
            results=[],
            provider="provider1",
            query="test",
            success=False,
        )

        mock_provider2 = Mock()
        mock_provider2.search.return_value = SearchResponse(
            results=[SearchResult(title="Result", url="https://result.com", snippet="Snippet")],
            provider="provider2",
            query="test",
            success=True,
        )

        def mock_get_provider(name):
            if name == "provider1":
                return mock_provider1
            elif name == "provider2":
                return mock_provider2

        with patch.object(client, "_get_provider", side_effect=mock_get_provider):
            response = client.search(query="test")

            assert response.success is True
            assert response.provider == "provider2"
            assert len(response.results) == 1

    def test_search_all_fail(self, tmp_path):
        """Test search returns failure when all providers fail."""
        config_file = tmp_path / "providers.yaml"
        config_file.write_text("""
search_providers:
  provider1:
    api_key: key1
default_search_providers:
  - provider1
""")

        client = SearchClient(str(config_file))

        # Mock provider that fails
        mock_provider = Mock()
        mock_provider.search.side_effect = Exception("Provider failed")

        with patch.object(client, "_get_provider", return_value=mock_provider):
            response = client.search(query="test")

            assert response.success is False
            assert response.provider == "none"
            assert response.error == "All providers failed"

    def test_get_provider_not_found(self, tmp_path):
        """Test _get_provider raises ConfigError for unknown provider."""
        config_file = tmp_path / "providers.yaml"
        config_file.write_text("""
search_providers:
  test:
    api_key: test-key
""")

        client = SearchClient(str(config_file))

        with pytest.raises(ConfigError, match="Search provider 'unknown' not found"):
            client._get_provider("unknown")
