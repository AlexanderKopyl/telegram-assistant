from aiogram import Router
from aiogram.filters import Command
from .handlers import start_handler, help_handler, remind_handler, reminds_handler, remind_del_handler

def create_router():
    router = Router()

    router.message.register(start_handler, Command("start"))
    router.message.register(help_handler, Command("help"))
    router.message.register(remind_handler, Command("remind"))
    router.message.register(reminds_handler, Command("reminds"))
    router.message.register(remind_del_handler, Command("remind_del"))

    return router