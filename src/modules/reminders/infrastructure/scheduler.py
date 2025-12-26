from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.date import DateTrigger

class ReminderScheduler:
    def __init__(self, scheduler: AsyncIOScheduler):
        self.scheduler = scheduler

    def schedule_reminder(self, reminder_id: int, run_at: datetime, func, *args):
        job_id = f'reminder:{reminder_id}'
        self.scheduler.add_job(
            func,
            trigger=DateTrigger(run_date=run_at),
            id=job_id,
            args=args,
            replace_existing=True
        )

    def unschedule_reminder(self, reminder_id: int):
        job_id = f'reminder:{reminder_id}'
        if self.scheduler.get_job(job_id):
            self.scheduler.remove_job(job_id)