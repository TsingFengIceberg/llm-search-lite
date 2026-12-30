"""Anthropic Messages API provider."""

import json
from typing import Any, Iterator

import requests

from ..base import BaseLLMProvider
from ...errors import ProviderError
from ...models import ChatResponse, Message


class AnthropicProvider(BaseLLMProvider):
    """Anthropic Messages API provider.

    Implements the Anthropic Messages API for Claude models.
    Works with official Anthropic API and compatible relay stations.
    """

    name = "anthropic"

    def chat(
        self,
        messages: list[dict],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> ChatResponse:
        """Send messages request to Anthropic API.

        Args:
            messages: List of message dicts with "role" and "content".
            model: Model name (e.g., "claude-sonnet-4-5-20250929").
            temperature: Sampling temperature.
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional provider-specific parameters.

        Returns:
            ChatResponse with unified format.

        Raises:
            ProviderError: If API call fails.
        """
        # Anthropic uses /v1/messages endpoint
        base = self.base_url.rstrip("/")
        if not base.endswith("/v1"):
            base = f"{base}/v1"
        url = f"{base}/messages"

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }

        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            **kwargs,
        }
        # Only pass temperature if explicitly provided and not default
        if temperature != 0.7:
            payload["temperature"] = temperature

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            raise ProviderError(f"Anthropic API request failed: {e}")

        # Parse Anthropic response
        # Response format: {"content": [{"type": "text", "text": "..."}], ...}
        content_blocks = data.get("content", [])
        text_content = ""
        for block in content_blocks:
            if block.get("type") == "text":
                text_content += block.get("text", "")

        usage_data = data.get("usage", {})

        return ChatResponse(
            content=text_content,
            model=data.get("model", model),
            provider=self.name,
            usage=usage_data,
            finish_reason=data.get("stop_reason"),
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
        """Streaming chat completion using Anthropic's SSE format.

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
        # Anthropic uses /v1/messages endpoint
        base = self.base_url.rstrip("/")
        if not base.endswith("/v1"):
            base = f"{base}/v1"
        url = f"{base}/messages"

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }

        payload = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens,
            "stream": True,
            **kwargs,
        }
        # Only pass temperature if explicitly provided and not default
        if temperature != 0.7:
            payload["temperature"] = temperature

        try:
            response = requests.post(
                url, json=payload, headers=headers, timeout=60, stream=True
            )
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise ProviderError(f"Anthropic API request failed: {e}")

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
            try:
                chunk = json.loads(data_str)
            except json.JSONDecodeError:
                continue

            # Anthropic SSE format: event types like content_block_delta, message_stop
            event_type = chunk.get("type", "")

            if event_type == "content_block_delta":
                delta = chunk.get("delta", {})
                if delta.get("type") == "text_delta":
                    text = delta.get("text", "")
                    if text:
                        accumulated_content += text
                        yield ChatResponse(
                            content=text,
                            model=model,
                            provider=self.name,
                            finish_reason=None,
                            raw=chunk,
                        )

            elif event_type == "message_delta":
                delta = chunk.get("delta", {})
                if "stop_reason" in delta:
                    finish_reason = delta["stop_reason"]
                if "usage" in chunk:
                    usage_data = chunk["usage"]

            elif event_type == "message_stop":
                break

        # Yield final response with accumulated content
        yield ChatResponse(
            content=accumulated_content,
            model=model,
            provider=self.name,
            usage=usage_data,
            finish_reason=finish_reason,
            raw=None,
        )
