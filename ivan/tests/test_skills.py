"""Tests for skill loading and missing-skill handling.

Run from the ivan/ directory:
    python -m pytest
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

# Make the ivan/ package modules importable when run via pytest.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from skills import (  # noqa: E402
    SKILL_BUNDLES,
    Skill,
    SkillNotFoundError,
    list_available_skills,
    load_bundle,
    load_skill,
)


def _make_skill(root: Path, name: str, body: str = "# Skill body") -> Path:
    folder = root / name
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(body, encoding="utf-8")
    return folder


def test_load_skill_reads_text(tmp_path: Path) -> None:
    _make_skill(tmp_path, "coherence-skill", "hello skill")
    skill = load_skill(tmp_path, "coherence-skill")
    assert isinstance(skill, Skill)
    assert skill.name == "coherence-skill"
    assert skill.text == "hello skill"


def test_missing_skill_folder_raises_clear_error(tmp_path: Path) -> None:
    with pytest.raises(SkillNotFoundError) as exc:
        load_skill(tmp_path, "does-not-exist")
    msg = str(exc.value)
    assert "does-not-exist" in msg          # which skill
    assert "Looked for folder" in msg        # where it looked
    assert "Fix:" in msg                     # how to fix


def test_missing_skill_md_raises_clear_error(tmp_path: Path) -> None:
    (tmp_path / "empty-skill").mkdir()
    with pytest.raises(SkillNotFoundError) as exc:
        load_skill(tmp_path, "empty-skill")
    msg = str(exc.value)
    assert "SKILL.md" in msg
    assert "Looked for file" in msg


def test_load_bundle_loads_all(tmp_path: Path) -> None:
    for name in ("a-skill", "b-skill"):
        _make_skill(tmp_path, name)
    skills = load_bundle(tmp_path, ["a-skill", "b-skill"])
    assert [s.name for s in skills] == ["a-skill", "b-skill"]


def test_load_bundle_stops_on_missing(tmp_path: Path) -> None:
    _make_skill(tmp_path, "a-skill")
    with pytest.raises(SkillNotFoundError):
        load_bundle(tmp_path, ["a-skill", "missing-skill"])


def test_list_available_skills(tmp_path: Path) -> None:
    _make_skill(tmp_path, "z-skill")
    _make_skill(tmp_path, "a-skill")
    (tmp_path / "not-a-skill").mkdir()  # no SKILL.md -> excluded
    assert list_available_skills(tmp_path) == ["a-skill", "z-skill"]


def test_list_available_skills_missing_root(tmp_path: Path) -> None:
    assert list_available_skills(tmp_path / "nope") == []


def test_bundles_reference_known_command_names() -> None:
    assert set(SKILL_BUNDLES) == {"ask", "review", "architect", "cleanplan", "ship"}
    for names in SKILL_BUNDLES.values():
        assert names and all(isinstance(n, str) for n in names)
