"""Tavily Search provider."""

import time
from typing import Any

import requests

from ..base import BaseSearchProvider
from ...errors import ProviderError
from ...models import SearchResponse, SearchResult


class TavilySearchProvider(BaseSearchProvider):
    """Tavily Search API provider.

    Docs: https://docs.tavily.com/docs/search-api-reference
    """

    name = "tavily"

    def search(
        self,
        query: str,
        max_results: int = 10,
        **kwargs,
    ) -> SearchResponse:
        """Search the web via Tavily API.

        Args:
            query: Search query string.
            max_results: Maximum number of results.
            **kwargs: Additional parameters (search_depth, include_answer, etc.).

        Returns:
            SearchResponse with unified format.
        """
        start = time.time()
        url = "https://api.tavily.com/search"

        payload = {
            "api_key": self.api_key,
            "query": query,
            "max_results": max_results,
            **kwargs,
        }

        try:
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            return SearchResponse(
                results=[],
                provider=self.name,
                query=query,
                success=False,
                error=f"Tavily API request failed: {e}",
                latency_ms=(time.time() - start) * 1000,
            )

        results = []
        for item in data.get("results", []):
            results.append(
                SearchResult(
                    title=item.get("title", ""),
                    url=item.get("url", ""),
                    snippet=item.get("content", ""),
                    score=item.get("score"),
                    source="tavily",
                )
            )

        return SearchResponse(
            results=results,
            provider=self.name,
            query=query,
            success=True,
            latency_ms=(time.time() - start) * 1000,
        )
