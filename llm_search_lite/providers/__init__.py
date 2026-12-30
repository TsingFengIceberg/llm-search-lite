"""Provider registry and factory functions."""

import importlib
from typing import Any

from ..errors import ConfigError

# Provider registry mapping names to class paths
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

# api_type to provider mapping for custom providers
API_TYPE_TO_PROVIDER = {
    "openai-completions": "openai",
    "openai-responses": "openai",
    "anthropic-messages": "anthropic",
}


def get_provider_class(name: str, config: dict) -> type:
    """Get LLM provider class by name and config.

    Args:
        name: Provider name.
        config: Provider configuration dict.

    Returns:
        Provider class.

    Raises:
        ConfigError: If provider cannot be resolved.
    """
    # Try explicit provider_class in config first (highest priority)
    if "provider_class" in config:
        class_name = config["provider_class"]
        if class_name in PROVIDER_REGISTRY:
            return import_provider_class(PROVIDER_REGISTRY[class_name])

    # Try direct registry lookup
    if name in PROVIDER_REGISTRY:
        return import_provider_class(PROVIDER_REGISTRY[name])

    # Try api_type auto-detection
    api_type = config.get("api_type", "openai-completions")
    if api_type in API_TYPE_TO_PROVIDER:
        provider_name = API_TYPE_TO_PROVIDER[api_type]
        return import_provider_class(PROVIDER_REGISTRY[provider_name])

    raise ConfigError(f"Cannot resolve LLM provider: {name} (api_type={api_type})")


def get_search_provider_class(name: str, config: dict) -> type:
    """Get search provider class by name and config.

    Args:
        name: Provider name.
        config: Provider configuration dict.

    Returns:
        Search provider class.

    Raises:
        ConfigError: If provider cannot be resolved.
    """
    # Search providers don't have api_type, use direct registry lookup
    if name in PROVIDER_REGISTRY:
        return import_provider_class(PROVIDER_REGISTRY[name])

    # Try explicit provider_class in config
    if "provider_class" in config:
        class_name = config["provider_class"]
        if class_name in PROVIDER_REGISTRY:
            return import_provider_class(PROVIDER_REGISTRY[class_name])

    raise ConfigError(f"Cannot resolve search provider: {name}")


def import_provider_class(path: str) -> type:
    """Import provider class from string path.

    Args:
        path: Full class path (e.g., "llm_search_lite.providers.llm.openai.OpenAIProvider")

    Returns:
        Provider class.

    Raises:
        ConfigError: If import fails.
    """
    try:
        module_path, class_name = path.rsplit(".", 1)
        module = importlib.import_module(module_path)
        return getattr(module, class_name)
    except (ImportError, AttributeError) as e:
        raise ConfigError(f"Failed to import provider class from '{path}': {e}")
