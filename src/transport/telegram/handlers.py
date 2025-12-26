from aiogram.types import Message
from zoneinfo import ZoneInfo
from ...shared.config import Config
from ...modules.reminders.application.parse import parse_remind_command

TIMEZONE = ZoneInfo(Config.TIMEZONE)

async def start_handler(message: Message):
    await message.reply("Bot is running. Use /help")

async def help_handler(message: Message):
    help_text = """
/remind HH:MM text
/remind YYYY-MM-DD HH:MM text
/reminds
/remind_del ID
"""
    await message.reply(help_text.strip())

async def remind_handler(message: Message, service):
    args = message.text[len('/remind '):].strip()
    parsed = parse_remind_command(args)
    if not parsed:
        await message.reply("Format: /remind HH:MM text OR /remind YYYY-MM-DD HH:MM text")
        return

    run_at_utc, text = parsed
    reminder_id = service.add_reminder(
        message.from_user.id,
        message.chat.id,
        run_at_utc,
        text
    )
    run_at_local = run_at_utc.astimezone(TIMEZONE)
    await message.reply(f"✅ Scheduled #{reminder_id} at {run_at_local.strftime('%Y-%m-%d %H:%M')}")

async def reminds_handler(message: Message, service):
    reminders = service.list_reminders(message.from_user.id)
    if not reminders:
        await message.reply("No active reminders.")
        return

    lines = []
    for r in reminders:
        local_time = r.run_at_utc.astimezone(TIMEZONE).strftime('%Y-%m-%d %H:%M')
        lines.append(f"#{r.id} — {local_time} — {r.text}")
    await message.reply("\n".join(lines))

async def remind_del_handler(message: Message, service):
    try:
        reminder_id = int(message.text.split()[1])
    except (IndexError, ValueError):
        await message.reply("Usage: /remind_del ID")
        return

    if service.delete_reminder(message.from_user.id, reminder_id):
        await message.reply(f"🗑 Deleted reminder #{reminder_id}")
    else:
        await message.reply("Not found.")