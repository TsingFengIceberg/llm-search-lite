# llm-search-lite 开发计划

## 项目概述

`llm-search-lite` 是一个轻量级的 LLM 与 Search API 统一客户端，提供统一接口接入各主流厂商的 LLM 和搜索服务。

**核心特性**：
- 统一接口：`LLMClient` 和 `SearchClient` 屏蔽各 provider 差异
- 轻量级：仅依赖 `openai`、`anthropic`、`pyyaml`、`requests`
- 可扩展：支持配置驱动的自定义 provider（中转站、OpenAI-compatible）
- 类型安全：完整的类型提示和数据模型

**目标用户**：个人开发者、Agent 项目（如 CA-Agent）

---

## 技术栈

- **Python**: 3.9+
- **依赖**:
  - `openai>=1.0.0` — OpenAI SDK（覆盖 90% LLM provider）
  - `anthropic>=0.20.0` — Anthropic SDK
  - `pyyaml>=6.0` — 配置文件解析
  - `requests>=2.31.0` — HTTP 调用（Search provider 用）
- **测试**: `pytest`、`pytest-mock`
- **打包**: `hatchling` 或 `setuptools`

---

## 项目结构

```
llm-search-lite/
├── pyproject.toml              # 包配置
├── README.md                   # 项目文档
├── providers.example.yaml      # 配置模板
├── CHANGELOG.md                # 版本变更
├── LICENSE                     # 开源协议
├── .gitignore
├── .env.example                # 环境变量示例
│
├── llm_search_lite/             # Python 包
│   ├── __init__.py             # 导出核心类
│   ├── client.py               # LLMClient, SearchClient
│   ├── models.py               # 数据模型
│   ├── config.py               # 配置加载
│   ├── errors.py               # 异常类型
│   ├── providers/
│   │   ├── __init__.py         # 注册表
│   │   ├── base.py             # 抽象基类
│   │   ├── llm/                # LLM Providers
│   │   │   ├── openai.py
│   │   │   ├── anthropic.py
│   │   │   ├── deepseek.py
│   │   │   ├── kimi.py
│   │   │   ├── glm.py
│   │   │   ├── doubao.py
│   │   │   ├── qwen.py
│   │   │   └── custom.py
│   │   └── search/             # Search Providers
│   │       ├── tavily.py
│   │       ├── brave.py
│   │       ├── ddg.py
│   │       ├── deepseek.py
│   │       ├── kimi.py
│   │       ├── glm.py
│   │       └── searxng.py
│   └── utils/                  # 工具函数
│       ├── messages.py         # 消息格式转换
│       └── retry.py            # 重试逻辑
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # pytest 配置
│   ├── fixtures/               # 测试配置
│   │   ├── providers.yaml
│   │   └── relay_providers.yaml
│   ├── test_smoke.py           # 冒烟测试
│   ├── test_client.py          # 客户端测试
│   ├── test_config.py          # 配置测试
│   ├── test_models.py          # 模型测试
│   ├── test_provider_registry.py
│   ├── test_openai_provider.py
│   ├── test_deepseek_provider.py
│   ├── test_anthropic_provider.py
│   ├── test_tavily_provider.py
│   ├── test_integration_llm.py      # LLM 集成测试（官方 provider）
│   ├── test_integration_search.py   # Search 集成测试
│   └── test_relay_integration.py    # 中转站集成测试（专用）
│
└── docs/                       # 文档（可选）
    ├── providers.md            # Provider 配置说明
    └── examples.md             # 使用示例
```

---

## 核心设计

### 1. 数据模型

