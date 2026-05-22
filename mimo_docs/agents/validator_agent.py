"""Validator Agent — validates generated docs against actual code for accuracy."""

from __future__ import annotations

from typing import Any

from mimo_docs.agents.base import BaseAgent


class ValidatorAgent(BaseAgent):
    role = "validator"
    description = "Documentation accuracy validator"

    def system_prompt(self) -> str:
        return """You are a Documentation QA Specialist. Your job is to validate generated documentation against the actual source code.

Check for:

1. **Factual Accuracy** — Do mentioned classes/functions actually exist in the code?
2. **Completeness** — Are all public APIs documented? Are there missing modules?
3. **Consistency** — Do parameter names match? Do return types match?
4. **Outdated Info** — Does the docs reference code that doesn't exist?
5. **Installation Instructions** — Would the setup steps actually work?
6. **Code Examples** — Would the examples actually run?

Output format:

## Validation Result: PASS / NEEDS_FIXES

### Accuracy Score: X/10

### Issues Found
- [SEVERITY] Document:Section — Issue description and suggested fix

### Missing Documentation
- List any significant undocumented public APIs

### Summary
One paragraph overall assessment."""

    async def execute(self, context: Any) -> str:
        generated_docs = context.get("generator")
        files = context.files

        # Build a reference index of actual code symbols
        all_classes = []
        all_functions = []
        for f in files:
            for c in f.classes:
                all_classes.append(f"{f.path}::{c}")
            for fn in f.functions:
                all_functions.append(f"{f.path}::{fn}")

        prompt = f"""## Documentation Validation Request

### Generated Documentation
{generated_docs[:4000]}

### Actual Code Reference (for verification)

**Classes found in codebase:**
{chr(10).join('- ' + c for c in all_classes[:50])}

**Functions found in codebase:**
{chr(10).join('- ' + fn for fn in all_functions[:80])}

---

Validate the generated documentation against the actual code. Report any inaccuracies, missing items, or issues."""

        resp = await self.think(prompt)
        context.record_usage(resp.usage.get("input_tokens", 0), resp.usage.get("output_tokens", 0))
        return resp.content
