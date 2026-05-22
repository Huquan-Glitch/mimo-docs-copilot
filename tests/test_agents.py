"""Tests for all Agents."""

import pytest
from unittest.mock import AsyncMock

from mimo_docs.agents.base import BaseAgent
from mimo_docs.agents.scanner_agent import ScannerAgent
from mimo_docs.agents.analyzer_agent import AnalyzerAgent
from mimo_docs.agents.generator_agent import GeneratorAgent
from mimo_docs.agents.validator_agent import ValidatorAgent
from mimo_docs.models.provider import ModelProvider, ModelResponse


class MockProvider(ModelProvider):
    def __init__(self, text="mock"):
        super().__init__(model="mock", max_tokens=100)
        self.text = text
        self.call_count = 0

    async def generate(self, system_prompt, user_message, *, temperature=0.3):
        self.call_count += 1
        return ModelResponse(content=self.text, model="mock",
                             usage={"input_tokens": 10, "output_tokens": 20})


class TestAgentRoles:
    def test_unique_roles(self):
        agents = [ScannerAgent(MockProvider()), AnalyzerAgent(MockProvider()),
                  GeneratorAgent(MockProvider()), ValidatorAgent(MockProvider())]
        roles = [a.role for a in agents]
        assert len(roles) == len(set(roles))

    def test_system_prompts(self):
        agents = [ScannerAgent(MockProvider()), AnalyzerAgent(MockProvider()),
                  GeneratorAgent(MockProvider()), ValidatorAgent(MockProvider())]
        for agent in agents:
            assert len(agent.system_prompt()) > 50


class TestScannerAgent:
    @pytest.mark.asyncio
    async def test_execute(self):
        from mimo_docs.pipeline.context import PipelineContext
        from mimo_docs.scanner.code_scanner import FileInfo

        agent = ScannerAgent(MockProvider("## Project Overview\nTest project"))
        ctx = PipelineContext(target_dir="/tmp/test", files=[
            FileInfo(path="app.py", language="python", lines=50, size_bytes=1000,
                     has_docstrings=False, has_type_hints=False,
                     classes=["App"], functions=["main"], imports=["flask"])
        ])
        result = await agent.execute(ctx)
        assert "Project Overview" in result


class TestAnalyzerAgent:
    @pytest.mark.asyncio
    async def test_execute(self):
        from mimo_docs.pipeline.context import PipelineContext
        from mimo_docs.scanner.code_scanner import FileInfo

        agent = AnalyzerAgent(MockProvider("## Quality Score: 7/10"))
        ctx = PipelineContext(target_dir="/tmp/test", files=[
            FileInfo(path="app.py", language="python", lines=50, size_bytes=1000,
                     has_docstrings=False, has_type_hints=False, content="x = 1")
        ])
        ctx.store("scanner", "scan results")
        result = await agent.execute(ctx)
        assert "Quality Score" in result


class TestGeneratorAgent:
    @pytest.mark.asyncio
    async def test_execute(self):
        from mimo_docs.pipeline.context import PipelineContext
        from mimo_docs.scanner.code_scanner import FileInfo

        agent = GeneratorAgent(MockProvider("# README\n\nProject docs."))
        ctx = PipelineContext(target_dir="/tmp/test", files=[
            FileInfo(path="app.py", language="python", lines=50, size_bytes=1000,
                     has_docstrings=False, has_type_hints=False, content="x = 1")
        ])
        ctx.store("scanner", "scan results")
        ctx.store("analyzer", "quality report")
        result = await agent.execute(ctx)
        assert "README" in result


class TestValidatorAgent:
    @pytest.mark.asyncio
    async def test_execute_pass(self):
        from mimo_docs.pipeline.context import PipelineContext
        from mimo_docs.scanner.code_scanner import FileInfo

        agent = ValidatorAgent(MockProvider("## Validation Result: PASS\n\nAll accurate."))
        ctx = PipelineContext(target_dir="/tmp/test", files=[
            FileInfo(path="app.py", language="python", lines=50, size_bytes=1000,
                     has_docstrings=False, has_type_hints=False,
                     classes=["App"], functions=["main"], content="x = 1")
        ])
        ctx.store("generator", "# README\n\nDocs here.")
        result = await agent.execute(ctx)
        assert "PASS" in result
