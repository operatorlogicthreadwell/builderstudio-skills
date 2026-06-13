"""Read a lightweight, read-only snapshot of a target project.

This never modifies the target. It walks the tree, skips noisy/binary/large
files, picks the kinds of files that describe a project, and truncates each
file so the whole snapshot stays small enough for a local model.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

# Directories we never descend into.
EXCLUDED_DIRS = {
    ".git",
    "node_modules",
    "venv",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    ".next",
    ".cache",
    "target",
    ".idea",
    ".pytest_cache",
}

# File extensions worth reading for context.
INCLUDED_SUFFIXES = {
    ".md",
    ".txt",
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".html",
    ".css",
    ".scss",
    ".json",
    ".toml",
    ".yaml",
    ".yml",
    ".ini",
    ".cfg",
    ".env.example",
}

# Exact filenames worth reading even without a matching suffix.
INCLUDED_NAMES = {
    "README",
    "Dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "Makefile",
    "requirements.txt",
    "package.json",
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "Pipfile",
    "go.mod",
    "Cargo.toml",
    ".env.example",
}

# Skip any single file larger than this (bytes) before reading.
MAX_FILE_BYTES = 200_000


@dataclass
class FileSnapshot:
    rel_path: str
    text: str
    truncated: bool


def _is_wanted(path: Path) -> bool:
    if path.name in INCLUDED_NAMES:
        return True
    if path.suffix.lower() in INCLUDED_SUFFIXES:
        return True
    # Files like "README.md" already match; catch bare "Dockerfile.dev" etc.
    if path.name.startswith("Dockerfile"):
        return True
    return False


def _looks_binary(sample: bytes) -> bool:
    return b"\x00" in sample


def collect_files(root: Path, max_files: int, max_chars: int) -> list[FileSnapshot]:
    """Walk the project and return truncated text snapshots, READMEs first."""
    snapshots: list[FileSnapshot] = []
    candidates: list[Path] = []

    for path in sorted(root.rglob("*")):
        if len(candidates) >= max_files * 4:  # cheap upper bound on scanning
            break
        if path.is_dir():
            continue
        if any(part in EXCLUDED_DIRS for part in path.parts):
            continue
        if not _is_wanted(path):
            continue
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                continue
        except OSError:
            continue
        candidates.append(path)

    # Sort so README/docs land first, then everything else alphabetically.
    def priority(p: Path) -> tuple[int, str]:
        name = p.name.lower()
        if name.startswith("readme"):
            return (0, str(p))
        if p.suffix.lower() == ".md":
            return (1, str(p))
        return (2, str(p))

    candidates.sort(key=priority)

    for path in candidates:
        if len(snapshots) >= max_files:
            break
        try:
            raw = path.read_bytes()
        except OSError:
            continue
        if _looks_binary(raw[:1024]):
            continue
        text = raw.decode("utf-8", errors="replace")
        truncated = len(text) > max_chars
        if truncated:
            text = text[:max_chars] + "\n... [truncated]"
        try:
            rel = str(path.relative_to(root))
        except ValueError:
            rel = str(path)
        snapshots.append(FileSnapshot(rel_path=rel, text=text, truncated=truncated))

    return snapshots


def build_snapshot(root: Path, max_files: int, max_chars: int) -> str:
    """Build a single text blob describing the project for the model."""
    if not root.exists():
        raise FileNotFoundError(f"Project path does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Project path is not a directory: {root}")

    files = collect_files(root, max_files=max_files, max_chars=max_chars)
    if not files:
        return f"# Project snapshot: {root}\n\n(No readable text files found.)\n"

    parts = [f"# Project snapshot: {root.resolve()}", f"Files included: {len(files)}", ""]
    for snap in files:
        parts.append(f"## FILE: {snap.rel_path}")
        parts.append("```")
        parts.append(snap.text)
        parts.append("```")
        parts.append("")
    return "\n".join(parts)
