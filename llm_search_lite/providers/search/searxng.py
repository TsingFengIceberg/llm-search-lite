"""SearXNG Search provider (self-hosted metasearch)."""

import time
from typing import Any

import requests

from ..base import BaseSearchProvider
from ...models import SearchResponse, SearchResult


class SearXNGSearchProvider(BaseSearchProvider):
    """SearXNG Search provider (self-hosted metasearch engine).

    SearXNG is a free internet metasearch engine that aggregates results
    from multiple search engines. Can be self-hosted or use public instances.

    Docs: https://docs.searxng.org/
    """

    name = "searxng"

    def search(
        self,
        query: str,
        max_results: int = 10,
        **kwargs,
    ) -> SearchResponse:
        """Search the web via SearXNG instance.

        Args:
            query: Search query string.
            max_results: Maximum number of results.
            **kwargs: Additional parameters (language, categories, etc.).

        Returns:
            SearchResponse with unified format.
        """
        start = time.time()
        base = self.base_url.rstrip("/")
        url = f"{base}/search"

        params = {
            "q": query,
            "format": "json",
            "pageno": 1,
            **kwargs,
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            return SearchResponse(
                results=[],
                provider=self.name,
                query=query,
                success=False,
                error=f"SearXNG API request failed: {e}",
                latency_ms=(time.time() - start) * 1000,
            )

        results = []
        for item in data.get("results", [])[:max_results]:
            results.append(
                SearchResult(
                    title=item.get("title", ""),
                    url=item.get("url", ""),
                    snippet=item.get("content", ""),
                    score=item.get("score"),
                    source=item.get("engine", "searxng"),
                )
            )

        return SearchResponse(
            results=results,
            provider=self.name,
            query=query,
            success=True,
            latency_ms=(time.time() - start) * 1000,
        )

    def is_available(self) -> bool:
        """SearXNG is available if base_url is configured."""
        return self.base_url is not None
