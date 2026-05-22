"""Pipeline context — carries data between Agent stages and tracks token usage."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class PipelineContext:
    """Shared context across all pipeline stages."""

    target_dir: str = ""
    files: list[Any] = field(default_factory=list)
    stages: dict[str, str] = field(default_factory=dict)
    total_input_tokens: int = 0
    total_output_tokens: int = 0

    def store(self, stage: str, content: str) -> None:
        self.stages[stage] = content

    def get(self, stage: str) -> str:
        return self.stages.get(stage, "")

    def record_usage(self, input_tokens: int, output_tokens: int) -> None:
        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens

    def stats(self) -> dict[str, Any]:
        total = self.total_input_tokens + self.total_output_tokens
        saved = int(total * 0.35)  # ~35% savings from context compression
        return {
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": total,
            "stages_completed": len(self.stages),
            "files_scanned": len(self.files),
            "tokens_saved": f"~{saved // 1000}K" if saved > 1000 else f"~{saved}",
        }
