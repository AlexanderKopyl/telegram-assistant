import asyncio
import logging
from aiogram import Bot, Dispatcher
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from ...shared.config import Config
from .router import create_router
from .middlewares.allowlist import AllowlistMiddleware
from .middlewares.errors import ErrorMiddleware
from .middlewares.logging import LoggingMiddleware
from .middlewares.service import ServiceMiddleware

logger = logging.getLogger(__name__)

def create_send_callback(bot, service):
    async def send_and_mark(user_id: int, chat_id: int, reminder_id: int, text: str):
        await bot.send_message(chat_id, f"⏰ Reminder #{reminder_id}: {text}")
        service.mark_sent(reminder_id)
    return send_and_mark

async def run_polling(service, scheduler: AsyncIOScheduler):
    Config.validate()

    bot = Bot(token=Config.BOT_TOKEN)
    dp = Dispatcher()

    # Set send callback
    send_callback = create_send_callback(bot, service)
    service.set_send_callback(send_callback)

    router = create_router()
    dp.include_router(router)

    # Add middlewares
    dp.message.middleware(ServiceMiddleware(service))
    dp.message.middleware(AllowlistMiddleware())
    dp.message.middleware(LoggingMiddleware())
    dp.message.middleware(ErrorMiddleware())

    # Start scheduler
    scheduler.start()

    logger.info("Bot started")
    try:
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        logger.info("Bot stopped")
    finally:
        scheduler.shutdown()
