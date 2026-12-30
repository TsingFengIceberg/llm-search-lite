# llm-search-lite

Lightweight unified client for LLM and Search APIs.

轻量级 LLM 与搜索 API 统一客户端。

## Features

- **Unified Interface**: Single `LLMClient` and `SearchClient` for all providers
- **Lightweight**: Minimal dependencies (openai, anthropic, pyyaml, requests)
- **Extensible**: Support for custom providers via configuration
- **Type Safe**: Full type hints and data models

## Installation

```bash
pip install llm-search-lite
```

## Quick Start

### 1. Configuration

Copy `providers.example.yaml` to `providers.yaml` and fill in your API keys:

```bash
cp providers.example.yaml providers.yaml
```

### 2. Basic Usage

```python
from llm_search_lite import LLMClient, SearchClient, Message

# Initialize clients
llm = LLMClient("providers.yaml")
search = SearchClient("providers.yaml")

# LLM chat
messages = [
    {"role": "system", "content": "You are a helpful assistant"},
    {"role": "user", "content": "Hello!"}
]
response = llm.chat(
    provider="openai",
    model="gpt-4",
    messages=messages,
)
print(response.content)

# Search
results = search.search(
    query="latest AI news",
    providers=["tavily", "ddg"],
    max_results=5,
)
for r in results.results:
    print(f"{r.title}: {r.url}")
```

## Supported Providers

### LLM Providers

- **OpenAI**: GPT-4, GPT-3.5, etc.
- **Anthropic**: Claude 3, etc.
- **DeepSeek**: DeepSeek-V2, etc.
- **Kimi/Moonshot**: Kimi, Moonshot-v1
- **GLM/Zhipu**: GLM-4, etc.
- **Doubao**: Doubao models
- **Qwen**: Qwen models
- **Custom**: Any OpenAI-compatible or Anthropic-compatible endpoint

### Search Providers

- **Tavily**: AI-optimized search
- **Brave**: Privacy-focused search
- **DuckDuckGo**: No API key required
- **DeepSeek Search**: DeepSeek's search API
- **Kimi Search**: Kimi's search API
- **GLM Search**: GLM's search API
- **SearXNG**: Self-hosted metasearch

## Configuration

See `providers.example.yaml` for full configuration options.

### Environment Variables

API keys can be set via environment variables:

```bash
export OPENAI_API_KEY=sk-xxx
export DEEPSEEK_API_KEY=sk-xxx
export ANTHROPIC_API_KEY=sk-ant-xxx
```

Then reference them in `providers.yaml`:

```yaml
llm_providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
```

## Custom Providers

### OpenAI-compatible

Any OpenAI-compatible API can be used without writing code:

```yaml
llm_providers:
  my-custom-api:
    api_key: ${MY_API_KEY}
    base_url: https://my-api.example.com/v1
    api_type: openai-completions
```

### Anthropic-compatible

```yaml
llm_providers:
  my-anthropic-api:
    api_key: ${MY_API_KEY}
    base_url: https://my-api.example.com
    api_type: anthropic-messages
```

## API Reference

### LLMClient

```python
class LLMClient:
    def __init__(self, config_path: str = "providers.yaml")
    
    def chat(
        self,
        provider: str,
        model: str,
        messages: list[dict],
        **kwargs
    ) -> ChatResponse
    
    def chat_with_fallback(
        self,
        messages: list[dict],
        model: str,
        providers: list[str] | None = None,
        **kwargs
    ) -> ChatResponse
```

### SearchClient

```python
class SearchClient:
    def __init__(self, config_path: str = "providers.yaml")
    
    def search(
        self,
        query: str,
        providers: list[str] | None = None,
        max_results: int = 10,
        **kwargs
    ) -> SearchResponse
```

## Testing

```bash
# Run unit tests
pytest tests/ -v

# Run integration tests (requires API keys)
pytest tests/ -v -m integration
```

## License

MIT License

## Author

Wu Gang
