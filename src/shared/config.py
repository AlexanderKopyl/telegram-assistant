import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    BOT_TOKEN = os.getenv('BOT_TOKEN')
    ALLOWED_USER_IDS = [int(uid.strip()) for uid in os.getenv('ALLOWED_USER_IDS', '').split(',') if uid.strip()]
    TIMEZONE = os.getenv('TIMEZONE', 'UTC')
    DB_PATH = os.getenv('DB_PATH', 'var/app.sqlite')
    LOG_PATH = os.getenv('LOG_PATH', 'var/logs/app.log')

    @classmethod
    def validate(cls):
        if not cls.BOT_TOKEN:
            raise ValueError("BOT_TOKEN is required")
        if not cls.ALLOWED_USER_IDS:
            raise ValueError("ALLOWED_USER_IDS is required")