```python
# 消息格式（对齐 OpenAI）
Message = {
    "role": "system" | "user" | "assistant" | "tool",
    "content": str,
    "name": str | None,
    "tool_call_id": str | None,
}

# LLM 响应
ChatResponse = {
    "content": str,
    "model": str,
    "provider": str,
    "usage": {
        "prompt_tokens": int,
        "completion_tokens": int,
        "total_tokens": int,
    },
    "finish_reason": str | None,
    "tool_calls": list | None,
    "raw": Any,  # 原始响应，调试用
}

# Search 响应
SearchResult = {
    "title": str,
    "url": str,
    "snippet": str,
    "score": float | None,
    "published_date": str | None,
}

SearchResponse = {
    "results": list[SearchResult],
    "provider": str,
    "query": str,
    "success": bool,
    "error": str | None,
}
```

### 2. Provider 接口

```python
class BaseLLMProvider(ABC):
    name: str
    
    @abstractmethod
    def chat(
        self,
        messages: list[dict],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs
    ) -> ChatResponse:
        """同步调用 LLM"""
        ...
    
    @abstractmethod
    def chat_stream(
        self,
        messages: list[dict],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs
    ) -> Iterator[ChatResponse]:
        """流式调用 LLM，返回 ChatResponse 生成器"""
        ...

class BaseSearchProvider(ABC):
    name: str
    
    @abstractmethod
    def search(
        self,
        query: str,
        max_results: int = 10,
        **kwargs
    ) -> SearchResponse:
        """搜索，返回 SearchResponse"""
        ...
```

### 3. 客户端设计

```python
class LLMClient:
    """统一 LLM 客户端"""
    
    def __init__(self, config_path: str = "providers.yaml"):
        self.config = load_config(config_path)
        self._providers: dict[str, BaseLLMProvider] = {}  # 缓存
    
    def chat(
        self,
        provider: str,
        model: str,
        messages: list[dict],
        **kwargs
    ) -> ChatResponse:
        """调用指定 provider 的 chat 方法"""
        p = self._get_provider(provider)
        return p.chat(messages, model, **kwargs)
    
    def chat_with_fallback(
        self,
        messages: list[dict],
        model: str,
        providers: list[str] | None = None,
        **kwargs
    ) -> ChatResponse:
        """带 fallback 的调用，按顺序尝试 provider 列表"""
        providers = providers or self.config.get("default_llm_providers", [])
        last_error = None
        
        for p in providers:
            try:
                return self.chat(p, model, messages, **kwargs)
            except Exception as e:
                last_error = e
                continue
        
        raise last_error or RuntimeError("All providers failed")
    
    def _get_provider(self, name: str) -> BaseLLMProvider:
        """获取或创建 provider 实例（带缓存）"""
        if name not in self._providers:
            config = self.config["llm_providers"][name]
            provider_cls = get_provider_class(name, config)
            self._providers[name] = provider_cls(config)
        return self._providers[name]

class SearchClient:
    """统一 Search 客户端"""
    
    def __init__(self, config_path: str = "providers.yaml"):
        self.config = load_config(config_path)
        self._providers: dict[str, BaseSearchProvider] = {}
    
    def search(
        self,
        query: str,
        providers: list[str] | None = None,
        max_results: int = 10,
        **kwargs
    ) -> SearchResponse:
        """搜索，自动 failover"""
        providers = providers or self.config.get("default_search_providers", [])
        
        for p in providers:
            try:
                provider = self._get_provider(p)
                response = provider.search(query, max_results, **kwargs)
                if response.success and response.results:
                    return response
            except Exception:
                continue
        
        return SearchResponse(
            results=[],
            provider="none",
            query=query,
            success=False,
            error="All providers failed",
        )
    
    def _get_provider(self, name: str) -> BaseSearchProvider:
        """获取或创建 provider 实例（带缓存）"""
        if name not in self._providers:
            config = self.config["search_providers"][name]
            provider_cls = get_search_provider_class(name, config)
            self._providers[name] = provider_cls(config)
        return self._providers[name]
```

### 4. Provider 注册机制

