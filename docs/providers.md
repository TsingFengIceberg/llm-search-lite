# llm-search-lite Provider Documentation

This document describes each provider's configuration and usage.

## LLM Providers

All LLM providers support OpenAI Chat Completions or Anthropic Messages API.

### OpenAI

**Protocol**: `openai-completions` or `openai-responses`

**Config**:
```yaml
openai:
  api_key: ${OPENAI_API_KEY}
  base_url: https://api.openai.com/v1
  api_type: openai-completions  # or openai-responses
```

**Models**: GPT-6.3 Astra, GPT-6.2 Sol/Luna, GPT-6.2 Cyber, o-series reasoning models, etc.

**Special Features**:
- `api_type: openai-responses` uses the newer Responses API
- `api_type: openai-completions` uses Chat Completions (default)

### Anthropic

**Protocol**: `anthropic-messages`

**Config**:
```yaml
anthropic:
  api_key: ${ANTHROPIC_API_KEY}
  api_type: anthropic-messages
```

**Models**: claude-opus-5-6, claude-sonnet-5-6, claude-haiku-5-5, claude-fable-5-2, etc.

**Special Features**:
- Uses Anthropic's Messages API
- Supports `temperature`, `max_tokens`, `top_p`, `top_k`
- `temperature` is not sent if using default value (0.7)

### DeepSeek

**Protocol**: `openai-completions`

**Config**:
```yaml
deepseek:
  api_key: ${DEEPSEEK_API_KEY}
  base_url: https://api.deepseek.com/v1
  api_type: openai-completions
  thinking_enabled: false  # for DeepSeek-R1 thinking mode
```

**Models**: deepseek-chat, deepseek-flash (V4.1-Flash), deepseek-reasoner (R1)

**Special Features**:
- `thinking_enabled: true` enables DeepSeek-R1's thinking mode
- Currently uses generic OpenAIProvider (no dedicated class yet)

### Kimi/Moonshot

**Protocol**: `openai-completions`

**Config**:
```yaml
kimi:
  api_key: ${KIMI_API_KEY}
  base_url: https://api.moonshot.cn/v1
  api_type: openai-completions
```

**Models**: kimi-k3.2-flash, kimi-k2.7-code, kimi-k3 series, etc.

**Special Features**:
- Currently uses generic OpenAIProvider (no dedicated class yet)

### GLM/Zhipu

**Protocol**: `openai-completions`

**Config**:
```yaml
glm:
  api_key: ${GLM_API_KEY}
  base_url: https://open.bigmodel.cn/api/paas/v4
  api_type: openai-completions
```

**Models**: glm-5.4, glm-5.3-flash, glm-5 series, etc.

**Special Features**:
- Currently uses generic OpenAIProvider (no dedicated class yet)

### Doubao (ByteDance)

**Protocol**: `openai-completions`

**Config**:
```yaml
doubao:
  api_key: ${DOUBAO_API_KEY}
  base_url: https://ark.cn-beijing.volces.com/api/v3
  api_type: openai-completions
```

**Models**: doubao-seed-2.2-turbo, doubao-seed-2.1-pro/lite, doubao-seed-evolving, etc.

**Special Features**:
- Currently uses generic OpenAIProvider (no dedicated class yet)

### Qwen (Alibaba)

**Protocol**: `openai-completions`

**Config**:
```yaml
qwen:
  api_key: ${QWEN_API_KEY}
  base_url: https://dashscope.aliyuncs.com/compatible-mode/v1
  api_type: openai-completions
```

**Models**: qwen4-max, qwen3.8-flash, qwen3.7-plus, qwen3 series, etc.

**Special Features**:
- `enable_search` parameter for built-in web search
- Currently uses generic OpenAIProvider (no dedicated class yet)

### Custom/OpenAI-compatible

**Protocol**: `openai-completions`

**Config**:
```yaml
my-provider:
  api_key: ${MY_API_KEY}
  base_url: https://my-api.example.com/v1
  api_type: openai-completions
```

