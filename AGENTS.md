# Codex Agent Rules — Telegram Reminders Bot (Python 3.11, aiogram v3)

## Prime directive
Make the smallest safe change that fixes the request. Preserve behavior. No drive-by refactors.

## Project scope (this repo)
Allowed edit roots:
- src/
- .vscode/
- requirements.txt
- README.md
- .env.example
- .gitignore

Forbidden / do-not-touch (generated / local):
- .venv/ venv/
- **/__pycache__/
- **/*.pyc
- var/ (runtime DB/logs) unless task explicitly requires scaffolding (prefer docs-only changes)
- Any new dependency manager (poetry/uv) unless explicitly requested

## Default workflow (must follow)
1) Inspect: locate the exact entrypoint + import graph + call sites.
2) Plan: list files to change + minimal intent (2–6 bullets).
3) Patch: minimal multi-file edit.
4) Verify: run the safest checks (below).
5) Summarize: what changed + how to run.

## How to run (IMPORTANT)
- Prefer module execution to avoid relative import issues:
  - python -m src.main
- VSCode debug should also run module, not src/main.py directly.

## Verification checklist
- Always: python -m compileall src
- If present: ruff check ., mypy ., pytest -q
- Smoke run (no network beyond Telegram):
  - BOT_TOKEN must be set (use .env based on .env.example)
  - python -m src.main

## Ask-first (only if ambiguous; max 2 questions)
- Expected behavior / acceptance criteria
- How you reproduce the issue (command + input)
