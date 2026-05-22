"""Configuration loader."""

import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    load_dotenv()
    if path is None:
        path = Path.cwd() / "config.yaml"
    else:
        path = Path(path)
    if not path.exists():
        return {"default_provider": "mimo", "providers": {}, "pipeline": {}, "output": {}}
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}
