import re
from datetime import datetime, time, date, timedelta
from zoneinfo import ZoneInfo
from src.shared.config import Config

TIMEZONE = ZoneInfo(Config.TIMEZONE)

def parse_remind_command(args: str) -> tuple[datetime, str] | None:
    """
    Parse /remind command args.
    Returns (run_at_utc, text) or None if invalid.
    """
    match = re.match(r'^(\d{1,2}:\d{2})\s+(.+)$', args)
    if match:
        time_str, text = match.groups()
        try:
            h, m = map(int, time_str.split(':'))
            if not (0 <= h <= 23 and 0 <= m <= 59):
                return None
            now = datetime.now(TIMEZONE)
            run_at = now.replace(hour=h, minute=m, second=0, microsecond=0)
            if run_at <= now:
                run_at += timedelta(days=1)
            return run_at.astimezone(ZoneInfo('UTC')), text
        except ValueError:
            return None

    match = re.match(r'^(\d{4}-\d{2}-\d{2})\s+(\d{1,2}:\d{2})\s+(.+)$', args)
    if match:
        date_str, time_str, text = match.groups()
        try:
            y, mo, d = map(int, date_str.split('-'))
            h, m = map(int, time_str.split(':'))
            if not (0 <= h <= 23 and 0 <= m <= 59):
                return None
            run_at = datetime(y, mo, d, h, m, tzinfo=TIMEZONE)
            return run_at.astimezone(ZoneInfo('UTC')), text
        except ValueError:
            return None

    return None