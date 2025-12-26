import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from .shared.config import Config
from .shared.storage.sqlite import SQLiteStorage
from .shared.logger import setup_logger
from .modules.reminders.infrastructure.repository import ReminderRepository
from .modules.reminders.infrastructure.scheduler import ReminderScheduler
from .modules.reminders.application.service import ReminderService
from .transport.telegram.polling_runner import run_polling

def main():
    Config.validate()

    logger = setup_logger()
    logger.info("Starting bot...")

    storage = SQLiteStorage()
    repo = ReminderRepository(storage)
    scheduler = AsyncIOScheduler()
    sched_adapter = ReminderScheduler(scheduler)
    service = ReminderService(repo, sched_adapter)

    # Load and schedule active reminders
    service.load_and_schedule_active()

    asyncio.run(run_polling(service, scheduler))

if __name__ == "__main__":
    main()