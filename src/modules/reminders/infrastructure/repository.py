import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo
from src.shared.storage.sqlite import SQLiteStorage
from ..domain.reminder import Reminder

class ReminderRepository:
    def __init__(self, storage: SQLiteStorage):
        self.storage = storage

    def save(self, reminder: Reminder) -> int:
        with self.storage.get_connection() as conn:
            cursor = conn.execute('''
                INSERT INTO reminders (user_id, chat_id, text, run_at_utc, status, created_at_utc)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                reminder.user_id,
                reminder.chat_id,
                reminder.text,
                reminder.run_at_utc.isoformat(),
                reminder.status,
                reminder.created_at_utc.isoformat()
            ))
            return cursor.lastrowid

    def get_active_by_user(self, user_id: int) -> list[Reminder]:
        with self.storage.get_connection() as conn:
            rows = conn.execute('''
                SELECT id, user_id, chat_id, text, run_at_utc, status, created_at_utc
                FROM reminders
                WHERE user_id = ? AND status = 'active'
                ORDER BY run_at_utc ASC
            ''', (user_id,)).fetchall()
            return [self._row_to_reminder(row) for row in rows]

    def get_all_active(self) -> list[Reminder]:
        with self.storage.get_connection() as conn:
            rows = conn.execute('''
                SELECT id, user_id, chat_id, text, run_at_utc, status, created_at_utc
                FROM reminders
                WHERE status = 'active'
                ORDER BY run_at_utc ASC
            ''').fetchall()
            return [self._row_to_reminder(row) for row in rows]

    def get_by_id_and_user(self, reminder_id: int, user_id: int) -> Reminder | None:
        with self.storage.get_connection() as conn:
            row = conn.execute('''
                SELECT id, user_id, chat_id, text, run_at_utc, status, created_at_utc
                FROM reminders
                WHERE id = ? AND user_id = ?
            ''', (reminder_id, user_id)).fetchone()
            return self._row_to_reminder(row) if row else None

    def mark_deleted(self, reminder_id: int):
        with self.storage.get_connection() as conn:
            conn.execute('UPDATE reminders SET status = ? WHERE id = ?', ('deleted', reminder_id))

    def mark_sent(self, reminder_id: int):
        with self.storage.get_connection() as conn:
            conn.execute('UPDATE reminders SET status = ? WHERE id = ?', ('sent', reminder_id))

    def _row_to_reminder(self, row) -> Reminder:
        return Reminder(
            id=row[0],
            user_id=row[1],
            chat_id=row[2],
            text=row[3],
            run_at_utc=datetime.fromisoformat(row[4]).replace(tzinfo=ZoneInfo('UTC')),
            status=row[5],
            created_at_utc=datetime.fromisoformat(row[6]).replace(tzinfo=ZoneInfo('UTC'))
        )