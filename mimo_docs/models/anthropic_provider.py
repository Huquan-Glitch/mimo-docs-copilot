"""Anthropic Claude provider."""

from __future__ import annotations
from typing import Any
from anthropic import AsyncAnthropic
from mimo_docs.models.provider import ModelProvider, ModelResponse


class AnthropicProvider(ModelProvider):
    def __init__(self, model: str, max_tokens: int = 8192, api_key: str = "", **kwargs: Any) -> None:
        super().__init__(model, max_tokens, **kwargs)
        self.client = AsyncAnthropic(api_key=api_key or None)

    async def generate(self, system_prompt: str, user_message: str, *, temperature: float = 0.3) -> ModelResponse:
        resp = await self.client.messages.create(
            model=self.model, max_tokens=self.max_tokens, system=system_prompt,
            messages=[{"role": "user", "content": user_message}], temperature=temperature,
        )
        return ModelResponse(
            content=resp.content[0].text, model=resp.model,
            usage={"input_tokens": resp.usage.input_tokens, "output_tokens": resp.usage.output_tokens},
            finish_reason=resp.stop_reason or "stop",
        )
