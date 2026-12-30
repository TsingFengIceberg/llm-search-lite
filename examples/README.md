# llm-search-lite Examples

This directory contains usage examples for llm-search-lite.

## Files

- `basic_usage.py` - Basic LLM and Search usage
- `advanced_usage.py` - Advanced features: fallback, streaming, custom providers

## Running Examples

1. Copy `providers.example.yaml` to `providers.yaml` and configure your API keys
2. Set required environment variables
3. Run the example:

```bash
python examples/basic_usage.py
python examples/advanced_usage.py
```

## Example: Basic Usage

```python
from llm_search_lite import LLMClient, SearchClient

# Initialize
llm = LLMClient("providers.yaml")
search = SearchClient("providers.yaml")

# LLM chat
response = llm.chat(
    provider="openai",
    model="gpt-6.3-astra",
    messages=[{"role": "user", "content": "Hello!"}],
)
print(response.content)

# Search
results = search.search(
    query="AI news",
    providers=["tavily", "ddg"],
    max_results=5,
)
for r in results.results:
    print(f"{r.title}: {r.url}")
```

## Example: Streaming

```python
# Stream LLM response
for chunk in llm.chat_stream(
    provider="openai",
    model="gpt-6.3-astra",
    messages=[{"role": "user", "content": "Tell me a story"}],
):
    print(chunk.content, end="", flush=True)
```

## Example: Fallback

```python
# Try multiple providers in order
response = llm.chat_with_fallback(
    messages=[{"role": "user", "content": "Hello"}],
    model="gpt-6.3-astra",
    providers=["openai", "anthropic", "deepseek"],
)

# Search with fallback
results = search.search(
    query="test",
    providers=["tavily", "brave", "ddg"],
)
```

## Example: Dict Config

```python
config = {
    "llm_providers": {
        "openai": {
            "api_key": "${OPENAI_API_KEY}",
            "base_url": "https://api.openai.com/v1",
            "api_type": "openai-completions",
        }
    }
}

llm = LLMClient(config)
```