```python
# providers/__init__.py
PROVIDER_REGISTRY = {
    # LLM Providers
    "openai": "llm_search_lite.providers.llm.openai.OpenAIProvider",
    "anthropic": "llm_search_lite.providers.llm.anthropic.AnthropicProvider",
    "deepseek": "llm_search_lite.providers.llm.deepseek.DeepSeekProvider",
    "kimi": "llm_search_lite.providers.llm.kimi.KimiProvider",
    "glm": "llm_search_lite.providers.llm.glm.GLMProvider",
    "doubao": "llm_search_lite.providers.llm.doubao.DoubaoProvider",
    "qwen": "llm_search_lite.providers.llm.qwen.QwenProvider",
    
    # Search Providers
    "tavily": "llm_search_lite.providers.search.tavily.TavilySearchProvider",
    "brave": "llm_search_lite.providers.search.brave.BraveSearchProvider",
    "ddg": "llm_search_lite.providers.search.ddg.DDGSearchProvider",
    "deepseek-search": "llm_search_lite.providers.search.deepseek.DeepSeekSearchProvider",
    "kimi-search": "llm_search_lite.providers.search.kimi.KimiSearchProvider",
    "glm-search": "llm_search_lite.providers.search.glm.GLMSearchProvider",
    "searxng": "llm_search_lite.providers.search.searxng.SearXNGSearchProvider",
}

# api_type 到 provider 类的映射（用于自定义 provider）
API_TYPE_TO_PROVIDER = {
    "openai-completions": "openai",
    "openai-responses": "openai",
    "anthropic-messages": "anthropic",
}

def get_provider_class(name: str, config: dict) -> type[BaseLLMProvider]:
    """根据 provider 名和配置获取 provider 类"""
    # 优先用注册表里的
    if name in PROVIDER_REGISTRY:
        return import_provider_class(PROVIDER_REGISTRY[name])
    
    # 如果配置里指定了 provider_class
    if "provider_class" in config:
        class_name = config["provider_class"]
        if class_name in PROVIDER_REGISTRY:
            return import_provider_class(PROVIDER_REGISTRY[class_name])
    
    # 根据 api_type 自动选择
    api_type = config.get("api_type", "openai-completions")
    if api_type in API_TYPE_TO_PROVIDER:
        provider_name = API_TYPE_TO_PROVIDER[api_type]
        return import_provider_class(PROVIDER_REGISTRY[provider_name])
    
    raise ConfigError(f"Unknown provider type: {api_type}")

def get_search_provider_class(name: str, config: dict) -> type[BaseSearchProvider]:
    """根据 provider 名和配置获取 search provider 类"""
    # 类似逻辑，但 search provider 没有 api_type 概念
    if name in PROVIDER_REGISTRY:
        return import_provider_class(PROVIDER_REGISTRY[name])
    
    # search provider 可以通过 base_url 自动识别类型
    # 例如 Tavily、Brave 都是 REST API，格式不同，需要单独类
    raise ConfigError(f"Unknown search provider: {name}")

def import_provider_class(path: str) -> type:
    """从字符串路径导入类"""
    module_path, class_name = path.rsplit(".", 1)
    module = importlib.import_module(module_path)
    return getattr(module, class_name)
```

### 5. 配置文件

