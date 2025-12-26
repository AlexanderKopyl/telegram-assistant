from aiogram import BaseMiddleware

class ServiceMiddleware(BaseMiddleware):
    def __init__(self, service):
        self.service = service

    async def __call__(self, handler, event, data):
        data['service'] = self.service
        return await handler(event, data)