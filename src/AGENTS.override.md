# src/ override — focus edits inside src/

- Default to editing ONLY files under src/ for code changes.
- If you must touch root files (requirements.txt, README.md, .vscode/*), justify briefly in the plan.
- Do not create new top-level packages unless necessary; prefer extending existing:
  - src/shared/
  - src/modules/reminders/
  - src/transport/telegram/
