from aiogram import BaseMiddleware
from aiogram.types import Message
from ....shared.logger import setup_logger

logger = setup_logger()

class LoggingMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: Message, data):
        logger.info(f"Message from {event.from_user.id}: {event.text}")
        return await handler(event, data)