"""Kimi (Moonshot) Search provider."""

import time
from typing import Any

import requests

from ..base import BaseSearchProvider
from ...models import SearchResponse, SearchResult


class KimiSearchProvider(BaseSearchProvider):
    """Kimi (Moonshot AI) Search API provider.

    Uses Moonshot's built-in search tool endpoint.
    Docs: https://platform.moonshot.cn/docs/api/chat
    """

    name = "kimi-search"

    def search(
        self,
        query: str,
        max_results: int = 10,
        **kwargs,
    ) -> SearchResponse:
        """Search the web via Kimi Search API.

        Args:
            query: Search query string.
            max_results: Maximum number of results.
            **kwargs: Additional parameters.

        Returns:
            SearchResponse with unified format.
        """
        start = time.time()
        url = f"{self.base_url.rstrip('/')}/tools/search"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "query": query,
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
                error=f"Kimi search API request failed: {e}",
                latency_ms=(time.time() - start) * 1000,
            )

        results = []
        for item in data.get("results", [])[:max_results]:
            results.append(
                SearchResult(
                    title=item.get("title", ""),
                    url=item.get("url", ""),
                    snippet=item.get("snippet") or item.get("summary", ""),
                    score=item.get("score") or item.get("rerank_score"),
                    published_date=item.get("date"),
                    source=item.get("site_name", "kimi"),
                    content=item.get("content"),
                )
            )

        return SearchResponse(
            results=results,
            provider=self.name,
            query=query,
            success=True,
            latency_ms=(time.time() - start) * 1000,
        )
