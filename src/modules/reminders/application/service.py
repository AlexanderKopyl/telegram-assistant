from datetime import datetime
from zoneinfo import ZoneInfo
from ...shared.config import Config
from ..domain.reminder import Reminder
from ..infrastructure.repository import ReminderRepository
from ..infrastructure.scheduler import ReminderScheduler

TIMEZONE = ZoneInfo(Config.TIMEZONE)

class ReminderService:
    def __init__(self, repo: ReminderRepository, scheduler: ReminderScheduler):
        self.repo = repo
        self.scheduler = scheduler

    def add_reminder(self, user_id: int, chat_id: int, run_at_utc: datetime, text: str) -> int:
        reminder = Reminder(
            id=None,
            user_id=user_id,
            chat_id=chat_id,
            text=text,
            run_at_utc=run_at_utc,
            status='active',
            created_at_utc=datetime.now(ZoneInfo('UTC'))
        )
        reminder_id = self.repo.save(reminder)
        self.scheduler.schedule_reminder(reminder_id, run_at_utc, self._send_reminder, user_id, chat_id, reminder_id, text)
        return reminder_id

    def list_reminders(self, user_id: int) -> list[Reminder]:
        return self.repo.get_active_by_user(user_id)

    def delete_reminder(self, user_id: int, reminder_id: int) -> bool:
        reminder = self.repo.get_by_id_and_user(reminder_id, user_id)
        if reminder and reminder.status == 'active':
            self.repo.mark_deleted(reminder_id)
            self.scheduler.unschedule_reminder(reminder_id)
            return True
        return False

    def load_and_schedule_active(self):
        reminders = self.repo.get_all_active()
        for r in reminders:
            self.scheduler.schedule_reminder(r.id, r.run_at_utc, self._send_reminder, r.user_id, r.chat_id, r.id, r.text)

    def _send_reminder(self, user_id: int, chat_id: int, reminder_id: int, text: str):
        # This will be called by scheduler, but we need to send message via bot
        # We'll set this later in main.py
        pass

    def mark_sent(self, reminder_id: int):
        self.repo.mark_sent(reminder_id)