"""GLM (Zhipu) Search provider."""

import time
from typing import Any

import requests

from ..base import BaseSearchProvider
from ...models import SearchResponse, SearchResult


class GLMSearchProvider(BaseSearchProvider):
    """GLM (Zhipu AI) Search API provider.

    Uses Zhipu's web_search tool endpoint.
    Docs: https://open.bigmodel.cn/dev/api/paas/v4/tools
    """

    name = "glm-search"

    def search(
        self,
        query: str,
        max_results: int = 10,
        **kwargs,
    ) -> SearchResponse:
        """Search the web via GLM Search API.

        Args:
            query: Search query string.
            max_results: Maximum number of results.
            **kwargs: Additional parameters.

        Returns:
            SearchResponse with unified format.
        """
        start = time.time()
        url = f"{self.base_url.rstrip('/')}/web_search"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "search_query": query,
            "count": max_results,
            **kwargs,
        }

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            return SearchResponse(
                results=[],
                provider=self.name,
                query=query,
                success=False,
                error=f"GLM search API request failed: {e}",
                latency_ms=(time.time() - start) * 1000,
            )

        results = []
        search_result = data.get("search_result", data)
        items = search_result.get("results", search_result.get("web_search", []))
        for item in items[:max_results]:
            results.append(
                SearchResult(
                    title=item.get("title", ""),
                    url=item.get("link", "") or item.get("url", ""),
                    snippet=item.get("content", "") or item.get("snippet", ""),
                    source="glm",
                )
            )

        return SearchResponse(
            results=results,
            provider=self.name,
            query=query,
            success=True,
            latency_ms=(time.time() - start) * 1000,
        )
