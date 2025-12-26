import logging
import os
from .config import Config

def setup_logger():
    os.makedirs(os.path.dirname(Config.LOG_PATH), exist_ok=True)
    logger = logging.getLogger('telegram_bot')
    logger.setLevel(logging.INFO)

    # Create handlers
    file_handler = logging.FileHandler(Config.LOG_PATH)
    console_handler = logging.StreamHandler()

    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger