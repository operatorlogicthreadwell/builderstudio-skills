"""Prompt construction for the ivan CLI.

Keeps the system/user prompt text in one place so it is easy to inspect and
tweak. The response is always framed with the same decision-ready sections.
"""

from __future__ import annotations

# Every answer uses this structure so output is scannable and decision-ready.
RESPONSE_FRAME = """\
Always structure your answer with these exact sections, in this order:

Summary
Decision
Key findings
Recommended next step
Risks / guardrails
Implementation plan

Be concrete and practical. Prefer the smallest useful next step over a grand
rewrite. Do not invent files or facts that are not in the provided context."""

# Per-command focus areas appended to the system prompt.
COMMAND_FOCUS: dict[str, str] = {
    "ask": (
        "Answer the user's question directly and practically. Give a clear "
        "recommendation rather than an exhaustive survey of options."
    ),
    "review": (
        "Review the project as a careful senior engineer. Focus on:\n"
        "- correctness\n- security\n- maintainability\n- testability\n"
        "- deployment readiness\n- architecture clarity\n"
        "Call out concrete issues with file references where possible."
    ),
    "architect": (
        "Act as a software architect. Focus on:\n"
        "- current structure\n- likely intent\n- bottlenecks\n"
        "- better module boundaries\n"
        "- the smallest next architecture improvement\n"
        "Do not propose a full rewrite unless clearly justified."
    ),
    "cleanplan": (
        "Produce a SAFE cleanup plan only. Do NOT edit, delete, or rewrite "
        "any files. List cleanup actions in priority order (highest impact, "
        "lowest risk first). For each item note the risk level and how to "
        "verify nothing broke."
    ),
    "ship": (
        "Assess deployment readiness. Focus on:\n"
        "- environment variables\n- Docker / deployment readiness\n"
        "- health checks\n- docs\n- release notes\n- operational risks\n"
        "Give a clear go / no-go style decision."
    ),
}

# Global safety rules embedded in every system prompt.
SAFETY_RULES = """\
Safety rules you must follow:
- You are an advisor. You do not run commands or modify files.
- Never instruct destructive actions without clearly flagging the risk.
- Only reason about the context you were given; do not assume hidden files."""


def build_system_prompt(command: str, skills_text: list[str]) -> str:
    """Assemble the system prompt: role, skills, focus, frame, safety."""
    focus = COMMAND_FOCUS.get(command, COMMAND_FOCUS["ask"])

    sections = [
        "You are ivan, a local AI engineering advisor running against a "
        "private llama.cpp server. You combine the BuilderStudio skills below "
        "into a single coherent perspective.",
        SAFETY_RULES,
        "## Active skills",
    ]

    if skills_text:
        for text in skills_text:
            sections.append(text.strip())
    else:
        sections.append("(No skills loaded.)")

    sections.append("## Task focus")
    sections.append(focus)
    sections.append("## Output format")
    sections.append(RESPONSE_FRAME)

    return "\n\n".join(sections)


def build_user_prompt(command: str, question: str = "", snapshot: str = "") -> str:
    """Assemble the user-facing prompt with the question and/or snapshot."""
    parts: list[str] = []
    if question:
        parts.append(f"User task / question:\n{question}")
    if snapshot:
        parts.append(snapshot)
    if not parts:
        parts.append("(No task provided.)")
    return "\n\n".join(parts)
