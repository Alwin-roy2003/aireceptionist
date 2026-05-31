"""Business-hours logic: is the clinic open right now (in its own timezone)?"""
from datetime import datetime, time
from zoneinfo import ZoneInfo

_DAY_KEYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def is_clinic_open(clinic, now: datetime | None = None) -> bool:
    tz = ZoneInfo(clinic.timezone or "Europe/Berlin")
    if now is None:
        now = datetime.now(tz)
    elif now.tzinfo is None:
        now = now.replace(tzinfo=tz)
    else:
        now = now.astimezone(tz)

    hours = clinic.business_hours or {}
    day = hours.get(_DAY_KEYS[now.weekday()])
    if not day:
        return False
    try:
        open_t = time.fromisoformat(day["open"])
        close_t = time.fromisoformat(day["close"])
    except (KeyError, ValueError):
        return False
    return open_t <= now.time() < close_t


def should_alert_doctor(clinic, now: datetime | None = None) -> bool:
    return not is_clinic_open(clinic, now)