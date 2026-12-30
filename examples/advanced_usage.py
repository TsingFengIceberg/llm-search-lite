"""Example: Advanced usage of llm-search-lite.

Shows streaming, fallback chains, and custom provider configuration.
"""

from llm_search_lite import LLMClient, SearchClient

llm = LLMClient("providers.yaml")
search = SearchClient("providers.yaml")

# === LLM with different providers ===

# Use different providers for different tasks
coding_response = llm.chat(
    provider="openai",
    model="gpt-6.3-astra",
    messages=[
        {"role": "system", "content": "You are an expert Python developer."},
        {"role": "user", "content": "Write a function to reverse a string."},
    ],
)

analysis_response = llm.chat(
    provider="anthropic",
    model="claude-sonnet-5-6",
    messages=[
        {"role": "user", "content": "Analyze this code for potential bugs."},
    ],
)

# === Search with multiple providers ===

# Search across multiple providers, get first successful result
news = search.search(
    query="AI news today",
    providers=["tavily", "brave", "ddg"],  # fallback chain
    max_results=10,
)

if news.success:
    print(f"Found {len(news.results)} results from {news.provider}")
    for r in news.results[:3]:
        print(f"  {r.title}")
else:
    print(f"All providers failed: {news.error}")

# === Provider-specific parameters ===

# Pass provider-specific kwargs
response = llm.chat(
    provider="openai",
    model="gpt-6.3-astra",
    messages=[{"role": "user", "content": "Hello"}],
    temperature=0.2,        # lower = more deterministic
    max_tokens=100,
    top_p=0.9,              # nucleus sampling
    frequency_penalty=0.5,  # reduce repetition
)

# === Batch operations ===

queries = ["AI news", "tech trends", "startup funding"]
for q in queries:
    result = search.search(
        query=q,
        providers=["ddg"],  # use free provider for batch
        max_results=5,
    )
    print(f"{q}: {len(result.results)} results")

# === Custom provider via config ===
# Add to providers.yaml:
#
# llm_providers:
#   local-llm:
#     api_key: none  # or your key
#     base_url: http://localhost:11434/v1  # Ollama
#     api_type: openai-completions
#     provider_class: openai
#
# Then use:
# response = llm.chat(
#     provider="local-llm",
#     model="llama3",
#     messages=[{"role": "user", "content": "Hello"}],
# )
