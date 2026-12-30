"""OpenAI-compatible LLM provider."""

import json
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
            model: Model name (e.g., "gpt-6.3-astra", "deepseek-chat").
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
        """Streaming chat completion using Server-Sent Events.

        Yields ChatResponse chunks as they arrive from the API.

        Args:
            messages: List of message dicts with "role" and "content".
            model: Model name.
            temperature: Sampling temperature.
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional provider-specific parameters.

        Yields:
            ChatResponse chunks with partial content.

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
            "stream": True,
            **kwargs,
        }

        try:
            response = requests.post(
                url, json=payload, headers=headers, timeout=60, stream=True
            )
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise ProviderError(f"OpenAI API request failed: {e}")

        accumulated_content = ""
        finish_reason = None
        usage_data = None

        for line in response.iter_lines():
            if not line:
                continue

            line = line.decode("utf-8")
            if not line.startswith("data: "):
                continue

            data_str = line[6:]  # Remove "data: " prefix
            if data_str == "[DONE]":
                break

            try:
                chunk = json.loads(data_str)
            except json.JSONDecodeError:
                continue

            # Extract content from chunk
            choices = chunk.get("choices", [])
            if choices:
                delta = choices[0].get("delta", {})
                content = delta.get("content", "")
                if content:
                    accumulated_content += content
                    yield ChatResponse(
                        content=content,
                        model=chunk.get("model", model),
                        provider=self.name,
                        finish_reason=choices[0].get("finish_reason"),
                        raw=chunk,
                    )
                if choices[0].get("finish_reason"):
                    finish_reason = choices[0]["finish_reason"]

            # Some providers send usage in final chunk
            if "usage" in chunk:
                usage_data = chunk["usage"]

        # Yield final response with accumulated content
        yield ChatResponse(
            content=accumulated_content,
            model=model,
            provider=self.name,
            usage=usage_data,
            finish_reason=finish_reason,
            raw=None,
        )