```yaml
# providers.yaml
llm_providers:
  # 官方 OpenAI
  openai:
    api_key: ${OPENAI_API_KEY}
    base_url: https://api.openai.com/v1
    api_type: responses  # or chat_completions
  
  # 官方 DeepSeek
  deepseek:
    api_key: ${DEEPSEEK_API_KEY}
    base_url: https://api.deepseek.com/v1
    api_type: chat_completions
    thinking_enabled: false
  
  # 官方 Anthropic
  anthropic:
    api_key: ${ANTHROPIC_API_KEY}
    api_type: anthropic-messages
  
  # 官方 Kimi/Moonshot
  kimi:
    api_key: ${KIMI_API_KEY}
    base_url: https://api.moonshot.cn/v1
    api_type: chat_completions
  
  # 官方 GLM/Zhipu
  glm:
    api_key: ${GLM_API_KEY}
    base_url: https://open.bigmodel.cn/api/paas/v4
    api_type: chat_completions
  
  # 官方豆包/Doubao
  doubao:
    api_key: ${DOUBAO_API_KEY}
    base_url: https://ark.cn-beijing.volces.com/api/v3
    api_type: chat_completions
  
  # 中转站示例（OpenAI-compatible）
  lab_gpt:
    api_key: ${LAB_GPT_API_KEY}
    base_url: https://www.hdu3dvlab.site/v1
    api_type: openai-completions  # 自动用 OpenAIProvider
  
  # 自定义中转站（OpenAI-compatible）
  custom-relay:
    api_key: ${CUSTOM_RELAY_API_KEY}
    base_url: ${CUSTOM_RELAY_BASE_URL}
    api_type: openai-completions  # 自动用 OpenAIProvider
  
  # 自定义中转站（Anthropic-compatible）
  anthropic-relay:
    api_key: ${ANTHROPIC_RELAY_API_KEY}
    base_url: ${ANTHROPIC_RELAY_BASE_URL}
    api_type: anthropic-messages  # 自动用 AnthropicProvider
  
  # 显式指定 provider_class（可选，用于特殊情况）
  special-provider:
    api_key: ${SPECIAL_API_KEY}
    base_url: ${SPECIAL_BASE_URL}
    provider_class: openai  # 显式指定用 OpenAIProvider

search_providers:
  # 官方 Tavily
  tavily:
    api_key: ${TAVILY_API_KEY}
  
  # 官方 Brave
  brave:
    api_key: ${BRAVE_API_KEY}
  
  # DuckDuckGo（无需 API key）
  ddg:
    # 无需配置
  
  # 官方 DeepSeek Search
  deepseek-search:
    api_key: ${DEEPSEEK_API_KEY}
    base_url: https://api.deepseek.com/v1
  
  # 官方 Kimi Search
  kimi-search:
    api_key: ${KIMI_API_KEY}
    base_url: https://api.moonshot.cn/v1
  
  # 官方 GLM Search
  glm-search:
    api_key: ${GLM_API_KEY}
    base_url: https://open.bigmodel.cn/api/paas/v4
  
  # 自建 SearXNG
  searxng:
    base_url: http://localhost:8080

# 默认 provider 顺序（可选）
default_llm_providers:
  - deepseek
  - openai

default_search_providers:
  - tavily
  - ddg
```

### 6. 环境变量示例

```bash
# .env.example
# LLM Providers
OPENAI_API_KEY=sk-xxx
DEEPSEEK_API_KEY=sk-xxx
ANTHROPIC_API_KEY=sk-ant-xxx
KIMI_API_KEY=sk-xxx
GLM_API_KEY=xxx
DOUBAO_API_KEY=xxx

# 中转站
LAB_GPT_API_KEY=sk-xxx
CUSTOM_RELAY_API_KEY=sk-xxx
CUSTOM_RELAY_BASE_URL=https://relay.example.com/v1
ANTHROPIC_RELAY_API_KEY=sk-xxx
ANTHROPIC_RELAY_BASE_URL=https://anthropic-relay.example.com
SPECIAL_API_KEY=sk-xxx
SPECIAL_BASE_URL=https://special.example.com/v1

# Search Providers
TAVILY_API_KEY=tvly-xxx
BRAVE_API_KEY=BSAxxx
```

---

## 实施阶段

### 阶段 1：项目初始化（0.5 天）

**任务**：
- 创建 `pyproject.toml`、核心模块、配置模板、README、.env.example
- 添加冒烟测试

**Commit**：`feat: initialize llm-search-lite project structure`

**验证**：`pip install -e .` 成功，`pytest tests/test_smoke.py` 通过

---

### 阶段 2：核心接口和客户端（1 天）

