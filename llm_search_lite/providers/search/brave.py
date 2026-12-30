"""Brave Search provider."""

import time
from typing import Any

import requests

from ..base import BaseSearchProvider
from ...errors import ProviderError
from ...models import SearchResponse, SearchResult


class BraveSearchProvider(BaseSearchProvider):
    """Brave Search API provider.

    Docs: https://api.search.brave.com/app/documentation/web-search/get-started
    """

    name = "brave"

    def search(
        self,
        query: str,
        max_results: int = 10,
        **kwargs,
    ) -> SearchResponse:
        """Search the web via Brave Search API.

        Args:
            query: Search query string.
            max_results: Maximum number of results.
            **kwargs: Additional parameters (country, search_lang, etc.).

        Returns:
            SearchResponse with unified format.
        """
        start = time.time()
        url = "https://api.search.brave.com/res/v1/web/search"

        headers = {
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "X-Subscription-Token": self.api_key,
        }

        params = {
            "q": query,
            "count": max_results,
            **kwargs,
        }

        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            return SearchResponse(
                results=[],
                provider=self.name,
                query=query,
                success=False,
                error=f"Brave API request failed: {e}",
                latency_ms=(time.time() - start) * 1000,
            )

        results = []
        web_results = data.get("web", {}).get("results", [])
        for item in web_results[:max_results]:
            results.append(
                SearchResult(
                    title=item.get("title", ""),
                    url=item.get("url", ""),
                    snippet=item.get("description", ""),
                    source="brave",
                )
            )

        return SearchResponse(
            results=results,
            provider=self.name,
            query=query,
            success=True,
            latency_ms=(time.time() - start) * 1000,
        )
