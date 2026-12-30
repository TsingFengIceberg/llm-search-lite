# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Project structure and core modules
- Data models (Message, ChatResponse, SearchResult, SearchResponse)
- Configuration loading with dict/YAML file support and environment variable interpolation
- Provider registry and factory functions
- LLMClient and SearchClient with dict/file/auto-discovery config
- Base provider classes (BaseLLMProvider, BaseSearchProvider)
- OpenAIProvider with Chat Completions and streaming support
- AnthropicProvider with Messages API and streaming support
- TavilySearchProvider, BraveSearchProvider, DDGSearchProvider
- DeepSeekSearchProvider, KimiSearchProvider, GLMSearchProvider, SearXNGSearchProvider
- LLM relay integration tests (12 models verified)
- Search provider integration tests (Tavily, DeepSeek, DDG verified)
- Unit tests for models, config, errors, and providers (56 tests)
- Documentation: README, providers.md, examples
- Package build verification (wheel + sdist)

### Notes
- Search providers written but not tested: Brave (no valid API key), Kimi Search (no API key), GLM Search (no API key), SearXNG (no instance configured)
- LLM providers written but not implemented as dedicated classes: DeepSeekProvider (thinking), KimiProvider, GLMProvider, DoubaoProvider, QwenProvider (all currently use generic OpenAIProvider via provider_class)
- Streaming implemented for OpenAI and Anthropic providers only

## [0.1.0] - 2026-12-30

### Added
- Initial project setup
- Core architecture and design
