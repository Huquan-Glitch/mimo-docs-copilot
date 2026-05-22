"""Scanner Agent — scans codebase structure, builds dependency graph, identifies patterns."""

from __future__ import annotations

from typing import Any

from mimo_docs.agents.base import BaseAgent


class ScannerAgent(BaseAgent):
    role = "scanner"
    description = "Codebase structure scanner and dependency analyzer"

    def system_prompt(self) -> str:
        return """You are a Codebase Analysis Expert. Your job is to analyze a codebase's structure and produce a comprehensive structural report.

Given a list of source files with their metadata (classes, functions, imports), produce:

1. **Project Overview** — What does this project do? (infer from file names, class names, imports)
2. **Architecture Pattern** — MVC, microservices, monolith, library, CLI tool, etc.
3. **Module Map** — List each directory/module with its purpose
4. **Dependency Graph** — Which modules depend on which (from import analysis)
5. **Entry Points** — main.py, index.ts, App.java, etc.
6. **Key Abstractions** — Core classes/interfaces and their relationships
7. **External Dependencies** — Third-party libraries used

Output clean, structured Markdown. Be specific — use actual file paths and class names from the scan data."""

    async def execute(self, context: Any) -> str:
        files = context.files
        target = context.target_dir

        file_summaries = []
        for f in files:
            lines = [f"- {f.path} ({f.language}, {f.lines}L)"]
            if f.classes:
                lines.append(f"  classes: {', '.join(f.classes)}")
            if f.functions:
                lines.append(f"  functions: {', '.join(f.functions[:10])}")
            if f.imports:
                lines.append(f"  imports: {', '.join(f.imports[:8])}")
            file_summaries.append("\n".join(lines))

        prompt = f"""## Codebase Scan Results

**Target:** {target}
**Total Files:** {len(files)}

### File Inventory

{chr(10).join(file_summaries)}

---

Analyze this codebase structure and produce the structural report described above."""

        resp = await self.think(prompt)
        context.record_usage(resp.usage.get("input_tokens", 0), resp.usage.get("output_tokens", 0))
        return resp.content
