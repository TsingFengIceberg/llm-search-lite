"""DuckDuckGo Search provider (no API key needed)."""

import time
from typing import Any

from ddgs import DDGS

from ..base import BaseSearchProvider
from ...models import SearchResponse, SearchResult


class DDGSearchProvider(BaseSearchProvider):
    """DuckDuckGo Search provider using ddgs library.

    No API key required. Uses DuckDuckGo's unofficial search API.
    """

    name = "ddg"

    def __init__(self, config: dict[str, Any]):
        """Initialize DDG provider."""
        super().__init__(config)
        self.api_key = None  # DDG doesn't need API key

    def search(
        self,
        query: str,
        max_results: int = 10,
        **kwargs,
    ) -> SearchResponse:
        """Search the web via DuckDuckGo.

        Args:
            query: Search query string.
            max_results: Maximum number of results.
            **kwargs: Additional parameters (region, safesearch, etc.).

        Returns:
            SearchResponse with unified format.
        """
        start = time.time()

        try:
            results = []
            with DDGS() as ddgs:
                for r in ddgs.text(
                    query,
                    max_results=max_results,
                    **kwargs,
                ):
                    results.append(
                        SearchResult(
                            title=r.get("title", ""),
                            url=r.get("href", ""),
                            snippet=r.get("body", ""),
                            source="ddg",
                        )
                    )
        except Exception as e:
            return SearchResponse(
                results=[],
                provider=self.name,
                query=query,
                success=False,
                error=f"DDG search failed: {e}",
                latency_ms=(time.time() - start) * 1000,
            )

        return SearchResponse(
            results=results,
            provider=self.name,
            query=query,
            success=True,
            latency_ms=(time.time() - start) * 1000,
        )

    def is_available(self) -> bool:
        """DDG is always available (no API key needed)."""
        return True
