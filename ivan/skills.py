"""Skill loading for the ivan CLI.

A "skill" is a folder under the skills root that contains a SKILL.md file.
We load the markdown text of selected skills and stitch them into the system
prompt so the local model follows those instructions.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

# Default skill bundles per command. Each command pulls in a small, focused
# stack of skills. Edit these freely to change behavior.
SKILL_BUNDLES: dict[str, list[str]] = {
    "ask": ["coherence-skill"],
    "review": ["professional-developer-skill", "coherence-skill"],
    "architect": ["mimar-skill", "coherence-skill"],
    "cleanplan": ["cleaner-skill", "professional-developer-skill", "coherence-skill"],
    "ship": ["cloud-deployment-shipyou-skill", "archivist-skill", "coherence-skill"],
}


class SkillNotFoundError(Exception):
    """Raised when a requested skill folder or SKILL.md cannot be found."""


@dataclass
class Skill:
    name: str
    path: Path
    text: str


def skill_dir(skills_root: Path, name: str) -> Path:
    return skills_root / name


def load_skill(skills_root: Path, name: str) -> Skill:
    """Load a single skill by folder name.

    Raises SkillNotFoundError with a clear, actionable message if the skill
    folder or its SKILL.md is missing.
    """
    folder = skill_dir(skills_root, name)
    skill_file = folder / "SKILL.md"

    if not folder.exists():
        raise SkillNotFoundError(
            f"Skill '{name}' not found.\n"
            f"  Looked for folder: {folder.resolve()}\n"
            f"  Fix: check the name, or set IVAN_SKILLS_ROOT to the directory\n"
            f"       that contains your skill folders "
            f"(currently: {skills_root})."
        )

    if not skill_file.exists():
        raise SkillNotFoundError(
            f"Skill '{name}' has no SKILL.md.\n"
            f"  Looked for file: {skill_file.resolve()}\n"
            f"  Fix: ensure the skill folder contains a SKILL.md file."
        )

    text = skill_file.read_text(encoding="utf-8", errors="replace")
    return Skill(name=name, path=skill_file, text=text)


def load_bundle(skills_root: Path, names: list[str]) -> list[Skill]:
    """Load every skill in a bundle. Stops at the first missing skill."""
    return [load_skill(skills_root, name) for name in names]


def list_available_skills(skills_root: Path) -> list[str]:
    """Return folder names under the skills root that contain a SKILL.md."""
    if not skills_root.exists():
        return []
    found = [
        child.name
        for child in sorted(skills_root.iterdir())
        if child.is_dir() and (child / "SKILL.md").exists()
    ]
    return found
