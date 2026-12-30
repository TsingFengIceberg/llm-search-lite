"""OpenAI-compatible LLM provider."""

from typing import Any, Iterator

import requests

from ..base import BaseLLMProvider
from ...errors import ProviderError
from ...models import ChatResponse, Message


class OpenAIProvider(BaseLLMProvider):
    """OpenAI-compatible chat completions provider.

    Works with any service that implements the OpenAI Chat Completions API,
    including OpenAI, DeepSeek, Kimi, GLM, Doubao, and various relay stations.
    """

    name = "openai"

    def chat(
        self,
        messages: list[dict],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> ChatResponse:
        """Send chat completion request.

        Args:
            messages: List of message dicts with "role" and "content".
            model: Model name (e.g., "gpt-4", "deepseek-chat").
            temperature: Sampling temperature.
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional provider-specific parameters.

        Returns:
            ChatResponse with unified format.

        Raises:
            ProviderError: If API call fails.
        """
        url = f"{self.base_url.rstrip('/')}/chat/completions"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            **kwargs,
        }

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            raise ProviderError(f"OpenAI API request failed: {e}")

        # Parse OpenAI response
        choice = data["choices"][0]
        usage_data = data.get("usage", {})

        return ChatResponse(
            content=choice["message"]["content"],
            model=data.get("model", model),
            provider=self.name,
            usage=usage_data,
            finish_reason=choice.get("finish_reason"),
            raw=data,
        )

    def chat_stream(
        self,
        messages: list[dict],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> Iterator[ChatResponse]:
        """Streaming chat completion (not implemented for base OpenAI provider)."""
        raise NotImplementedError("Streaming not yet implemented for OpenAI provider")
