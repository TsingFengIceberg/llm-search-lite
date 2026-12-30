"""Integration tests for search providers.

Requires .env file with valid API keys and providers.yaml.
Run with: pytest -v -m integration
"""

import pytest
from llm_search_lite.client import SearchClient


@pytest.fixture
def search_client():
    """Create Search client from real config."""
    return SearchClient("providers.yaml")


@pytest.mark.integration
class TestTavilySearch:
    """Tavily search provider integration tests."""

    def test_tavily_basic_search(self, search_client):
        """Test basic Tavily search."""
        response = search_client.search(
            query="python programming",
            providers=["tavily"],
            max_results=3,
        )
        assert response.success
        assert response.provider == "tavily"
        assert len(response.results) > 0
        assert response.results[0].title is not None
        assert response.results[0].url is not None


@pytest.mark.integration
class TestDeepSeekSearch:
    """DeepSeek search provider integration tests."""

    def test_deepseek_basic_search(self, search_client):
        """Test basic DeepSeek search."""
        response = search_client.search(
            query="python programming",
            providers=["deepseek-search"],
            max_results=3,
        )
        assert response.success
        assert response.provider == "deepseek-search"
        assert len(response.results) > 0
        assert response.results[0].title is not None
        assert response.results[0].url is not None


@pytest.mark.integration
class TestDDGSearch:
    """DuckDuckGo search provider integration tests."""

    def test_ddg_basic_search(self, search_client):
        """Test basic DDG search."""
        response = search_client.search(
            query="python programming",
            providers=["ddg"],
            max_results=3,
        )
        assert response.success
        assert response.provider == "ddg"
        assert len(response.results) > 0
        assert response.results[0].title is not None
        assert response.results[0].url is not None


@pytest.mark.integration
class TestSearchFailover:
    """Test search client failover mechanism."""

    def test_search_with_failover(self, search_client):
        """Test that search client tries multiple providers."""
        response = search_client.search(
            query="python programming",
            providers=["tavily", "ddg"],
            max_results=3,
        )
        assert response.success
        assert response.provider in ["tavily", "ddg"]
        assert len(response.results) > 0
