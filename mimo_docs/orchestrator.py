"""Orchestrator — drives the 4-stage documentation pipeline.

Pipeline: Scanner → Analyzer → Generator → Validator
Each Agent gets the target codebase + outputs from prior stages.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from mimo_docs.agents.analyzer_agent import AnalyzerAgent
from mimo_docs.agents.base import BaseAgent
from mimo_docs.agents.generator_agent import GeneratorAgent
from mimo_docs.agents.scanner_agent import ScannerAgent
from mimo_docs.agents.validator_agent import ValidatorAgent
from mimo_docs.models.provider import ModelProvider, ProviderRegistry
from mimo_docs.pipeline.context import PipelineContext
from mimo_docs.scanner.code_scanner import CodeScanner

PIPELINE_STAGES = ["scanner", "analyzer", "generator", "validator"]


class Orchestrator:
    """Coordinates multi-Agent documentation generation."""

    def __init__(self, registry: ProviderRegistry, config: dict[str, Any] | None = None, logger: logging.Logger | None = None) -> None:
        self.registry = registry
        self.config = config or {}
        self.log = logger or logging.getLogger("mimo_docs")

    def _get_provider(self, agent_name: str) -> ModelProvider:
        default = self.config.get("default_provider", "mimo")
        provider = self.registry.get(default)
        if provider is None:
            provider = next(iter(self.registry._providers.values()), None)
        if provider is None:
            raise RuntimeError(f"No provider available for '{agent_name}'")
        return provider

    def _create_agent(self, stage: str) -> BaseAgent:
        provider = self._get_provider(stage)
        classes = {
            "scanner": ScannerAgent,
            "analyzer": AnalyzerAgent,
            "generator": GeneratorAgent,
            "validator": ValidatorAgent,
        }
        cls = classes.get(stage)
        if cls is None:
            raise ValueError(f"Unknown stage: {stage}")
        return cls(provider=provider, logger=self.log)

    async def run(self, target_dir: str) -> dict[str, Any]:
        """Run the full documentation pipeline on a target directory."""
        target = str(Path(target_dir).resolve())
        self.log.info(f"Scanning codebase: {target}")

        # Step 0: Scan files
        scanner_cfg = self.config.get("pipeline", {})
        ignore = scanner_cfg.get("ignore_patterns", [])
        code_scanner = CodeScanner(ignore_patterns=ignore)
        files = code_scanner.scan(target)

        if not files:
            raise RuntimeError(f"No source files found in {target}")

        self.log.info(f"Found {len(files)} source files")

        # Initialize shared context
        ctx = PipelineContext(target_dir=target, files=files)

        # Run each pipeline stage
        for stage in PIPELINE_STAGES:
            agent = self._create_agent(stage)
            self.log.info(f"  → Stage [{stage}] running...")

            try:
                output = await agent.execute(ctx)
            except Exception as exc:
                self.log.error(f"  ✗ Stage [{stage}] failed: {exc}")
                if stage in ("scanner", "analyzer"):
                    raise
                output = f"ERROR: {exc}"

            ctx.store(stage, output)
            self.log.info(f"  ✓ Stage [{stage}] complete ({len(output)} chars)")

            # If validator finds issues, optionally re-run generator
            if stage == "validator" and "NEEDS_FIXES" in output:
                max_retries = self.config.get("pipeline", {}).get("max_retries", 1)
                for attempt in range(max_retries):
                    self.log.warning(f"  ⚠ Validator found issues. Regenerating (attempt {attempt + 1})...")
                    gen_agent = self._create_agent("generator")
                    revised = await gen_agent.execute(ctx)
                    ctx.store("generator", revised)
                    val_agent = self._create_agent("validator")
                    re_val = await val_agent.execute(ctx)
                    if "PASS" in re_val.split("\n")[0]:
                        self.log.info("  ✓ Validator passed after regeneration")
                        ctx.store("validator", re_val)
                        break

        stats = ctx.stats()
        self.log.info(f"Pipeline complete. Tokens: {stats['total_tokens']:,} across {stats['stages_completed']} stages")

        return {
            "target": target,
            "files_scanned": len(files),
            "stages": dict(ctx.stages),
            "stats": stats,
        }

    def run_sync(self, target_dir: str) -> dict[str, Any]:
        import asyncio
        return asyncio.run(self.run(target_dir))
