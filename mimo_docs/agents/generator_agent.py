"""Generator Agent — produces comprehensive documentation from structural + quality analysis."""

from __future__ import annotations

from typing import Any

from mimo_docs.agents.base import BaseAgent


class GeneratorAgent(BaseAgent):
    role = "generator"
    description = "Documentation generator — README, API docs, architecture docs"

    def system_prompt(self) -> str:
        return """You are a Senior Technical Writer. Given structural analysis and code quality reports, generate comprehensive project documentation.

Generate these documents (each clearly separated):

### Document 1: README.md
- Project name and one-line description
- Features list
- Tech stack
- Installation guide
- Quick start with code examples
- Project structure tree
- Configuration section
- Contributing guidelines
- License

### Document 2: API Reference
- For each public class/function: signature, parameters, return type, description
- Group by module/file
- Include usage examples for key functions

### Document 3: Architecture Guide
- System overview diagram (text-based)
- Component responsibilities
- Data flow description
- Design patterns used
- Key decisions and rationale

Output clean, production-ready Markdown. Use actual names from the codebase — no placeholders."""

    async def execute(self, context: Any) -> str:
        scanner_output = context.get("scanner")
        analyzer_output = context.get("analyzer")
        files = context.files

        # Collect key source files for reference
        key_files = [f for f in files if f.classes or (f.functions and f.lines > 20)]
        file_list = ", ".join(f.path for f in key_files[:20])

        prompt = f"""## Documentation Generation Request

### Project Info
- Target: {context.target_dir}
- Source files: {file_list}

### Structural Analysis (from Scanner Agent)
{scanner_output[:3000]}

### Quality Analysis (from Analyzer Agent)
{analyzer_output[:2000]}

---

Generate the three documentation documents listed above. Use the actual code structure and names from the analysis. Make the documentation production-ready."""

        resp = await self.think(prompt)
        context.record_usage(resp.usage.get("input_tokens", 0), resp.usage.get("output_tokens", 0))
        return resp.content
