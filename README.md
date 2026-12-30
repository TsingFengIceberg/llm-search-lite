<p align="center">
  <a href="./README_en.md">English</a> | 中文
</p>

<h1 align="center">llm-search-lite</h1>

<p align="center">
  轻量级 LLM 与搜索 API 统一客户端。
</p>

## 特性

- **统一接口**: 单一 `LLMClient` 和 `SearchClient` 支持所有 provider
- **灵活配置**: 支持 dict 配置或 YAML 文件，支持 `${ENV_VAR}` 环境变量
- **轻量级**: 最少依赖（openai, anthropic, pyyaml, requests, ddgs）
- **可扩展**: 通过配置支持自定义 provider
- **类型安全**: 完整类型提示和数据模型
- **故障转移**: LLM 和搜索都支持自动 provider 降级

## 安装

```bash
# 从 GitHub 安装
pip install git+https://github.com/TsingFengIceberg/llm-search-lite.git

# 或者克隆后本地安装
cd llm-search-lite
pip install -e .
```

## 快速开始

llm-search-lite 有两种配置方式：

### Dict 配置（推荐）

直接在 Python 代码中传 dict 配置。API key 可以使用 `${ENV_VAR}` 语法从环境变量读取：

```python
from llm_search_lite import LLMClient, SearchClient

# 配置示例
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
        # 自定义中转站（OpenAI 兼容）
        "my-relay": {
            "api_key": "${MY_RELAY_KEY}",
            "base_url": "https://my-relay.example.com/v1",
            "api_type": "openai-completions",
        },
    },
    "search_providers": {
        "tavily": {"api_key": "${TAVILY_API_KEY}"},
        "ddg": {},  # 无需 API key
    },
    "default_llm_providers": ["openai", "anthropic"],
    "default_search_providers": ["tavily", "ddg"],
}

# 设置环境变量
import os
os.environ["OPENAI_API_KEY"] = "sk-xxx"
os.environ["ANTHROPIC_API_KEY"] = "sk-ant-xxx"
os.environ["TAVILY_API_KEY"] = "tvly-xxx"

# 初始化客户端
llm = LLMClient(config)
search = SearchClient(config)

# 使用
response = llm.chat(
    provider="openai",
    model="gpt-6.3-astra",
    messages=[{"role": "user", "content": "你好！"}],
)
print(response.content)

results = search.search(
    query="AI 新闻",
    providers=["tavily", "ddg"],
    max_results=5,
)
for r in results.results:
    print(f"{r.title}: {r.url}")
```

### YAML 配置文件

创建 `providers.yaml` 文件（完整模板见 `providers.example.yaml`）：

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

  # 自定义 OpenAI 兼容中转站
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

然后加载：

```python
from llm_search_lite import LLMClient, SearchClient

# 显式指定路径
llm = LLMClient("providers.yaml")
search = SearchClient("providers.yaml")

# 或自动查找（搜索 ./providers.yaml, ~/.config/llm-search-lite/providers.yaml）
llm = LLMClient()
search = SearchClient()
```

## 支持的 Provider

### LLM Providers

所有 LLM provider 支持 OpenAI Chat Completions 或 Anthropic Messages API：

| Provider | 协议 | 说明 |
|----------|------|------|
| OpenAI | `openai-completions` / `openai-responses` | GPT-6.3 Astra, GPT-6.2 Sol/Luna, o 系列推理模型 |
| Anthropic | `anthropic-messages` | Claude Opus 5.6, Sonnet 5.6, Haiku 5.5 |
| DeepSeek | `openai-completions` | deepseek-chat, deepseek-flash (V4.1-Flash) |
| Kimi/Moonshot | `openai-completions` | Kimi K3.2-Flash, K2.7-Code |
| GLM/Zhipu | `openai-completions` | GLM-5.4, GLM-5.3-Flash 等 |
| Doubao | `openai-completions` | Doubao Seed 2.2-Turbo, Seed 2.1 系列 |
| Qwen | `openai-completions` | Qwen4-Max, Qwen3.8-Flash, Qwen3.7-Plus |
| **自定义** | `openai-completions` / `anthropic-messages` | 任何兼容端点 |

### Search Providers

| Provider | 类型 | 需要 API Key |
|----------|------|-------------|
| Tavily | REST API | 是（有免费额度） |
| Brave | REST API | 是（有免费额度） |
| DuckDuckGo | `ddgs` 库 | 否 |
| DeepSeek Search | `/v1/tools/search` | 是 |
| Kimi Search | `/v1/tools/search` | 是 |
| GLM Search | `/api/paas/v4/web_search` | 是 |
| SearXNG | 自建元搜索 | 否（需实例地址） |

## API 参考

### LLMClient

```python
class LLMClient:
    def __init__(self, config: str | dict | None = None)
        # config 可以是：
        #   - dict: 配置字典
        #   - str: YAML 文件路径
        #   - None: 自动查找默认路径
    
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

### 数据模型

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

## 自定义 Provider

### OpenAI 兼容端点

任何 OpenAI 兼容的 API 都可以直接使用，无需写代码：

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

### Anthropic 兼容端点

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

### 显式指定 provider_class

特殊情况下可以显式指定使用哪个 provider 类：

```python
config = {
    "llm_providers": {
        "custom": {
            "api_key": "${CUSTOM_KEY}",
            "base_url": "https://custom.example.com/v1",
            "provider_class": "openai",  # 使用 OpenAIProvider
        }
    }
}
```

## 示例

`examples/` 目录包含更多使用示例：

- `basic_usage.py` - 基础 LLM 和搜索用法
- `advanced_usage.py` - 故障转移、自定义 provider、批量操作

## 开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest tests/ -v

# 运行集成测试（需要 API key）
pytest tests/ -v -m integration

# 构建包
python -m build
```

## License

[MIT License](LICENSE)
