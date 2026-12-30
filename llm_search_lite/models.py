"""Data models for llm-search-lite."""

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class Message:
    """Chat message format aligned with OpenAI."""
    role: str  # "system" | "user" | "assistant" | "tool"
    content: str
    name: Optional[str] = None
    tool_call_id: Optional[str] = None
    tool_calls: Optional[list[dict]] = None


@dataclass
class ChatResponse:
    """Unified LLM response format."""
    content: str
    model: str
    provider: str
    usage: Optional[dict[str, int]] = None
    finish_reason: Optional[str] = None
    tool_calls: Optional[list[dict]] = None
    raw: Optional[Any] = None


@dataclass
class SearchResult:
    """Single search result."""
    title: str
    url: str
    snippet: str
    score: Optional[float] = None
    published_date: Optional[str] = None
    source: Optional[str] = None
    content: Optional[str] = None  # full page content if available


@dataclass
class SearchResponse:
    """Unified search response format."""
    results: list[SearchResult]
    provider: str
    query: str
    success: bool = True
    error: Optional[str] = None
    latency_ms: Optional[float] = None
