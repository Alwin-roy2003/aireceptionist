"""Tests for the business-hours logic."""

import os
from datetime import datetime
from zoneinfo import ZoneInfo

os.environ.setdefault("DATABASE_URL", "postgresql://u:p@localhost:5432/db")
os.environ.setdefault("SECRET_KEY", "test-secret")

import pytest  # noqa: E402
from app.utils.business_hours import is_clinic_open, should_alert_doctor  # noqa: E402


class FakeClinic:
    timezone = "Europe/Berlin"
    business_hours = {
        "mon": {"open": "09:00", "close": "18:00"},
        "tue": {"open": "09:00", "close": "18:00"},
        "wed": {"open": "09:00", "close": "13:00"},
        "thu": {"open": "09:00", "close": "18:00"},
        "fri": {"open": "09:00", "close": "16:00"},
        "sat": None,
        "sun": None,
    }


TZ = ZoneInfo("Europe/Berlin")


@pytest.mark.parametrize(
    "when, expected_open",
    [
        (datetime(2026, 5, 25, 10, 0, tzinfo=TZ), True),
        (datetime(2026, 5, 25, 8, 59, tzinfo=TZ), False),
        (datetime(2026, 5, 25, 18, 0, tzinfo=TZ), False),
        (datetime(2026, 5, 25, 19, 0, tzinfo=TZ), False),
        (datetime(2026, 5, 27, 11, 0, tzinfo=TZ), True),
        (datetime(2026, 5, 27, 14, 0, tzinfo=TZ), False),
        (datetime(2026, 5, 30, 11, 0, tzinfo=TZ), False),
        (datetime(2026, 5, 31, 11, 0, tzinfo=TZ), False),
    ],
)
def test_is_clinic_open(when, expected_open):
    assert is_clinic_open(FakeClinic(), when) is expected_open


@pytest.mark.parametrize(
    "when, expected_alert",
    [
        (datetime(2026, 5, 25, 10, 0, tzinfo=TZ), False),
        (datetime(2026, 5, 25, 22, 0, tzinfo=TZ), True),
        (datetime(2026, 5, 31, 11, 0, tzinfo=TZ), True),
    ],
)
def test_should_alert_doctor(when, expected_alert):
    assert should_alert_doctor(FakeClinic(), when) is expected_alert


def test_missing_day_treated_as_closed():
    class NoHours:
        timezone = "Europe/Berlin"
        business_hours = {"mon": {"open": "09:00", "close": "17:00"}}

    sunday = datetime(2026, 5, 31, 12, 0, tzinfo=TZ)
    assert is_clinic_open(NoHours(), sunday) is False


def test_malformed_hours_treated_as_closed():
    class BadHours:
        timezone = "Europe/Berlin"
        business_hours = {"mon": {"open": "oops"}}

    monday = datetime(2026, 5, 25, 12, 0, tzinfo=TZ)
    assert is_clinic_open(BadHours(), monday) is False
