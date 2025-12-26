# Telegram Reminders Bot

## Overview

This is a local Telegram bot that schedules and sends reminders. It runs as a long‑polling process (no webhook). The bot only works while the process is running.

## Project Structure

Key paths (workspace root is the repo parent; bot lives in `bot/`):

```
.
├── .vscode/
│   ├── launch.json
│   └── settings.json
└── bot/
    ├── .env.example
    ├── README.md
    ├── requirements.txt
    ├── src/
    │   ├── main.py
    │   ├── shared/
    │   │   ├── config.py
    │   │   ├── logger.py
    │   │   └── storage/sqlite.py
    │   ├── modules/
    │   │   └── reminders/
    │   │       ├── application/parse.py
    │   │       ├── application/service.py
    │   │       └── infrastructure/{repository.py,scheduler.py}
    │   └── transport/telegram/
    │       ├── polling_runner.py
    │       ├── router.py
    │       ├── handlers.py
    │       └── middlewares/{allowlist.py,logging.py,errors.py,service.py}
    └── var/
        └── logs/app.log
```

## Runtime Flow

End‑to‑end flow for an incoming update:

1. `bot/src/main.py` validates config, sets up logging, builds storage/repo/scheduler/service, and schedules active reminders.
2. `bot/src/transport/telegram/polling_runner.py` starts the Telegram bot and dispatcher, registers middlewares and the router, and starts the scheduler.
3. `bot/src/transport/telegram/router.py` registers command handlers from `handlers.py`.
4. Each handler uses the injected `service` from `ServiceMiddleware` to call the application layer.
5. `ReminderService.add_reminder()` stores a reminder in SQLite via `ReminderRepository` and schedules a job via `ReminderScheduler`.
6. When APScheduler fires, it calls `ReminderService._send_reminder()`.
7. `_send_reminder()` invokes the send callback set by `polling_runner.py`.
8. The send callback sends the Telegram message and then calls `service.mark_sent(reminder_id)`.

File path sequence for a reminder:

`handlers.py` → `application/service.py` → `infrastructure/repository.py` → `infrastructure/scheduler.py` → `application/service.py` → `polling_runner.py` → `service.mark_sent()`.

## Configuration (.env)

Environment variables used by the code (`bot/src/shared/config.py`):

- `BOT_TOKEN` (required)
- `ALLOWED_USER_IDS` (required, comma‑separated integers)
- `TIMEZONE` (default `UTC`)
- `DB_PATH` (default `var/app.sqlite`)
- `LOG_PATH` (default `var/logs/app.log`)

Example (`bot/.env.example`):

```
BOT_TOKEN=__PUT_TOKEN__
ALLOWED_USER_IDS=123456789
TIMEZONE=Europe/Kyiv
DB_PATH=var/app.sqlite
LOG_PATH=var/logs/app.log
```

Security notes:

- Do not commit real tokens or user IDs.
- If `ALLOWED_USER_IDS` is empty, startup fails and all users are blocked.
- Allowlist is enforced by middleware and replies with `Access denied.` to unauthorized users.

## Local Setup & Run

From the repo root:

```
cd bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Run as a module (required for package‑relative imports):

```
cd bot
python -m src.main
```

Doctor checks:

```
python -c "import sys; print(sys.executable)"
python -c "import apscheduler; print(apscheduler.__version__)"
```

## VSCode Debugging

Preferred setup:

- Open the workspace at the repo root (`/home/oleksandr/Downloads/telegrammbot`) so `.vscode/launch.json` and `.vscode/settings.json` apply.
- Use the debug config `Bot: run (polling)` which runs module `src.main` with CWD `${workspaceFolder}/bot` and interpreter `${workspaceFolder}/bot/.venv/bin/python`.

There is also a legacy `.vscode` folder under `bot/` that runs `src/main.py` as a file. That mode will trigger relative import errors. Prefer the repo‑root `.vscode` configuration.

Common issues:

- Wrong interpreter selected → check `python.defaultInterpreterPath` and the active VSCode interpreter.
- Missing dependencies → run `pip install -r requirements.txt` in `bot/`.
- Import errors → ensure you are running `python -m src.main` (module), not `python src/main.py` (file).

## Commands

Commands are registered in `bot/src/transport/telegram/router.py` and implemented in `bot/src/transport/telegram/handlers.py`.

- `/start` → replies `Bot is running. Use /help`
- `/help` → prints usage
- `/remind HH:MM text`
  - Schedules for today at `HH:MM` in `TIMEZONE`.
  - If the time has already passed today, it schedules for tomorrow.
- `/remind YYYY-MM-DD HH:MM text`
  - Schedules for the provided date/time in `TIMEZONE`.
- `/reminds` → lists active reminders as `#id — YYYY-MM-DD HH:MM — text`
- `/remind_del ID` → deletes a reminder by id

Examples:

```
/remind 14:30 call mom
/remind 2025-01-01 09:00 pay rent
/reminds
/remind_del 3
```

Error messages and edge cases:

- Invalid `/remind` format → `Format: /remind HH:MM text OR /remind YYYY-MM-DD HH:MM text`
- Invalid `/remind_del` usage → `Usage: /remind_del ID`
- Deleting a missing reminder → `Not found.`
- Past time with `HH:MM` → schedules for tomorrow

## How to Add a New Command

1. Add a handler in `bot/src/transport/telegram/handlers.py`.
2. Register it in `bot/src/transport/telegram/router.py`.
3. Put business logic in `bot/src/modules/reminders/application/service.py` or a new application module.
4. If you need persistence, add methods in `bot/src/modules/reminders/infrastructure/repository.py`.
5. Keep Telegram API calls in the transport layer (handlers or send callback), not the application layer.

Example: add a `/ping` command that returns `pong`.

`bot/src/transport/telegram/handlers.py`:

```
async def ping_handler(message: Message):
    await message.reply("pong")
```

`bot/src/transport/telegram/router.py`:

```
router.message.register(ping_handler, Command("ping"))
```

Pitfalls to avoid:

- Do not write SQL in handlers; use the repository.
- Do not call `aiogram` from the application layer.
- Keep imports consistent with module execution (`python -m src.main`).
- APScheduler shutdown is non‑awaitable; call `scheduler.shutdown()`.

## Troubleshooting

- `ModuleNotFoundError: apscheduler` → `pip install -r requirements.txt` inside `bot/`.
- `attempted relative import with no known parent package` → run `python -m src.main` from `bot/`.
- Wrong venv selected → `python -c "import sys; print(sys.executable)"`.
- `AttributeError: 'ReminderService' object has no attribute 'set_send_callback'` → ensure `bot/src/modules/reminders/application/service.py` defines `set_send_callback` and `_send_reminder` is async.
