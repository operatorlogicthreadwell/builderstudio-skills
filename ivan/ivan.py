#!/usr/bin/env python3
"""ivan — a small local AI-agent CLI.

Sends a task plus selected BuilderStudio skill instructions to a local
llama.cpp server (OpenAI-compatible endpoint) and prints a decision-ready
answer. It is read-only: it never edits, deletes, or ships your files, and it
only talks to the local endpoint you configure.

Usage:
    python ivan.py ask "QUESTION"
    python ivan.py review /path/to/project
    python ivan.py architect /path/to/project
    python ivan.py cleanplan /path/to/project
    python ivan.py ship /path/to/project
    python ivan.py list-skills
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from config import Config, load_config
from project_context import build_snapshot
from prompts import build_system_prompt, build_user_prompt
from skills import (
    SKILL_BUNDLES,
    SkillNotFoundError,
    list_available_skills,
    load_bundle,
)

SERVER_HELP = """\
Could not reach the local llama.cpp server at {url}.

Start it first, for example:

  ./build/bin/llama-server \\
    -m ./models/YOUR_MODEL.gguf \\
    -c 8192 \\
    --host 127.0.0.1 \\
    --port 8080

Then re-run your ivan command.
"""


def _eprint(msg: str) -> None:
    print(msg, file=sys.stderr)


def call_model(cfg: Config, system_prompt: str, user_prompt: str) -> str:
    """Send the prompt to the local llama.cpp endpoint and return the reply."""
    try:
        from openai import OpenAI
    except ImportError:
        raise SystemExit(
            "The 'openai' package is not installed.\n"
            "  Fix: pip install -r requirements.txt"
        )

    client = OpenAI(
        base_url=cfg.base_url,
        api_key="not-needed",
        timeout=cfg.request_timeout,
    )

    try:
        resp = client.chat.completions.create(
            model=cfg.model,
            temperature=cfg.temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
    except Exception as exc:  # noqa: BLE001 - surface a friendly message
        raise SystemExit(SERVER_HELP.format(url=cfg.base_url) + f"\nDetails: {exc}")

    if not resp.choices:
        raise SystemExit("The model returned no choices.")
    return (resp.choices[0].message.content or "").strip()


def run_skill_command(cfg: Config, command: str, question: str, project: Path | None) -> int:
    """Load the bundle, build prompts, call the model, print the answer."""
    bundle = SKILL_BUNDLES[command]
    try:
        skills = load_bundle(cfg.skills_root, bundle)
    except SkillNotFoundError as exc:
        _eprint(f"Error loading skills for '{command}':\n{exc}")
        return 2

    snapshot = ""
    if project is not None:
        try:
            snapshot = build_snapshot(
                project, max_files=cfg.max_files, max_chars=cfg.max_chars_per_file
            )
        except (FileNotFoundError, NotADirectoryError) as exc:
            _eprint(f"Error reading project: {exc}")
            return 2

    system_prompt = build_system_prompt(command, [s.text for s in skills])
    user_prompt = build_user_prompt(command, question=question, snapshot=snapshot)

    loaded = ", ".join(s.name for s in skills)
    _eprint(f"[ivan] command={command} skills=[{loaded}] model={cfg.model}")
    if project is not None:
        _eprint(f"[ivan] project={project.resolve()}")

    answer = call_model(cfg, system_prompt, user_prompt)
    print(answer)
    return 0


def cmd_list_skills(cfg: Config) -> int:
    available = list_available_skills(cfg.skills_root)
    print(f"Skills root: {cfg.skills_root.resolve()}")
    if not available:
        print("No skills found. Set IVAN_SKILLS_ROOT to your skill-repositories dir.")
    else:
        print("\nAvailable skills:")
        for name in available:
            print(f"  - {name}")

    print("\nBundles:")
    for command, names in SKILL_BUNDLES.items():
        missing = [n for n in names if n not in available]
        flag = "" if not missing else f"  (missing: {', '.join(missing)})"
        print(f"  {command}: {', '.join(names)}{flag}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ivan",
        description="Local AI engineering advisor backed by llama.cpp + BuilderStudio skills.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_ask = sub.add_parser("ask", help="Ask a question (no project context).")
    p_ask.add_argument("question", help="The question to ask.")

    for name, help_text in (
        ("review", "Review a project for quality and risk."),
        ("architect", "Assess architecture and suggest the next improvement."),
        ("cleanplan", "Produce a safe, prioritized cleanup plan (no edits)."),
        ("ship", "Assess deployment readiness."),
    ):
        sp = sub.add_parser(name, help=help_text)
        sp.add_argument("project", help="Path to the target project directory.")

    sub.add_parser("list-skills", help="List available skills and bundles.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = load_config()

    if args.command == "list-skills":
        return cmd_list_skills(cfg)

    if args.command == "ask":
        return run_skill_command(cfg, "ask", question=args.question, project=None)

    # Project commands: review, architect, cleanplan, ship.
    project = Path(args.project).expanduser()
    return run_skill_command(cfg, args.command, question="", project=project)


if __name__ == "__main__":
    raise SystemExit(main())