**任务**：
- 实现 `BaseLLMProvider`、`BaseSearchProvider` 抽象基类
- 实现 `PROVIDER_REGISTRY` 注册表和 `get_provider_class()` 函数
- 实现 `LLMClient`、`SearchClient`
- 添加单元测试（mock provider）

**Commit**：`feat: add core provider interfaces and clients`

**验证**：`pytest tests/test_client.py` 通过

---

### 阶段 3：LLM Providers（3 天）

#### 3.1 官方 Provider（2 天）

| Provider | 说明 | Commit |
|----------|------|--------|
| OpenAIProvider | Responses + Chat Completions | `feat: add OpenAIProvider with Responses API support` |
| DeepSeekProvider | thinking 参数 | `feat: add DeepSeekProvider with thinking support` |
| AnthropicProvider | Messages API | `feat: add AnthropicProvider with Messages API` |
| KimiProvider | 继承 OpenAI | `feat: add KimiProvider` |
| GLMProvider | 继承 OpenAI | `feat: add GLMProvider` |
| DoubaoProvider | 继承 OpenAI | `feat: add DoubaoProvider` |
| QwenProvider | enable_search | `feat: add QwenProvider` |

#### 3.2 中转站/自定义 Provider（1 天）

| 任务 | Commit |
|------|--------|
| 配置驱动的自定义 provider 机制 | `feat: add custom provider support via config` |
| 中转站集成测试文件 | `test: add relay integration tests` |

**验证**：每个 provider 单元测试通过，集成测试在有 API key 时通过

---

### 阶段 4：Search Providers（3 天）

| Provider | 说明 | Commit |
|----------|------|--------|
| TavilySearchProvider | REST API | `feat: add TavilySearchProvider` |
| BraveSearchProvider | REST API | `feat: add BraveSearchProvider` |
| DDGSearchProvider | `ddgs` 库 | `feat: add DDGSearchProvider` |
| DeepSeekSearchProvider | `/v1/tools/search` | `feat: add DeepSeekSearchProvider` |
| KimiSearchProvider | `/v1/tools/search` | `feat: add KimiSearchProvider` |
| GLMSearchProvider | `/api/paas/v4/web_search` | `feat: add GLMSearchProvider` |
| SearXNGSearchProvider | 自建元搜索 | `feat: add SearXNGSearchProvider` |

**验证**：每个 provider 单元测试通过

---

### 阶段 5：测试完善和文档（1.5-2 天）

**任务**：
- 补充单元测试（config、models、errors、registry）
- 完善集成测试（LLM、Search、中转站）
- 撰写完整文档（README、providers.md、examples.md）
- 添加 CHANGELOG.md、LICENSE
- 验证打包（`python -m build`）

**Commit**：`docs: complete documentation and test coverage`

**验证**：`pytest` 全部通过，`pip install dist/*.whl` 能正常使用

---

## 测试策略

### 单元测试（必须，无需 API key）

- Mock 外部依赖（HTTP 请求、SDK 调用）
- 覆盖核心逻辑：初始化、参数转换、响应解析、错误处理
- 所有 provider 都要有

### 集成测试（可选，需要 API key）

- 标记 `@pytest.mark.integration`
- 官方 provider：`tests/test_integration_llm.py`
- Search provider：`tests/test_integration_search.py`
- 中转站 provider：`tests/test_relay_integration.py`（专用文件）

### 测试命令

```bash
# 单元测试
pytest tests/ -v

# 集成测试（需要 API key）
pytest tests/ -v -m integration

# 覆盖率
pytest tests/ --cov=llm_search_lite --cov-report=html
```

---

## Git 工作流

### Commit 规范（按 CLAUDE.md）

```
<type>: <English summary - detailed, explaining what and why>

<中文标题 - 以中文详细说明相同内容>

English:
- <English change 1>
- <English change 2>

中文：
- <中文变更点 1>
- <中文变更点 2>
```

**类型**：
- `feat:` 新功能
- `fix:` 修复 bug
- `docs:` 文档
- `test:` 测试
- `refactor:` 重构
- `chore:` 构建/工具