**Use Cases**:
- Local LLM servers (Ollama, vLLM, LM Studio)
- API relay stations
- Custom enterprise endpoints

### Custom/Anthropic-compatible

**Protocol**: `anthropic-messages`

**Config**:
```yaml
my-anthropic:
  api_key: ${MY_API_KEY}
  base_url: https://my-api.example.com
  api_type: anthropic-messages
```

## Search Providers

### Tavily

**Type**: REST API

**Config**:
```yaml
tavily:
  api_key: ${TAVILY_API_KEY}
```

**Features**:
- AI-optimized search results
- Free tier available
- Supports `search_depth`, `include_answer`, etc.

### Brave

**Type**: REST API

**Config**:
```yaml
brave:
  api_key: ${BRAVE_API_KEY}
```

**Features**:
- Privacy-focused search
- Free tier available
- Supports `country`, `search_lang`, etc.

### DuckDuckGo

**Type**: `ddgs` library

**Config**:
```yaml
ddg: {}
```

**Features**:
- No API key required
- Uses unofficial DuckDuckGo API
- May be rate-limited

### DeepSeek Search

**Type**: `/v1/tools/search` endpoint

**Config**:
```yaml
deepseek-search:
  api_key: ${DEEPSEEK_API_KEY}
  base_url: https://api.deepseek.com/v1
```

**Features**:
- DeepSeek's built-in search tool
- Returns structured results with summaries

### Kimi Search

**Type**: `/v1/tools/search` endpoint

**Config**:
```yaml
kimi-search:
  api_key: ${KIMI_API_KEY}
  base_url: https://api.moonshot.cn/v1
```

**Features**:
- Kimi's built-in search tool

### GLM Search

**Type**: `/api/paas/v4/web_search` endpoint

**Config**:
```yaml
glm-search:
  api_key: ${GLM_API_KEY}
  base_url: https://open.bigmodel.cn/api/paas/v4
```

**Features**:
- GLM's built-in web search tool

### SearXNG

**Type**: Self-hosted metasearch

**Config**:
```yaml
searxng:
  base_url: http://localhost:8080
  # or public instance: https://searx.be
```

**Features**:
- Aggregates results from multiple search engines
- Privacy-focused
- Can be self-hosted or use public instances

## Configuration Reference

### Common Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `api_key` | string | Yes* | API key (supports `${ENV_VAR}`) |
| `base_url` | string | No | API base URL (default varies by provider) |
| `api_type` | string | No | Protocol type (`openai-completions`, `openai-responses`, `anthropic-messages`) |
| `provider_class` | string | No | Explicit provider class override |

*Not required for DDG and SearXNG

### Environment Variables

All `api_key` and `base_url` fields support `${ENV_VAR}` syntax:

```yaml
api_key: ${MY_API_KEY}
base_url: ${MY_BASE_URL}
```

The library will resolve these from environment variables at load time.

## Usage Examples

### LLM Chat

```python
from llm_search_lite import LLMClient

llm = LLMClient("providers.yaml")

# Basic chat
response = llm.chat(
    provider="openai",
    model="gpt-6.3-astra",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello!"},
    ],
)

# Streaming
for chunk in llm.chat_stream(
    provider="openai",
    model="gpt-6.3-astra",
    messages=[{"role": "user", "content": "Tell me a story"}],
):
    print(chunk.content, end="", flush=True)
```

### Search

```python
from llm_search_lite import SearchClient

search = SearchClient("providers.yaml")

# Basic search
results = search.search(
    query="latest AI news",
    providers=["tavily", "ddg"],
    max_results=5,
)

for r in results.results:
    print(f"{r.title}: {r.url}")
```

### Fallback

```python
# LLM fallback
response = llm.chat_with_fallback(
    messages=[{"role": "user", "content": "Hello"}],
    model="gpt-6.3-astra",
    providers=["openai", "anthropic", "deepseek"],
)

# Search fallback (built into search method)
results = search.search(
    query="test",
    providers=["tavily", "brave", "ddg"],  # tries in order
)
```
