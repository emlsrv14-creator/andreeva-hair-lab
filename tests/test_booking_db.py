from datetime import datetime, timedelta, timezone
from uuid import uuid4
from zoneinfo import ZoneInfo

import psycopg
import pytest
from psycopg.rows import dict_row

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


def test_legacy_schema_migration_preserves_existing_booking(monkeypatch):
    schema = "migration_" + uuid4().hex[:12]
    database_url = booking.DATABASE_URL
    if not database_url:
        pytest.fail("DATABASE_URL is required for migration integration test")

    with psycopg.connect(database_url, row_factory=dict_row) as admin:
        admin.execute(f'CREATE SCHEMA "{schema}"')

    def legacy_connection():
        return psycopg.connect(
            database_url,
            row_factory=dict_row,
            options=f"-c search_path={schema}",
        )

    monkeypatch.setattr(booking, "get_connection", legacy_connection)
    slot_start = datetime.now(timezone.utc) + timedelta(days=3)
    with legacy_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE service_catalog (
                    id SERIAL PRIMARY KEY,
                    code TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    pricing_type TEXT NOT NULL DEFAULT 'fixed',
                    pricing JSONB NOT NULL DEFAULT '{}'::jsonb,
                    sort_order INTEGER NOT NULL DEFAULT 0,
                    is_active BOOLEAN NOT NULL DEFAULT TRUE,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            cur.execute("""
                CREATE TABLE booking_slots (
                    id SERIAL PRIMARY KEY,
                    starts_at TIMESTAMPTZ NOT NULL,
                    duration_hours INTEGER NOT NULL DEFAULT 3,
                    status TEXT NOT NULL DEFAULT 'available',
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            cur.execute("""
                CREATE TABLE appointments (
                    id SERIAL PRIMARY KEY,
                    telegram_id BIGINT NOT NULL,
                    client_name TEXT,
                    username TEXT,
                    slot_id INTEGER NOT NULL REFERENCES booking_slots(id),
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    estimated_min INTEGER,
                    estimated_max INTEGER,
                    needs_consultation BOOLEAN NOT NULL DEFAULT FALSE,
                    actual_amount INTEGER NOT NULL DEFAULT 0,
                    discount_amount INTEGER NOT NULL DEFAULT 0,
                    notes TEXT
                )
            """)
            cur.execute("""
                CREATE TABLE appointment_services (
                    id SERIAL PRIMARY KEY,
                    appointment_id INTEGER NOT NULL REFERENCES appointments(id) ON DELETE CASCADE,
                    service_code TEXT NOT NULL,
                    service_name TEXT NOT NULL,
                    hair_length INTEGER,
                    hair_thickness INTEGER,
                    price_min INTEGER,
                    price_max INTEGER
                )
            """)
            cur.execute("""
                CREATE TABLE bonus_transactions (
                    id SERIAL PRIMARY KEY,
                    telegram_id BIGINT NOT NULL,
                    amount INTEGER NOT NULL,
                    transaction_type TEXT NOT NULL,
                    description TEXT,
                    appointment_id INTEGER,
                    expires_at TIMESTAMPTZ,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            cur.execute(
                "INSERT INTO service_catalog (code, name, pricing_type) VALUES ('keratin', 'Кератин', 'fixed')"
            )
            cur.execute(
                "INSERT INTO booking_slots (starts_at, duration_hours) VALUES (%s, 3) RETURNING id",
                (slot_start,),
            )
            slot_id = cur.fetchone()["id"]
            cur.execute(
                "INSERT INTO appointments (telegram_id, slot_id, status) VALUES (123456789, %s, 'confirmed') RETURNING id",
                (slot_id,),
            )
            appointment_id = cur.fetchone()["id"]

    try:
        booking.init_booking_db()
        with legacy_connection() as conn:
            slot = conn.execute(
                "SELECT duration_minutes, ends_at FROM booking_slots WHERE id=%s", (slot_id,)
            ).fetchone()
            appointment = conn.execute(
                "SELECT duration_minutes, status FROM appointments WHERE id=%s", (appointment_id,)
            ).fetchone()
            service = conn.execute(
                "SELECT duration_minutes FROM service_catalog WHERE code='keratin'"
            ).fetchone()

        assert slot["duration_minutes"] == 180
        assert slot["ends_at"] == slot_start + timedelta(hours=3)
        assert appointment["duration_minutes"] == 180
        assert appointment["status"] == "confirmed"
        assert service["duration_minutes"] == 210
    finally:
        with psycopg.connect(database_url) as admin:
            admin.execute(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE')


def test_admin_duration_change_updates_occupied_time_and_blocks_conflicts():
    booking.init_booking_db()
    tomorrow = datetime.now(ZoneInfo("Europe/Moscow")).date() + timedelta(days=2 + int(uuid4().hex[:4], 16) % 300)
    day = datetime.combine(tomorrow, datetime.min.time(), tzinfo=ZoneInfo("Europe/Moscow"))
    first_start = day.replace(hour=10)
    second_start = day.replace(hour=13)

    first_slot = booking.create_booking_slot(first_start, duration_minutes=180)
    booking.create_booking_slot(second_start, duration_minutes=60)
    appointment = booking.create_admin_appointment(
        telegram_id=987654321,
        client_name="Test Client",
        username="test_client",
        slot_id=first_slot["id"],
        services=[{"service_code": "trimming"}],
        status="confirmed",
    )

    with pytest.raises(ValueError, match="пересекается"):
        booking.update_appointment_duration(appointment["appointment_id"], 210)

    changed = booking.update_appointment_duration(appointment["appointment_id"], 150)
    assert changed["success"] is True
    assert changed["duration_minutes"] == 150
    assert datetime.fromisoformat(changed["ends_at"]) == first_start + timedelta(minutes=150)

    calendar = booking.get_admin_calendar(tomorrow.year, tomorrow.month)
    event = next(item for item in calendar["events"] if item.get("appointment_id") == appointment["appointment_id"])
    assert event["duration_minutes"] == 150


def test_client_booking_checks_combined_service_duration_and_reserves_slot():
    booking.init_booking_db()
    day_offset = 400 + int(uuid4().hex[:4], 16) % 300
    booking_day = datetime.now(ZoneInfo("Europe/Moscow")).date() + timedelta(days=day_offset)
    day = datetime.combine(booking_day, datetime.min.time(), tzinfo=ZoneInfo("Europe/Moscow"))
    too_short = booking.create_booking_slot(day.replace(hour=9), duration_minutes=60)
    valid = booking.create_booking_slot(day.replace(hour=12), duration_minutes=120)
    selected_services = [
        {"service_code": "trimming"},
        {"service_code": "consultation"},
    ]

    with pytest.raises(ValueError, match="занимают 90 минут"):
        booking.create_appointment(222333444, "Test Client", "test_client", too_short["id"], selected_services)

    appointment = booking.create_appointment(
        222333444, "Test Client", "test_client", valid["id"], selected_services
    )
    assert appointment["duration_minutes"] == 90
    assert appointment["status"] == "pending"

    saved = booking.get_appointment(appointment["appointment_id"])
    assert saved["duration_minutes"] == 90
    assert len(saved["services"]) == 2

    with pytest.raises(ValueError, match="уже занято"):
        booking.create_appointment(
            555666777, "Second Client", "second_client", valid["id"],
            [{"service_code": "trimming"}],
        )



def test_rejected_and_cancelled_bookings_release_their_time_slots():
    booking.init_booking_db()
    day_offset = 950 + int(uuid4().hex[:4], 16) % 250
    booking_day = datetime.now(ZoneInfo("Europe/Moscow")).date() + timedelta(days=day_offset)
    day = datetime.combine(
        booking_day, datetime.min.time(), tzinfo=ZoneInfo("Europe/Moscow")
    )

    rejected_slot = booking.create_booking_slot(
        day.replace(hour=9), duration_minutes=90
    )
    rejected_booking = booking.create_appointment(
        333444555, "Reject Test", "reject_test",
        rejected_slot["id"], [{"service_code": "trimming"}],
    )
    assert rejected_slot["id"] not in {
        slot["id"] for slot in booking.get_available_slots(booking_day)
    }

    booking.update_appointment_status(
        rejected_booking["appointment_id"], "rejected"
    )
    available_after_rejection = {
        slot["id"] for slot in booking.get_available_slots(booking_day)
    }
    assert rejected_slot["id"] in available_after_rejection

    cancelled_slot = booking.create_booking_slot(
        day.replace(hour=12), duration_minutes=90
    )
    cancelled_booking = booking.create_appointment(
        444555666, "Cancel Test", "cancel_test",
        cancelled_slot["id"], [{"service_code": "trimming"}],
    )
    booking.update_appointment_status(
        cancelled_booking["appointment_id"], "confirmed"
    )
    booking.update_appointment_status(
        cancelled_booking["appointment_id"], "cancelled"
    )

    available_after_cancellation = {
        slot["id"] for slot in booking.get_available_slots(booking_day)
    }
    assert cancelled_slot["id"] in available_after_cancellation


def test_confirmation_keeps_slot_reserved_and_rejects_invalid_transitions():
    booking.init_booking_db()
    day_offset = 1500 + int(uuid4().hex[:4], 16) % 300
    booking_day = datetime.now(ZoneInfo("Europe/Moscow")).date() + timedelta(days=day_offset)
    start = datetime.combine(
        booking_day, datetime.min.time(), tzinfo=ZoneInfo("Europe/Moscow")
    ).replace(hour=11)
    slot = booking.create_booking_slot(start, duration_minutes=90)
    appointment = booking.create_appointment(
        555666777, "Confirm Test", "confirm_test",
        slot["id"], [{"service_code": "trimming"}],
    )

    booking.update_appointment_status(appointment["appointment_id"], "confirmed")
    assert slot["id"] not in {
        item["id"] for item in booking.get_available_slots(booking_day)
    }

    with pytest.raises(ValueError, match="Нельзя изменить этот статус"):
        booking.update_appointment_status(appointment["appointment_id"], "rejected")

    with pytest.raises(ValueError, match="Нельзя изменить этот статус"):
        booking.update_appointment_status(appointment["appointment_id"], "confirmed")

    booking.update_appointment_status(appointment["appointment_id"], "attended")
    assert slot["id"] not in {
        item["id"] for item in booking.get_available_slots(booking_day)
    }


def test_actual_payment_awards_25_coins_per_full_500_once():
    booking.init_booking_db()
    day_offset = 800 + int(uuid4().hex[:4], 16) % 300
    booking_day = datetime.now(ZoneInfo("Europe/Moscow")).date() + timedelta(days=day_offset)
    start = datetime.combine(
        booking_day, datetime.min.time(), tzinfo=ZoneInfo("Europe/Moscow")
    ).replace(hour=10)
    slot = booking.create_booking_slot(start, duration_minutes=60)
    appointment = booking.create_admin_appointment(
        telegram_id=777888999,
        client_name="Bonus Test",
        username="bonus_test",
        slot_id=slot["id"],
        services=[{"service_code": "trimming"}],
        status="confirmed",
    )
    booking.update_appointment_status(appointment["appointment_id"], "attended")

    paid = booking.update_appointment_payment(
        appointment["appointment_id"], actual_amount=1499, discount_amount=300
    )
    assert paid["bonuses_earned"] == 50
    assert paid["bonus_balance"] == 50

    repeated = booking.update_appointment_payment(
        appointment["appointment_id"], actual_amount=1499, discount_amount=300
    )
    assert repeated["bonuses_earned"] == 50
    assert repeated["bonus_balance"] == 50

    with pytest.raises(ValueError, match="Оплата уже зафиксирована"):
        booking.update_appointment_payment(
            appointment["appointment_id"], actual_amount=1999, discount_amount=300
        )

    assert booking.get_bonus_balance(777888999) == 50
    client_history = booking.get_client_history(777888999)
    assert len(client_history["appointments"]) == 1
    assert client_history["appointments"][0]["status"] == "attended"
    assert client_history["appointments"][0]["actual_amount"] == 1499
    assert client_history["appointments"][0]["discount_amount"] == 300
    assert client_history["appointments"][0]["earned_coins"] == 50
    assert client_history["summary"]["visits_count"] == 1
    assert client_history["summary"]["total_paid"] == 1499
    assert client_history["summary"]["total_discount"] == 300
    assert client_history["summary"]["total_earned_coins"] == 50
    visit_coin_history = booking.get_bonus_history(777888999)
    assert any(item["source_type"] == "visit" for item in visit_coin_history)



@pytest.mark.parametrize(
    ("actual_amount", "expected_coins"),
    [(0, 0), (499, 0), (500, 25), (999, 25), (1000, 50), (1499, 50)],
)
def test_visit_coin_thresholds_use_actual_payment(actual_amount, expected_coins):
    assert booking.calculate_earned_bonuses(actual_amount) == expected_coins



@pytest.mark.parametrize("actual_amount", [0, 499])
def test_zero_and_below_threshold_payment_do_not_award_coins_or_repeat(actual_amount):
    booking.init_booking_db()
    day_offset = 1200 + int(uuid4().hex[:4], 16) % 300
    booking_day = datetime.now(ZoneInfo("Europe/Moscow")).date() + timedelta(days=day_offset)
    start = datetime.combine(
        booking_day, datetime.min.time(), tzinfo=ZoneInfo("Europe/Moscow")
    ).replace(hour=11)
    slot = booking.create_booking_slot(start, duration_minutes=60)
    appointment = booking.create_admin_appointment(
        telegram_id=777889000 + actual_amount,
        client_name="Threshold Test",
        username="threshold_test",
        slot_id=slot["id"],
        services=[{"service_code": "trimming"}],
        status="confirmed",
    )
    with pytest.raises(ValueError, match="Начислить коины можно только после отметки"):
        booking.update_appointment_payment(
            appointment["appointment_id"], actual_amount=actual_amount
        )

    booking.update_appointment_status(appointment["appointment_id"], "attended")
    first = booking.update_appointment_payment(
        appointment["appointment_id"], actual_amount=actual_amount
    )
    second = booking.update_appointment_payment(
        appointment["appointment_id"], actual_amount=actual_amount
    )
    assert first["bonuses_earned"] == 0
    assert second["bonuses_earned"] == 0
    assert booking.get_bonus_balance(777889000 + actual_amount) == 0


@pytest.mark.parametrize(
    ("prize", "expected"),
    [
        ("Купон на 500 ₽", 500),
        ("Купон на 1 000 ₽", 1000),
        ("Купон на 2 500₽", 2500),
        ("Холодный уход", 0),
        ("Скидка 20%", 0),
        ("", 0),
    ],
)
def test_monetary_wheel_coupon_converts_face_value_to_coins(prize, expected):
    assert booking.monetary_coupon_coins(prize) == expected


def test_admin_manual_coin_credit_and_debit_are_recorded():
    booking.init_booking_db()
    telegram_id = 800000000 + int(uuid4().hex[:7], 16)

    credited = booking.adjust_client_bonuses(
        telegram_id, 100, 'credit', 'Тестовое начисление'
    )
    assert credited['balance'] == 100
    assert booking.get_bonus_balance(telegram_id) == 100

    debited = booking.adjust_client_bonuses(
        telegram_id, 40, 'debit', 'Тестовое списание'
    )
    assert debited['balance'] == 60
    assert booking.get_bonus_balance(telegram_id) == 60
    client_history = booking.get_client_history(telegram_id)
    assert client_history["summary"]["total_earned_coins"] == 0

    history = booking.get_bonus_history(telegram_id)
    assert len(history) == 2
    assert history[0]['transaction_type'] == 'redeem'
    assert history[1]['transaction_type'] == 'earn'
    assert history[1]['source_type'] == 'manual'

    with booking.get_connection() as conn:
        conn.execute("""
            INSERT INTO bonus_transactions (
                telegram_id, amount, transaction_type, description,
                expires_at
            )
            VALUES (%s, 500, 'earn', %s, NOW() + INTERVAL '6 months')
        """, (telegram_id, 'Денежный купон с колеса: Купон на 500 ₽'))
    client_history = booking.get_client_history(telegram_id)
    assert client_history["summary"]["wheel_coupon_coins"] == 500
    bonus_history = booking.get_bonus_history(telegram_id)
    wheel_credit = next(item for item in bonus_history if item["source_type"] == "wheel_coupon")
    assert wheel_credit["amount"] == 500

    with pytest.raises(ValueError, match='Недостаточно коинов'):
        booking.adjust_client_bonuses(
            telegram_id, 561, 'debit', 'Списание сверх баланса'
        )
    assert booking.get_bonus_balance(telegram_id) == 560


def test_admin_client_search_finds_wheel_participant_by_username():
    booking.init_booking_db()
    telegram_id = 900000000 + int(uuid4().hex[:7], 16)
    with booking.get_connection() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS participants (
                id BIGSERIAL PRIMARY KEY,
                telegram_id BIGINT UNIQUE,
                name TEXT,
                username TEXT,
                phone TEXT,
                prize TEXT,
                code TEXT,
                created_at TIMESTAMPTZ DEFAULT NOW(),
                coupon_used BOOLEAN DEFAULT FALSE,
                consent_at TIMESTAMPTZ
            )
        ''')
        conn.execute('''
            INSERT INTO participants (telegram_id, name, username, prize)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (telegram_id) DO NOTHING
        ''', (telegram_id, 'Wheel Search Test', 'wheel_search_test', 'Приз'))

    results = booking.search_clients('@wheel_search_test')
    assert any(int(item['telegram_id']) == telegram_id for item in results)
    participant = next(item for item in results if int(item['telegram_id']) == telegram_id)
    assert participant['client_name'] == 'Wheel Search Test'
    assert participant['appointments_count'] == 0
    assert participant['wheel_only'] is True


def test_booking_availability_filters_by_selected_services_duration():
    booking.init_booking_db()
    day_offset = 1300 + int(uuid4().hex[:4], 16) % 300
    booking_day = datetime.now(ZoneInfo('Europe/Moscow')).date() + timedelta(days=day_offset)
    start = datetime.combine(booking_day, datetime.min.time(), tzinfo=ZoneInfo('Europe/Moscow'))
    short_slot = booking.create_booking_slot(start.replace(hour=9), duration_minutes=60)
    long_slot = booking.create_booking_slot(start.replace(hour=12), duration_minutes=210)

    all_slots = booking.get_available_slots(booking_day)
    assert {slot['id'] for slot in all_slots} >= {short_slot['id'], long_slot['id']}

    filtered_slots = booking.get_available_slots(booking_day, min_duration_minutes=90)
    filtered_ids = {slot['id'] for slot in filtered_slots}
    assert short_slot['id'] not in filtered_ids
    assert long_slot['id'] in filtered_ids

    dates = booking.get_available_dates(booking_day, booking_day, min_duration_minutes=90)
    assert booking_day.isoformat() in dates

def test_full_client_booking_to_attended_payment_lifecycle():
    booking.init_booking_db()
    day_offset = 1700 + int(uuid4().hex[:4], 16) % 300
    booking_day = datetime.now(ZoneInfo("Europe/Moscow")).date() + timedelta(days=day_offset)
    day = datetime.combine(
        booking_day, datetime.min.time(), tzinfo=ZoneInfo("Europe/Moscow")
    )
    slot = booking.create_booking_slot(
        day.replace(hour=10), duration_minutes=120
    )
    services = [
        {"service_code": "trimming"},
        {"service_code": "consultation"},
    ]

    assert booking_day.isoformat() in booking.get_available_dates(
        booking_day, booking_day, min_duration_minutes=90
    )
    assert slot["id"] in {
        item["id"] for item in booking.get_available_slots(
            booking_day, min_duration_minutes=90
        )
    }

    created = booking.create_appointment(
        888999111, "Lifecycle Client", "lifecycle_client",
        slot["id"], services,
    )
    assert created["status"] == "pending"
    assert created["duration_minutes"] == 90
    assert slot["id"] not in {
        item["id"] for item in booking.get_available_slots(booking_day)
    }

    booking.update_appointment_status(created["appointment_id"], "confirmed")
    booking.update_appointment_status(created["appointment_id"], "attended")
    payment = booking.update_appointment_payment(
        created["appointment_id"], actual_amount=2499, discount_amount=300
    )

    assert payment["bonuses_earned"] == 100
    assert payment["bonus_balance"] == 100
    history = booking.get_client_history(888999111)
    assert history["summary"]["visits_count"] == 1
    assert history["summary"]["total_paid"] == 2499
    assert history["summary"]["total_discount"] == 300
    assert history["appointments"][0]["status"] == "attended"
    assert history["appointments"][0]["earned_coins"] == 100
    assert booking.get_bonus_balance(888999111) == 100

def test_booking_stats_separate_actual_paid_discounts_and_visit_coins():
    booking.init_booking_db()
    day_offset = 5000 + int(uuid4().hex[:4], 16) % 500
    booking_day = datetime.now(ZoneInfo("Europe/Moscow")).date() + timedelta(days=day_offset)
    start = datetime.combine(
        booking_day, datetime.min.time(), tzinfo=ZoneInfo("Europe/Moscow")
    ).replace(hour=12)
    slot = booking.create_booking_slot(start, duration_minutes=90)
    appointment = booking.create_admin_appointment(
        telegram_id=990001234,
        client_name="Stats Test",
        username="stats_test",
        slot_id=slot["id"],
        services=[{"service_code": "trimming"}],
        status="confirmed",
    )
    booking.update_appointment_status(appointment["appointment_id"], "attended")
    booking.update_appointment_payment(
        appointment["appointment_id"], actual_amount=1499, discount_amount=300
    )

    stats = booking.get_booking_stats(booking_day.year, booking_day.month)
    assert stats["attended"] == 1
    assert stats["revenue"] == 1499
    assert stats["discounts"] == 300
    assert stats["coins_earned"] == 50

def test_reschedule_request_validates_slot_duration_at_request_and_approval():
    booking.init_booking_db()
    day_offset = 2100 + int(uuid4().hex[:4], 16) % 500
    booking_day = datetime.now(ZoneInfo("Europe/Moscow")).date() + timedelta(days=day_offset)
    day = datetime.combine(
        booking_day, datetime.min.time(), tzinfo=ZoneInfo("Europe/Moscow")
    )

    original_slot = booking.create_booking_slot(
        day.replace(hour=9), duration_minutes=120
    )
    too_short_slot = booking.create_booking_slot(
        day.replace(hour=12), duration_minutes=60
    )
    target_slot = booking.create_booking_slot(
        day.replace(hour=15), duration_minutes=120
    )
    appointment = booking.create_admin_appointment(
        telegram_id=777888999,
        client_name="Reschedule Test",
        username="reschedule_test",
        slot_id=original_slot["id"],
        services=[
            {"service_code": "trimming"},
            {"service_code": "consultation"},
        ],
        status="confirmed",
    )

    with pytest.raises(ValueError, match="не подходит по длительности"):
        booking.create_appointment_request(
            appointment["appointment_id"],
            777888999,
            "reschedule",
            too_short_slot["starts_at"],
        )

    request = booking.create_appointment_request(
        appointment["appointment_id"],
        777888999,
        "reschedule",
        target_slot["starts_at"],
    )

    # Simulate another admin edit or stale availability between request and approval.
    with booking.get_connection() as conn:
        conn.execute(
            "UPDATE booking_slots SET duration_minutes=60, ends_at=starts_at + INTERVAL '60 minutes' WHERE id=%s",
            (target_slot["id"],),
        )

    with pytest.raises(ValueError, match="не подходит по длительности"):
        booking.decide_appointment_request(request["request_id"], True)

    saved = booking.get_appointment(appointment["appointment_id"])
    assert saved["slot_id"] == original_slot["id"]
    assert saved["status"] == "confirmed"

@pytest.mark.parametrize(
    ("length", "thickness", "expected_min", "expected_max", "needs_consultation"),
    [
        (35, 8, 3000, 3500, False),
        (36, 9, 4000, 4500, False),
        (55, 10, 4500, 5500, False),
        (75, 12, 7500, 8500, False),
        (76, 8, None, None, True),
        (35, 13, 2500, 3000, True),
        (None, 8, None, None, True),
        (35, None, 2500, 3000, True),
    ],
)
def test_hair_price_calculation_respects_length_and_thickness_boundaries(
    monkeypatch, length, thickness, expected_min, expected_max, needs_consultation
):
    service = {
        "code": "keratin",
        "pricing_type": "hair",
        "pricing": {
            "length_tiers": [
                {"max": 35, "min_price": 2500, "max_price": 3000},
                {"max": 45, "min_price": 3000, "max_price": 3500},
                {"max": 55, "min_price": 3500, "max_price": 4500},
                {"max": 65, "min_price": 4500, "max_price": 5500},
                {"max": 75, "min_price": 5500, "max_price": 6500},
            ],
            "thickness_surcharges": [
                {"max": 8, "amount": 500},
                {"max": 10, "amount": 1000},
                {"max": 11, "amount": 1500},
                {"max": 12, "amount": 2000},
            ],
        },
    }
    monkeypatch.setattr(booking, "get_service", lambda code, active_only=False: service)
    result = booking.calculate_service_price("keratin", length, thickness)
    assert result == {
        "min": expected_min,
        "max": expected_max,
        "needs_consultation": needs_consultation,
    }


def test_fixed_service_price_does_not_depend_on_hair_measurements(monkeypatch):
    service = {
        "code": "spa",
        "pricing_type": "fixed",
        "pricing": {"min_price": 1500, "max_price": 3000},
    }
    monkeypatch.setattr(booking, "get_service", lambda code, active_only=False: service)
    assert booking.calculate_service_price("spa", 80, 13) == {
        "min": 1500,
        "max": 3000,
        "needs_consultation": False,
    }

