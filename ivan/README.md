# ivan

A small, safe, local AI-agent CLI. It connects to your **local llama.cpp
server**, loads selected **BuilderStudio skills** from this repo, and returns a
practical, decision-ready answer.

ivan is **read-only by design**:

- It never edits, deletes, or overwrites your project files.
- It only talks to the local endpoint you configure (`http://127.0.0.1:8080/v1`
  by default). Nothing is sent to external APIs.
- The project commands send a *truncated snapshot* of text files to your local
  model so it has context.

This is intentionally the smallest useful version — an advisor, not an
autonomous coding agent.

---

## Project layout

```
ivan/
  README.md
  requirements.txt
  .env.example
  ivan.py             # CLI entry point (argparse)
  config.py           # env-driven config + defaults
  skills.py           # skill loading + bundles
  project_context.py  # read-only project snapshot
  prompts.py          # system/user prompt construction
  tests/
    test_skills.py
```

---

## Setup

Requires Python 3.10+.

```bash
cd ivan
python -m venv .venv && source .venv/bin/activate   # optional
pip install -r requirements.txt
```

Configure via environment variables (all optional — defaults shown):

| Variable | Default | Purpose |
| --- | --- | --- |
| `IVAN_LLAMA_BASE_URL` | `http://127.0.0.1:8080/v1` | Local OpenAI-compatible endpoint |
| `IVAN_MODEL` | `local-model` | Model name sent to the endpoint |
| `IVAN_SKILLS_ROOT` | `./builderstudio-skills/skill-repositories` | Folder holding skill dirs |
| `IVAN_MAX_FILES` | `50` | Max files in a project snapshot |
| `IVAN_MAX_CHARS_PER_FILE` | `12000` | Max characters read per file |

> **In this repo** the skills live at `../skill-repositories` relative to the
> `ivan/` folder. Run with:
> ```bash
> export IVAN_SKILLS_ROOT=../skill-repositories
> ```
> See `.env.example`. ivan does not auto-load `.env`; export the vars yourself
> (e.g. `set -a; source .env; set +a`).

---

## Start your llama.cpp server

ivan expects a server already running. Example:

```bash
./build/bin/llama-server \
  -m ./models/YOUR_MODEL.gguf \
  -c 8192 \
  --host 127.0.0.1 \
  --port 8080
```

If the server is not reachable, ivan prints this command and exits cleanly.

---

## Usage

```bash
# Ask a free-form question (skills: coherence)
python ivan.py ask "What is the smallest safe way to add auth to a Flask app?"

# Review a project (correctness, security, maintainability, etc.)
python ivan.py review /path/to/project

# Architecture assessment + smallest next improvement
python ivan.py architect /path/to/project

# Safe, prioritized cleanup plan (never edits files)
python ivan.py cleanplan /path/to/project

# Deployment readiness (env vars, Docker, health checks, docs, risks)
python ivan.py ship /path/to/project

# List discovered skills and the bundle each command uses
python ivan.py list-skills
```

### Skill bundles

Each command loads a focused stack of skills (edit `SKILL_BUNDLES` in
`skills.py` to change):

| Command | Skills |
| --- | --- |
| `ask` | coherence-skill |
| `review` | professional-developer-skill, coherence-skill |
| `architect` | mimar-skill, coherence-skill |
| `cleanplan` | cleaner-skill, professional-developer-skill, coherence-skill |
| `ship` | cloud-deployment-shipyou-skill, archivist-skill, coherence-skill |

### Answer format

Every answer is framed for quick decisions:

```
Summary
Decision
Key findings
Recommended next step
Risks / guardrails
Implementation plan
```

---

## Tests

```bash
cd ivan
python -m pytest
```

Covers skill loading, missing-skill error messages, bundle loading, and skill
discovery.

---

## Troubleshooting

- **"Could not reach the local llama.cpp server"** — start the server (see
  above) and confirm `IVAN_LLAMA_BASE_URL` matches its host/port.
- **"Skill '...' not found"** — the error shows exactly where ivan looked. Set
  `IVAN_SKILLS_ROOT` to the directory that contains the skill folders
  (`../skill-repositories` in this repo). Run `python ivan.py list-skills` to
  see what ivan can find.
- **"The 'openai' package is not installed"** — `pip install -r requirements.txt`.
- **Snapshot too big / slow** — lower `IVAN_MAX_FILES` and
  `IVAN_MAX_CHARS_PER_FILE`.

---

## Safety guarantees

- No file writes, deletes, or overwrites.
- No destructive shell commands.
- No external network calls beyond your configured local endpoint.
- Project contents stay local — they go only to your llama.cpp server.
