"""Scheduled recordings, saved to ~/.config/capturedvr/schedules.json."""

import json
import os
import uuid
from dataclasses import asdict, dataclass, field, fields
from datetime import datetime, timedelta

from .settings import CONFIG_DIR

SCHEDULES_PATH = os.path.join(CONFIG_DIR, "schedules.json")

ONCE, DAILY, WEEKDAYS, WEEKLY = 0, 1, 2, 3
DAY_NAMES = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]   # index = days[] value


def _dow(d: datetime) -> int:
    """0 = Sunday ... 6 = Saturday (Python's weekday() is 0 = Monday)."""
    return (d.weekday() + 1) % 7


@dataclass
class ScheduleItem:
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    name: str = "Recording"
    start: str = ""                  # ISO date-time. Once: exact start. Repeating: first day + time of day.
    duration_minutes: int = 60
    repeat: int = ONCE
    days: list = field(default_factory=list)   # Weekly: 0 = Sun ... 6 = Sat
    roku_app_id: str = ""
    roku_app_name: str = ""
    key_sequence: str = ""
    enabled: bool = True
    last_run_start: str = ""

    def __post_init__(self):
        if not self.start:
            self.start = datetime.now().replace(minute=0, second=0, microsecond=0).isoformat()

    @property
    def start_dt(self) -> datetime:
        return datetime.fromisoformat(self.start)

    def runs_on(self, d: datetime) -> bool:
        dow = _dow(d)
        if self.repeat == DAILY:
            return True
        if self.repeat == WEEKDAYS:
            return 1 <= dow <= 5
        if self.repeat == WEEKLY:
            return dow in self.days
        return False

    def _already_ran(self, occ: datetime) -> bool:
        if not self.last_run_start:
            return False
        return abs((occ - datetime.fromisoformat(self.last_run_start)).total_seconds()) < 1

    def current_or_next(self, now: datetime):
        """Start of the occurrence in progress or coming next (not yet run), or None."""
        if not self.enabled or self.duration_minutes <= 0:
            return None
        dur = timedelta(minutes=self.duration_minutes)
        start = self.start_dt
        if self.repeat == ONCE:
            if start + dur <= now or self._already_ran(start):
                return None
            return start
        tod = timedelta(hours=start.hour, minutes=start.minute)
        for d in range(-1, 9):
            day = (now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=d))
            if day.date() < start.date() or not self.runs_on(day):
                continue
            s = day + tod
            if s + dur <= now or self._already_ran(s):
                continue
            return s
        return None

    def repeat_text(self) -> str:
        if self.repeat == DAILY:
            return "Daily"
        if self.repeat == WEEKDAYS:
            return "Mon-Fri"
        if self.repeat == WEEKLY:
            return " ".join(DAY_NAMES[d] for d in sorted(self.days))
        return "Once"


def load():
    try:
        with open(SCHEDULES_PATH, encoding="utf-8") as f:
            data = json.load(f)
        known = {f.name for f in fields(ScheduleItem)}
        return [ScheduleItem(**{k: v for k, v in d.items() if k in known}) for d in data]
    except Exception:
        return []


def save(items):
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(SCHEDULES_PATH, "w", encoding="utf-8") as f:
            json.dump([asdict(i) for i in items], f, indent=2)
    except Exception:
        pass
