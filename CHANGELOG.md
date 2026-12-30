# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Project structure and core modules
- Data models (Message, ChatResponse, SearchResult, SearchResponse)
- Configuration loading with environment variable interpolation
- Provider registry and factory functions
- LLMClient and SearchClient base implementations
- Base provider classes (BaseLLMProvider, BaseSearchProvider)
- OpenAIProvider (OpenAI Chat Completions API)
- AnthropicProvider (Anthropic Messages API)
- TavilySearchProvider, BraveSearchProvider, DDGSearchProvider
- DeepSeekSearchProvider, KimiSearchProvider, GLMSearchProvider, SearXNGSearchProvider
- LLM relay integration tests (12 models verified)
- Search provider integration tests (Tavily, DeepSeek, DDG verified)

### Notes
- Search providers written but not tested: Brave (no valid API key), Kimi Search (no API key), GLM Search (no API key), SearXNG (no instance configured)
- LLM providers written but not implemented: DeepSeekProvider (thinking), KimiProvider, GLMProvider, DoubaoProvider, QwenProvider (all currently use generic OpenAIProvider via provider_class)
- chat_stream not yet implemented for any provider

## [0.1.0] - 2026-12-30

### Added
- Initial project setup
- Core architecture and design
