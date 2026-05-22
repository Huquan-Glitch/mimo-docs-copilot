"""Base Agent class for all documentation Agents."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any

from mimo_docs.models.provider import ModelProvider, ModelResponse


class BaseAgent(ABC):
    role: str = "base"
    description: str = ""

    def __init__(self, provider: ModelProvider, logger: logging.Logger | None = None) -> None:
        self.provider = provider
        self.log = logger or logging.getLogger("mimo_docs")

    @abstractmethod
    def system_prompt(self) -> str: ...

    async def think(self, user_message: str, *, temperature: float = 0.3) -> ModelResponse:
        self.log.info(f"[{self.role}] Thinking... (model={self.provider.model})")
        resp = await self.provider.generate(self.system_prompt(), user_message, temperature=temperature)
        usage = resp.usage
        self.log.info(f"[{self.role}] Done — in={usage.get('input_tokens', 0)} out={usage.get('output_tokens', 0)}")
        return resp

    @abstractmethod
    async def execute(self, context: Any) -> str: ...
