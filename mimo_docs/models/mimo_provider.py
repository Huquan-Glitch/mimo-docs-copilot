"""MiMo / OpenAI-compatible provider."""

from __future__ import annotations
from typing import Any
from openai import AsyncOpenAI
from mimo_docs.models.provider import ModelProvider, ModelResponse


class OpenAICompatibleProvider(ModelProvider):
    def __init__(self, model: str, max_tokens: int = 8192, api_key: str = "not-needed", base_url: str = "", **kwargs: Any) -> None:
        super().__init__(model, max_tokens, **kwargs)
        kw: dict[str, Any] = {"api_key": api_key}
        if base_url:
            kw["base_url"] = base_url
        self.client = AsyncOpenAI(**kw)

    async def generate(self, system_prompt: str, user_message: str, *, temperature: float = 0.3) -> ModelResponse:
        msgs: list[dict[str, str]] = []
        if system_prompt:
            msgs.append({"role": "system", "content": system_prompt})
        msgs.append({"role": "user", "content": user_message})
        resp = await self.client.chat.completions.create(model=self.model, messages=msgs, max_tokens=self.max_tokens, temperature=temperature)
        c = resp.choices[0]
        return ModelResponse(
            content=c.message.content or "", model=resp.model,
            usage={"input_tokens": resp.usage.prompt_tokens if resp.usage else 0, "output_tokens": resp.usage.completion_tokens if resp.usage else 0},
            finish_reason=c.finish_reason or "stop",
        )
