<p align="center">
  English | <a href="./README.md">中文</a>
</p>

<h1 align="center">llm-search-lite</h1>

<p align="center">
  Lightweight unified client for LLM and Search APIs.
</p>

## Features

- **Unified Interface**: Single `LLMClient` and `SearchClient` for all providers
- **Flexible Configuration**: Dict config or YAML file, with `${ENV_VAR}` support
- **Lightweight**: Minimal dependencies (openai, anthropic, pyyaml, requests, ddgs)
- **Extensible**: Support for custom providers via configuration
- **Type Safe**: Full type hints and data models
- **Failover**: Automatic provider fallback for both LLM and Search

## Installation

```bash
# Install from GitHub
pip install git+https://github.com/TsingFengIceberg/llm-search-lite.git

# Or clone and install locally
cd llm-search-lite
pip install -e .
```

## Quick Start

llm-search-lite has two configuration methods:

### Dict Configuration (Recommended)

Pass configuration directly as a Python dict. API keys can use `${ENV_VAR}` syntax to read from environment variables:

```python
from llm_search_lite import LLMClient, SearchClient

# Configuration example
config = {
    "llm_providers": {
        "openai": {
            "api_key": "${OPENAI_API_KEY}",
            "base_url": "https://api.openai.com/v1",
            "api_type": "openai-completions",
        },
        "anthropic": {
            "api_key": "${ANTHROPIC_API_KEY}",
            "api_type": "anthropic-messages",
        },
        # Custom relay (OpenAI-compatible)
        "my-relay": {
            "api_key": "${MY_RELAY_KEY}",
            "base_url": "https://my-relay.example.com/v1",
            "api_type": "openai-completions",
        },
    },
    "search_providers": {
        "tavily": {"api_key": "${TAVILY_API_KEY}"},
        "ddg": {},  # no API key needed
    },
    "default_llm_providers": ["openai", "anthropic"],
    "default_search_providers": ["tavily", "ddg"],
}

# Set environment variables
import os
os.environ["OPENAI_API_KEY"] = "sk-xxx"
os.environ["ANTHROPIC_API_KEY"] = "sk-ant-xxx"
os.environ["TAVILY_API_KEY"] = "tvly-xxx"

# Initialize clients
llm = LLMClient(config)
search = SearchClient(config)

# Use them
response = llm.chat(
    provider="openai",
    model="gpt-6.3-astra",
    messages=[{"role": "user", "content": "Hello!"}],
)
print(response.content)

results = search.search(
    query="AI news",
    providers=["tavily", "ddg"],
    max_results=5,
)
for r in results.results:
    print(f"{r.title}: {r.url}")
```

### YAML Configuration File

Create a `providers.yaml` file (see `providers.example.yaml` for full template):

```yaml
# providers.yaml
llm_providers:
  openai:
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
    api_type: openai-completions

  anthropic:
    api_key: ${ANTHROPIC_API_KEY}
    api_type: anthropic-messages

  # Custom OpenAI-compatible relay
  my-relay:
    api_key: ${MY_RELAY_KEY}
    base_url: https://my-relay.example.com/v1
    api_type: openai-completions

search_providers:
  tavily:
    api_key: ${TAVILY_API_KEY}
  ddg: {}

default_llm_providers:
  - openai
  - anthropic

default_search_providers:
  - tavily
  - ddg
```

Then load it:

```python
from llm_search_lite import LLMClient, SearchClient

# Explicit path
llm = LLMClient("providers.yaml")
search = SearchClient("providers.yaml")

# Or auto-discover (searches ./providers.yaml, ~/.config/llm-search-lite/providers.yaml)
llm = LLMClient()
search = SearchClient()
```

## Supported Providers

### LLM Providers

All LLM providers support OpenAI Chat Completions or Anthropic Messages API:

| Provider | Protocol | Notes |
|----------|----------|-------|
| OpenAI | `openai-completions` / `openai-responses` | GPT-6.3 Astra, GPT-6.2 Sol/Luna, o-series reasoning models |
| Anthropic | `anthropic-messages` | Claude Opus 5.6, Sonnet 5.6, Haiku 5.5 |
| DeepSeek | `openai-completions` | deepseek-chat, deepseek-flash (V4.1-Flash) |
| Kimi/Moonshot | `openai-completions` | Kimi K3.2-Flash, K2.7-Code |
| GLM/Zhipu | `openai-completions` | GLM-5.4, GLM-5.3-Flash, etc. |
| Doubao | `openai-completions` | Doubao Seed 2.2-Turbo, Seed 2.1 series |
| Qwen | `openai-completions` | Qwen4-Max, Qwen3.8-Flash, Qwen3.7-Plus |
| **Custom** | `openai-completions` / `anthropic-messages` | Any compatible endpoint |

### Search Providers

| Provider | Type | API Key Required |
|----------|------|------------------|
| Tavily | REST API | Yes (free tier) |
| Brave | REST API | Yes (free tier) |
| DuckDuckGo | `ddgs` library | No |
| DeepSeek Search | `/v1/tools/search` | Yes |
| Kimi Search | `/v1/tools/search` | Yes |
| GLM Search | `/api/paas/v4/web_search` | Yes |
| SearXNG | Self-hosted metasearch | No (but needs instance URL) |

## API Reference

### LLMClient

```python
class LLMClient:
    def __init__(self, config: str | dict | None = None)
        # config can be:
        #   - dict: configuration dictionary
        #   - str: path to YAML file
        #   - None: auto-discover default paths
    
    def chat(
        self,
        provider: str,
        model: str,
        messages: list[dict],
        **kwargs
    ) -> ChatResponse
    
    def chat_stream(
        self,
        provider: str,
        model: str,
        messages: list[dict],
        **kwargs
    ) -> Iterator[ChatResponse]
    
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
    def __init__(self, config: str | dict | None = None)
    
    def search(
        self,
        query: str,
        providers: list[str] | None = None,
        max_results: int = 10,
        **kwargs
    ) -> SearchResponse
```

### Data Models

```python
@dataclass
class ChatResponse:
    content: str
    model: str
    provider: str
    usage: dict | None
    finish_reason: str | None
    tool_calls: list | None
    raw: Any

@dataclass
class SearchResponse:
    results: list[SearchResult]
    provider: str
    query: str
    success: bool
    error: str | None
    latency_ms: float | None

@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    score: float | None
    published_date: str | None
    source: str | None
    content: str | None
```

## Custom Providers

### OpenAI-compatible endpoint

Any OpenAI-compatible API can be used without writing code:

```python
config = {
    "llm_providers": {
        "my-api": {
            "api_key": "${MY_API_KEY}",
            "base_url": "https://my-api.example.com/v1",
            "api_type": "openai-completions",
        }
    }
}
```

### Anthropic-compatible endpoint

```python
config = {
    "llm_providers": {
        "my-anthropic": {
            "api_key": "${MY_API_KEY}",
            "base_url": "https://my-api.example.com",
            "api_type": "anthropic-messages",
        }
    }
}
```

### Explicit provider_class

For special cases, you can explicitly specify which provider class to use:

```python
config = {
    "llm_providers": {
        "custom": {
            "api_key": "${CUSTOM_KEY}",
            "base_url": "https://custom.example.com/v1",
            "provider_class": "openai",  # use OpenAIProvider
        }
    }
}
```

## Examples

See `examples/` directory for more usage examples:

- `basic_usage.py` - Basic LLM and Search usage
- `advanced_usage.py` - Fallback chains, custom providers, batch operations

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Run integration tests (requires API keys)
pytest tests/ -v -m integration

# Build package
python -m build
```

## License

[MIT License](LICENSE)
