"""Tests for the code scanner module."""

import pytest
from pathlib import Path
from mimo_docs.scanner.code_scanner import CodeScanner, FileInfo, _detect_language, _parse_python


class TestDetectLanguage:
    def test_python(self):
        assert _detect_language(Path("app.py")) == "python"

    def test_javascript(self):
        assert _detect_language(Path("index.js")) == "javascript"

    def test_typescript(self):
        assert _detect_language(Path("main.ts")) == "typescript"

    def test_java(self):
        assert _detect_language(Path("App.java")) == "java"

    def test_unknown(self):
        assert _detect_language(Path("data.json")) == "unknown"


class TestParsePython:
    def test_classes_and_functions(self):
        code = '''
class User:
    def __init__(self, name):
        self.name = name

def create_user(name):
    return User(name)
'''
        result = _parse_python(code)
        assert "User" in result["classes"]
        assert "create_user" in result["functions"]

    def test_docstrings_detected(self):
        code = '"""Module docstring."""\ndef foo(): pass'
        result = _parse_python(code)
        assert result["has_docstrings"] is True

    def test_type_hints_detected(self):
        code = "def greet(name: str) -> str:\n    return f'Hello {name}'"
        result = _parse_python(code)
        assert result["has_type_hints"] is True


class TestCodeScanner:
    def test_scan_directory(self, tmp_path):
        (tmp_path / "main.py").write_text("def main():\n    pass\n")
        (tmp_path / "utils.py").write_text("class Helper:\n    pass\n")
        scanner = CodeScanner()
        files = scanner.scan(tmp_path)
        assert len(files) == 2
        paths = {f.path for f in files}
        assert "main.py" in paths
        assert "utils.py" in paths

    def test_scan_ignores_pycache(self, tmp_path):
        (tmp_path / "main.py").write_text("x = 1\n")
        cache = tmp_path / "__pycache__"
        cache.mkdir()
        (cache / "main.cpython-311.pyc").write_bytes(b"\x00")
        scanner = CodeScanner()
        files = scanner.scan(tmp_path)
        assert len(files) == 1

    def test_scan_summary(self, tmp_path):
        (tmp_path / "app.py").write_text("x = 1\ny = 2\n")
        scanner = CodeScanner()
        summary = scanner.scan_summary(tmp_path)
        assert "Files: 1" in summary
        assert "python" in summary

    def test_file_info_summary(self):
        fi = FileInfo(path="app.py", language="python", lines=100, size_bytes=2000,
                      has_docstrings=True, has_type_hints=False,
                      classes=["App", "Config"], functions=["main", "init"])
        s = fi.summary()
        assert "app.py" in s
        assert "App" in s