**示例**：

```
feat: add OpenAIProvider with Responses API support

添加 OpenAIProvider，支持 Responses 和 Chat Completions 两种 API 格式

English:
- Implement OpenAIProvider using openai SDK
- Support both Responses and Chat Completions API modes
- Add unit tests with mocked responses
- Add integration test for real API calls

中文：
- 使用 openai SDK 实现 OpenAIProvider
- 支持 Responses 和 Chat Completions 两种 API 模式
- 添加 mock 响应的单元测试
- 添加真实 API 调用的集成测试
```

### 分支策略

- `main`：主分支，稳定版本
- 功能开发可直接在 `main` 上进行（个人项目）

### Push 策略

- 每个阶段完成后 push
- 每个 provider 完成后单独 commit + push
- 保持 commit 历史清晰

---

## 关键设计决策

| 决策点 | 选择 | 理由 |
|--------|------|------|
| 同步 vs 异步 | 同步 | 简单，后续可扩展 |
| OpenAI API 格式 | Responses 优先，Chat Completions 兼容 | Responses 是官方方向，但中转站可能只支持 Chat Completions |
| SDK vs HTTP | 官方 SDK（openai、anthropic） | 稳定、类型安全 |
| Search SDK | `requests` 自己写 | 减少依赖，API 简单 |
| Provider 注册 | 字符串路径 + 配置驱动 | 避免循环导入，支持中转站 |
| Fallback | 简单顺序尝试 | 够用，不做复杂路由 |
| 多模态 | 先不支持 | 简化接口，后续再加 |
| 流式响应 | 支持 `chat_stream()` 返回 `Iterator[ChatResponse]` | LLM 长回复需要 |

---

## 风险和缓解

| 风险 | 影响 | 缓解措施 |
|------|------|---------|
| 中转站 API 不完全兼容 | 某些参数不支持 | `OpenAIProvider` 处理异常，文档说明兼容性 |
| Responses API 不是所有中转站支持 | 调用失败 | `api_type` 配置让用户选择，默认 `chat_completions` |
| Anthropic 格式转换复杂 | 可能丢失特性 | 先实现基本功能，后续完善 |
| 没有真实 API key 无法测试 | 集成测试跳过 | 单元测试用 mock，集成测试可选 |
| 中转站 API 不稳定 | 测试 flaky | 中转站测试单独文件，可单独跳过 |
| 依赖版本更新 | 破坏性变更 | `pyproject.toml` 指定版本范围 |

---

## MVP 优先级

如果时间紧，优先完成：

1. **阶段 1+2**：项目骨架和核心接口（必须）
2. **阶段 3 核心**：OpenAI、DeepSeek、Anthropic + 中转站机制（必须）
3. **阶段 4 核心**：Tavily、DDG（必须）
4. **其他 provider**：按需添加
5. **文档和测试**：基础文档 + 单元测试

**MVP 时间**：约 4-5 天

---

## 时间估算

| 阶段 | 时间 | 累计 |
|------|------|------|
| 1. 项目初始化 | 0.5 天 | 0.5 天 |
| 2. 核心接口 | 1 天 | 1.5 天 |
| 3. LLM Providers | 3 天 | 4.5 天 |
| 4. Search Providers | 3 天 | 7.5 天 |
| 5. 测试和文档 | 1.5-2 天 | 9-9.5 天 |

**总计**：约 1.5-2 周

---

## 参考资料

- [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/)
- [Anthropic SDK](https://docs.anthropic.com/)
- [LiteLLM](https://docs.litellm.ai/)（参考，不采用）
- [daily_stock_analysis search_service](../reference-submodules/daily_stock_analysis/src/search_service.py)（BaseSearchProvider 参考）

---

## 联系方式

- GitHub: https://github.com/TsingFengIceberg/llm-search-lite
- 作者: Wu Gang
