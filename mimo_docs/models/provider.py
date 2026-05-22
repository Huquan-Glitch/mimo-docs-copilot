"""Model provider abstraction — supports Anthropic, MiMo, and OpenAI-compatible APIs."""

from __future__ import annotations

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ModelResponse:
    content: str
    model: str
    usage: dict[str, int] = field(default_factory=dict)
    finish_reason: str = "stop"


class ModelProvider(ABC):
    def __init__(self, model: str, max_tokens: int = 8192, **kwargs: Any) -> None:
        self.model = model
        self.max_tokens = max_tokens

    @abstractmethod
    async def generate(self, system_prompt: str, user_message: str, *, temperature: float = 0.3) -> ModelResponse:
        ...

    def count_tokens(self, text: str) -> int:
        return max(1, len(text) // 4)


class ProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, ModelProvider] = {}

    def register(self, name: str, provider: ModelProvider) -> None:
        self._providers[name] = provider

    def get(self, name: str) -> ModelProvider | None:
        return self._providers.get(name)

    @classmethod
    def from_config(cls, config: dict[str, Any]) -> ProviderRegistry:
        registry = cls()
        for name, cfg in config.get("providers", {}).items():
            ptype = cfg.get("type", name)
            model = cfg.get("model", "unknown")
            max_tokens = cfg.get("max_tokens", 8192)
            api_key = os.environ.get(cfg.get("api_key_env", ""), "")

            if ptype == "anthropic":
                from mimo_docs.models.anthropic_provider import AnthropicProvider
                registry.register(name, AnthropicProvider(model=model, max_tokens=max_tokens, api_key=api_key))
            elif ptype in ("openai", "openai-compatible"):
                from mimo_docs.models.mimo_provider import OpenAICompatibleProvider
                registry.register(name, OpenAICompatibleProvider(
                    model=model, max_tokens=max_tokens, api_key=api_key, base_url=cfg.get("base_url", "")
                ))
        return registry
