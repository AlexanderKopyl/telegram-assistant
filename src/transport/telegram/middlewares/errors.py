from aiogram import BaseMiddleware
from aiogram.types import Message
from ....shared.logger import setup_logger

logger = setup_logger()

class ErrorMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: Message, data):
        try:
            return await handler(event, data)
        except Exception as e:
            logger.error(f"Error handling message: {e}")
            await event.reply("An error occurred. Please try again.")