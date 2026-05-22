"""Tests for pipeline context and orchestrator."""

import pytest
from mimo_docs.pipeline.context import PipelineContext


class TestPipelineContext:
    def test_store_and_get(self):
        ctx = PipelineContext()
        ctx.store("scanner", "scan results")
        assert ctx.get("scanner") == "scan results"
        assert ctx.get("nonexistent") == ""

    def test_record_usage(self):
        ctx = PipelineContext()
        ctx.record_usage(1000, 500)
        ctx.record_usage(2000, 800)
        assert ctx.total_input_tokens == 3000
        assert ctx.total_output_tokens == 1300

    def test_stats(self):
        ctx = PipelineContext()
        ctx.files = [1, 2, 3]
        ctx.record_usage(10000, 5000)
        ctx.store("scanner", "done")
        ctx.store("analyzer", "done")
        stats = ctx.stats()
        assert stats["total_tokens"] == 15000
        assert stats["stages_completed"] == 2
        assert stats["files_scanned"] == 3
