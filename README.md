# Telegram Reminders Bot

A local Telegram bot for managing reminders using Python, aiogram, APScheduler, and SQLite.

## Setup

1. Create a virtual environment:
   ```
   python3 -m venv .venv
   ```

2. Activate the virtual environment:
   ```
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Copy the environment file and edit it:
   ```
   cp .env.example .env
   ```
   Edit `.env` with your actual `BOT_TOKEN`, `ALLOWED_USER_IDS`, `TIMEZONE`, `DB_PATH`, and `LOG_PATH`.

## Run

Start the bot:
```
python -m src.main
```

The bot will start polling and restore any active reminders from the database.