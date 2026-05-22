"""Code scanner — reads a codebase and extracts file metadata + content for Agent analysis."""

from __future__ import annotations

import fnmatch
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class FileInfo:
    """Metadata and content of a single source file."""
    path: str
    language: str
    lines: int
    size_bytes: int
    has_docstrings: bool
    has_type_hints: bool
    classes: list[str] = field(default_factory=list)
    functions: list[str] = field(default_factory=list)
    imports: list[str] = field(default_factory=list)
    content: str = ""

    def summary(self) -> str:
        parts = [f"{self.path} ({self.language}, {self.lines} lines)"]
        if self.classes:
            parts.append(f"  classes: {', '.join(self.classes)}")
        if self.functions:
            parts.append(f"  functions: {', '.join(self.functions)}")
        if self.has_docstrings:
            parts.append("  has docstrings")
        if self.has_type_hints:
            parts.append("  has type hints")
        return "\n".join(parts)


EXTENSION_MAP = {
    ".py": "python", ".js": "javascript", ".ts": "typescript", ".tsx": "typescript",
    ".jsx": "javascript", ".java": "java", ".go": "go", ".rs": "rust",
    ".rb": "ruby", ".php": "php", ".cs": "csharp", ".cpp": "cpp", ".c": "c",
}

IGNORE_PATTERNS = [
    "*/__pycache__/*", "*/node_modules/*", "*/.git/*", "*/venv/*",
    "*/.venv/*", "*/dist/*", "*/build/*", "*.pyc", "*.pyo",
    "*.min.js", "*.min.css", "*.map",
]


def _should_ignore(path: str, extra_patterns: list[str] | None = None) -> bool:
    patterns = IGNORE_PATTERNS + (extra_patterns or [])
    return any(fnmatch.fnmatch(path, p) for p in patterns)


def _detect_language(path: Path) -> str:
    return EXTENSION_MAP.get(path.suffix.lower(), "unknown")


def _parse_python(content: str) -> dict[str, Any]:
    """Lightweight Python AST-like parser using regex — no external deps."""
    import re
    classes = re.findall(r"^class\s+(\w+)", content, re.MULTILINE)
    functions = re.findall(r"^def\s+(\w+)|^\s+def\s+(\w+)", content, re.MULTILINE)
    flat_funcs = [f[0] or f[1] for f in functions if f[0] or f[1]]
    imports = re.findall(r"^(?:from\s+[\w.]+\s+)?import\s+(.+)$", content, re.MULTILINE)
    has_docstrings = '"""' in content or "'''" in content
    has_type_hints = bool(re.search(r"def\s+\w+\(.*:\s*\w+", content)) or bool(re.search(r"->\s*\w+", content))
    return {
        "classes": classes, "functions": flat_funcs, "imports": imports,
        "has_docstrings": has_docstrings, "has_type_hints": has_type_hints,
    }


def _parse_js_ts(content: str) -> dict[str, Any]:
    import re
    classes = re.findall(r"class\s+(\w+)", content)
    functions = re.findall(r"(?:function\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:\([^)]*\)\s*=>|\bfunction\b))", content)
    flat_funcs = [f[0] or f[1] for f in functions if f[0] or f[1]]
    imports = re.findall(r"import\s+.*?from\s+['\"](.+?)['\"]", content)
    return {
        "classes": classes, "functions": flat_funcs, "imports": imports,
        "has_docstrings": "/**" in content, "has_type_hints": ": " in content,
    }


def _parse_java(content: str) -> dict[str, Any]:
    import re
    classes = re.findall(r"(?:public\s+)?(?:class|interface|enum)\s+(\w+)", content)
    functions = re.findall(r"(?:public|private|protected)?\s*(?:static\s+)?[\w<>\[\]]+\s+(\w+)\s*\(", content)
    imports = re.findall(r"import\s+([\w.]+);", content)
    return {
        "classes": classes, "functions": functions, "imports": imports,
        "has_docstrings": "/**" in content, "has_type_hints": True,
    }


PARSERS = {"python": _parse_python, "javascript": _parse_js_ts, "typescript": _parse_js_ts, "java": _parse_java}


class CodeScanner:
    """Scans a directory tree and extracts source file metadata + content."""

    def __init__(self, ignore_patterns: list[str] | None = None) -> None:
        self.ignore_patterns = ignore_patterns or []

    def scan(self, root: str | Path, *, max_file_size: int = 500_000, include_content: bool = True) -> list[FileInfo]:
        """Scan a directory and return FileInfo for all source files."""
        root = Path(root).resolve()
        if not root.is_dir():
            raise ValueError(f"Not a directory: {root}")

        files: list[FileInfo] = []
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            rel = str(path.relative_to(root))
            if _should_ignore(rel, self.ignore_patterns):
                continue
            lang = _detect_language(path)
            if lang == "unknown":
                continue
            size = path.stat().st_size
            if size > max_file_size:
                continue

            content = ""
            if include_content:
                try:
                    content = path.read_text(encoding="utf-8", errors="ignore")
                except Exception:
                    continue

            lines = content.count("\n") + 1 if content else 0
            meta = PARSERS.get(lang, lambda c: {})(content)

            files.append(FileInfo(
                path=rel, language=lang, lines=lines, size_bytes=size,
                content=content, **meta,
            ))

        return files

    def scan_summary(self, root: str | Path) -> str:
        """Get a compact textual summary of the codebase for Agent consumption."""
        files = self.scan(root, include_content=False)
        lang_counts: dict[str, int] = {}
        total_lines = 0
        for f in files:
            lang_counts[f.language] = lang_counts.get(f.language, 0) + 1
            total_lines += f.lines

        lines = [f"Codebase: {Path(root).name}", f"Files: {len(files)}, Lines: {total_lines}"]
        lines.append("Languages: " + ", ".join(f"{k}({v})" for k, v in sorted(lang_counts.items())))
        return "\n".join(lines)

    def get_file_content(self, root: str | Path, file_path: str) -> str:
        """Read a single file's content."""
        full = Path(root) / file_path
        return full.read_text(encoding="utf-8", errors="ignore") if full.exists() else ""
