from aiogram import BaseMiddleware
from aiogram.types import Message
from ....shared.config import Config

class AllowlistMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: Message, data):
        if event.from_user and event.from_user.id in Config.ALLOWED_USER_IDS:
            return await handler(event, data)
        await event.reply("Access denied.")
        return