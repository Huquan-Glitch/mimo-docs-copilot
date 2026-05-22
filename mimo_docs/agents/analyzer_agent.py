"""Analyzer Agent — deep code quality analysis, complexity metrics, tech debt detection."""

from __future__ import annotations

from typing import Any

from mimo_docs.agents.base import BaseAgent


class AnalyzerAgent(BaseAgent):
    role = "analyzer"
    description = "Code quality and complexity analyzer"

    def system_prompt(self) -> str:
        return """You are a Senior Code Quality Analyst. Given source code files and structural analysis, perform deep quality analysis.

Produce:

1. **Code Quality Score** (1-10) — based on readability, naming, structure
2. **Documentation Coverage** — percentage of functions/classes with docstrings
3. **Type Hint Coverage** — percentage of functions with type annotations
4. **Complexity Hotspots** — files/functions with high complexity (nested loops, deep conditionals, long functions)
5. **Tech Debt Inventory** — list specific issues: duplicated code, god classes, long methods, magic numbers
6. **Security Concerns** — hardcoded secrets, SQL injection risks, unsafe eval/exec, etc.
7. **Dependency Health** — outdated deps, circular imports, unused imports
8. **Testability Assessment** — are components loosely coupled? Are there test files?

Output structured Markdown with severity ratings (HIGH/MEDIUM/LOW) for each finding."""

    async def execute(self, context: Any) -> str:
        files = context.files
        scanner_output = context.get("scanner")

        # Build code samples for analysis (limit to top files by size)
        sorted_files = sorted(files, key=lambda f: f.lines, reverse=True)
        top_files = sorted_files[:15]  # Top 15 files for deep analysis

        code_blocks = []
        for f in top_files:
            # Truncate large files to stay within context
            content = f.content[:3000] if len(f.content) > 3000 else f.content
            code_blocks.append(f"### {f.path} ({f.language}, {f.lines} lines)\n```\n{content}\n```")

        prompt = f"""## Code Analysis Request

### Structural Summary (from Scanner Agent)
{scanner_output[:2000]}

### Top Source Files for Deep Analysis

{chr(10).join(code_blocks)}

---

Perform deep quality analysis on this codebase. Focus on actionable findings."""

        resp = await self.think(prompt)
        context.record_usage(resp.usage.get("input_tokens", 0), resp.usage.get("output_tokens", 0))
        return resp.content
