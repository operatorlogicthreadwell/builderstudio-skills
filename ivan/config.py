"""Configuration for the ivan CLI.

All settings come from environment variables with sensible defaults so the
tool works out of the box against a local llama.cpp server. Nothing here
reaches outside your machine unless you change IVAN_LLAMA_BASE_URL yourself.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _env_int(name: str, default: int) -> int:
    """Read an int from the environment, falling back on bad/empty values."""
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


@dataclass
class Config:
    base_url: str
    model: str
    skills_root: Path
    max_files: int
    max_chars_per_file: int
    temperature: float = 0.2
    request_timeout: int = 120


def load_config() -> Config:
    """Build a Config from the environment (or defaults)."""
    skills_root = os.environ.get(
        "IVAN_SKILLS_ROOT", "./builderstudio-skills/skill-repositories"
    ).strip()

    return Config(
        base_url=os.environ.get(
            "IVAN_LLAMA_BASE_URL", "http://127.0.0.1:8080/v1"
        ).strip(),
        model=os.environ.get("IVAN_MODEL", "local-model").strip(),
        skills_root=Path(skills_root).expanduser(),
        max_files=_env_int("IVAN_MAX_FILES", 50),
        max_chars_per_file=_env_int("IVAN_MAX_CHARS_PER_FILE", 12000),
    )
