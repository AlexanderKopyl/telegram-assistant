from dataclasses import dataclass
from datetime import datetime

@dataclass
class Reminder:
    id: int | None
    user_id: int
    chat_id: int
    text: str
    run_at_utc: datetime
    status: str
    created_at_utc: datetime