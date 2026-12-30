"""Unit tests for llm_search_lite.models."""

from llm_search_lite.models import (
    ChatResponse,
    Message,
    SearchResponse,
    SearchResult,
)


class TestMessage:
    def test_message_basic(self):
        msg = Message(role="user", content="Hello")
        assert msg.role == "user"
        assert msg.content == "Hello"
        assert msg.name is None
        assert msg.tool_call_id is None
        assert msg.tool_calls is None

    def test_message_with_all_fields(self):
        msg = Message(
            role="assistant",
            content="I'll help you",
            name="assistant",
            tool_call_id="call_123",
            tool_calls=[{"id": "call_123", "type": "function"}],
        )
        assert msg.role == "assistant"
        assert msg.content == "I'll help you"
        assert msg.name == "assistant"
        assert msg.tool_call_id == "call_123"
        assert len(msg.tool_calls) == 1


class TestChatResponse:
    def test_chat_response_basic(self):
        resp = ChatResponse(
            content="Hello!",
            model="gpt-6.3-astra",
            provider="openai",
        )
        assert resp.content == "Hello!"
        assert resp.model == "gpt-6.3-astra"
        assert resp.provider == "openai"
        assert resp.usage is None
        assert resp.finish_reason is None
        assert resp.tool_calls is None
        assert resp.raw is None

    def test_chat_response_full(self):
        resp = ChatResponse(
            content="Hello!",
            model="gpt-6.3-astra",
            provider="openai",
            usage={"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
            finish_reason="stop",
            tool_calls=[{"id": "call_123"}],
            raw={"id": "chatcmpl-123"},
        )
        assert resp.usage["total_tokens"] == 15
        assert resp.finish_reason == "stop"
        assert len(resp.tool_calls) == 1


class TestSearchResult:
    def test_search_result_basic(self):
        result = SearchResult(
            title="Test Result",
            url="https://example.com",
            snippet="This is a test snippet",
        )
        assert result.title == "Test Result"
        assert result.url == "https://example.com"
        assert result.snippet == "This is a test snippet"
        assert result.score is None
        assert result.published_date is None
        assert result.source is None
        assert result.content is None

    def test_search_result_full(self):
        result = SearchResult(
            title="Test Result",
            url="https://example.com",
            snippet="Snippet",
            score=0.95,
            published_date="2024-01-01",
            source="tavily",
            content="Full page content",
        )
        assert result.score == 0.95
        assert result.published_date == "2024-01-01"
        assert result.source == "tavily"
        assert result.content == "Full page content"


class TestSearchResponse:
    def test_search_response_basic(self):
        resp = SearchResponse(
            results=[],
            provider="tavily",
            query="test query",
        )
        assert resp.results == []
        assert resp.provider == "tavily"
        assert resp.query == "test query"
        assert resp.success is True
        assert resp.error is None
        assert resp.latency_ms is None

    def test_search_response_with_results(self):
        results = [
            SearchResult(title="Result 1", url="https://example.com/1", snippet="Snippet 1"),
            SearchResult(title="Result 2", url="https://example.com/2", snippet="Snippet 2"),
        ]
        resp = SearchResponse(
            results=results,
            provider="tavily",
            query="test",
            latency_ms=150.5,
        )
        assert len(resp.results) == 2
        assert resp.latency_ms == 150.5

    def test_search_response_error(self):
        resp = SearchResponse(
            results=[],
            provider="tavily",
            query="test",
            success=False,
            error="API rate limit exceeded",
        )
        assert resp.success is False
        assert resp.error == "API rate limit exceeded"
