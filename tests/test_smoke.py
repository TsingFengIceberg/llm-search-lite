"""Smoke tests for llm-search-lite package."""


def test_import():
    """Test that core classes can be imported."""
    from llm_search_lite import LLMClient, SearchClient

    assert LLMClient is not None
    assert SearchClient is not None
