"""Example: Using llm-search-lite as a Python package.

This shows how a developer would use llm-search-lite in their own project.
"""

# === Installation ===
# pip install llm-search-lite
# or: pip install git+https://github.com/TsingFengIceberg/llm-search-lite.git

# === Setup ===
# 1. Create providers.yaml in your project root (or any path)
# 2. Set environment variables for API keys
# 3. Import and use

from llm_search_lite import LLMClient, SearchClient

# Initialize clients with path to your providers.yaml
llm = LLMClient("providers.yaml")
search = SearchClient("providers.yaml")

# === LLM Usage ===

# Basic chat
response = llm.chat(
    provider="openai",        # provider name from providers.yaml
    model="gpt-6.3-astra",           # model name (e.g., gpt-6.3-astra, claude-sonnet-5-6, deepseek-chat)
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What is Python?"},
    ],
    temperature=0.7,
    max_tokens=500,
)
print(f"Response: {response.content}")
print(f"Model: {response.model}")
print(f"Usage: {response.usage}")

# Chat with automatic fallback (tries providers in order)
response = llm.chat_with_fallback(
    messages=[{"role": "user", "content": "Hello!"}],
    model="gpt-6.3-astra",
    providers=["openai", "anthropic"],  # try OpenAI first, then Anthropic
)
print(f"Fallback response: {response.content}")

# === Search Usage ===

# Basic search
results = search.search(
    query="latest AI news",
    providers=["tavily", "ddg"],  # try Tavily first, then DDG
    max_results=5,
)
print(f"Search success: {results.success}")
print(f"Provider used: {results.provider}")
for r in results.results:
    print(f"  - {r.title}")
    print(f"    {r.url}")
    print(f"    {r.snippet[:100]}...")

# === Custom Provider (OpenAI-compatible) ===
# Just add to providers.yaml, no code needed:
#
# llm_providers:
#   my-api:
#     api_key: ${MY_API_KEY}
#     base_url: https://my-api.example.com/v1
#     api_type: openai-completions
#
# Then use it:
# response = llm.chat(provider="my-api", model="some-model", messages=[...])

# === Custom Provider (Anthropic-compatible) ===
# llm_providers:
#   my-anthropic:
#     api_key: ${MY_API_KEY}
#     base_url: https://my-api.example.com
#     api_type: anthropic-messages
#
# response = llm.chat(provider="my-anthropic", model="claude-sonnet-5-6", messages=[...])

# === Error Handling ===
from llm_search_lite import ProviderError, ConfigError

try:
    response = llm.chat(
        provider="nonexistent",
        model="gpt-6.3-astra",
        messages=[{"role": "user", "content": "test"}],
    )
except ConfigError as e:
    print(f"Config error: {e}")
except ProviderError as e:
    print(f"Provider error: {e}")

# === Response Models ===
# ChatResponse fields:
#   content: str          - the response text
#   model: str            - model used
#   provider: str         - provider name
#   usage: dict | None    - token usage
#   finish_reason: str | None
#   tool_calls: list | None
#   raw: Any              - raw API response

# SearchResponse fields:
#   results: list[SearchResult] - search results
#   provider: str               - provider used
#   query: str                  - search query
#   success: bool               - whether search succeeded
#   error: str | None           - error message if failed
#   latency_ms: float | None    - response time

# SearchResult fields:
#   title: str
#   url: str
#   snippet: str
#   score: float | None
#   published_date: str | None
#   source: str | None
#   content: str | None
