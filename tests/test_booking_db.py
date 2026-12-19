from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from app import booking


def test_service_duration_defaults_are_initialized():
    booking.init_booking_db()
    services = {item["code"]: item for item in booking.list_services()}
    expected = {
        "keratin": 210,
        "botox": 210,
        "cold_restoration": 90,
        "total_reconstruction": 240,
        "spa": 90,
        "consultation": 60,
        "trimming": 30,
    }
    for code, minutes in expected.items():
        assert services[code]["duration_minutes"] == minutes


def test_slot_duration_and_overlap_protection():
    booking.init_booking_db()
    tomorrow = datetime.now(ZoneInfo("Europe/Moscow")).date() + timedelta(days=1)
    start = datetime.combine(tomorrow, datetime.min.time(), tzinfo=ZoneInfo("Europe/Moscow")).replace(hour=10)
    created = booking.create_booking_slot(start, duration_minutes=210)

    assert created["duration_minutes"] == 210
    assert created["duration_hours"] == 4

    available = booking.get_available_slots(tomorrow)
    assert any(slot["id"] == created["id"] and slot["duration_minutes"] == 210 for slot in available)

    with pytest.raises(ValueError, match="пересекается"):
        booking.create_booking_slot(start + timedelta(hours=2), duration_minutes=60)
