import os
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import psycopg
from psycopg.rows import dict_row


DATABASE_URL = os.getenv("DATABASE_URL")
TIMEZONE = ZoneInfo("Europe/Moscow")

WORK_START = 8
WORK_END = 20
PENDING_MINUTES = 30

BONUS_PER_100_RUB = 10
BONUS_RUB_VALUE = 0.1
BONUS_EXPIRY_MONTHS = 6

SERVICES = {
    "keratin": "Кератин",
    "botox": "Ботокс",
    "cold_restoration": "Холодное восстановление",
    "spa": "SPA-уход",
    "consultation": "Консультация",
    "trimming": "Подравнивание кончиков",
}

SERVICE_ALIASES = {
    "keratin": "keratin",
    "botox": "botox",
    "cold": "cold_restoration",
    "cold_restoration": "cold_restoration",
    "spa": "spa",
    "consultation": "consultation",
    "trim": "trimming",
    "trimming": "trimming",
}

THICKNESS_SURCHARGES = [
    (8, 500),
    (10, 1000),
    (11, 1500),
    (12, 2000),
]


def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL не задана")
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_booking_db():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS booking_slots (
                    id SERIAL PRIMARY KEY,
                    starts_at TIMESTAMPTZ NOT NULL,
                    duration_hours INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'available',
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS appointments (
                    id SERIAL PRIMARY KEY,
                    telegram_id BIGINT NOT NULL,
                    client_name TEXT,
                    username TEXT,
                    slot_id INTEGER NOT NULL REFERENCES booking_slots(id),
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    expires_at TIMESTAMPTZ,
                    estimated_min INTEGER,
                    estimated_max INTEGER,
                    needs_consultation BOOLEAN NOT NULL DEFAULT FALSE,
                    actual_amount INTEGER NOT NULL DEFAULT 0,
                    discount_amount INTEGER NOT NULL DEFAULT 0,
                    notes TEXT
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS appointment_services (
                    id SERIAL PRIMARY KEY,
                    appointment_id INTEGER NOT NULL
                        REFERENCES appointments(id) ON DELETE CASCADE,
                    service_code TEXT NOT NULL,
                    service_name TEXT NOT NULL,
                    hair_length INTEGER,
                    hair_thickness INTEGER,
                    price_min INTEGER,
                    price_max INTEGER,
                    needs_consultation BOOLEAN NOT NULL DEFAULT FALSE
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS bonus_transactions (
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
            cur.execute("""
                CREATE TABLE IF NOT EXISTS marketing_consents (
                    id SERIAL PRIMARY KEY,
                    telegram_id BIGINT NOT NULL UNIQUE,
                    consent BOOLEAN NOT NULL DEFAULT FALSE,
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            cur.execute("""
                ALTER TABLE booking_slots
                ADD COLUMN IF NOT EXISTS status TEXT NOT NULL DEFAULT 'available'
            """)
            for column_sql in (
                "ADD COLUMN IF NOT EXISTS expires_at TIMESTAMPTZ",
                "ADD COLUMN IF NOT EXISTS estimated_min INTEGER",
                "ADD COLUMN IF NOT EXISTS estimated_max INTEGER",
                "ADD COLUMN IF NOT EXISTS needs_consultation BOOLEAN NOT NULL DEFAULT FALSE",
                "ADD COLUMN IF NOT EXISTS actual_amount INTEGER NOT NULL DEFAULT 0",
                "ADD COLUMN IF NOT EXISTS discount_amount INTEGER NOT NULL DEFAULT 0",
                "ADD COLUMN IF NOT EXISTS notes TEXT",
            ):
                cur.execute(f"ALTER TABLE appointments {column_sql}")


def normalize_service_code(code):
    return SERVICE_ALIASES.get(str(code or "").strip().lower())


def calculate_service_price(service_code, hair_length=None, hair_thickness=None):
    code = normalize_service_code(service_code)
    if code not in SERVICES:
        raise ValueError("Неизвестная услуга")

    if code in ("keratin", "botox", "cold_restoration"):
        try:
            length = int(hair_length) if hair_length is not None else None
        except (ValueError, TypeError):
            length = None

        if length is None or length <= 0 or length > 75:
            return {"min": None, "max": None, "needs_consultation": True}

        if code in ("keratin", "botox"):
            prices = [
                (35, 2500, 3000), (45, 3000, 3500),
                (55, 3500, 4500), (65, 4500, 5500),
                (75, 5500, 6500),
            ]
        else:
            prices = [
                (35, 2000, 2500), (45, 2500, 3000),
                (55, 3000, 3500), (65, 3500, 4000),
                (75, 4000, 4500),
            ]

        price_min = price_max = None
        for max_length, min_price, max_price in prices:
            if length <= max_length:
                price_min, price_max = min_price, max_price
                break

        if price_min is None:
            return {"min": None, "max": None, "needs_consultation": True}

        needs_consultation = False
        try:
            thickness = int(hair_thickness) if hair_thickness is not None else None
        except (ValueError, TypeError):
            thickness = None

        if thickness is None or thickness <= 0 or thickness > 12:
            needs_consultation = True
        else:
            surcharge = 0
            for max_thickness, amount in THICKNESS_SURCHARGES:
                if thickness <= max_thickness:
                    surcharge = amount
                    break
            price_min += surcharge
            price_max += surcharge

        return {
            "min": price_min,
            "max": price_max,
            "needs_consultation": needs_consultation,
        }

    fixed_prices = {
        "spa": (1500, 3000),
        "consultation": (500, 1500),
        "trimming": (300, 500),
    }
    price_min, price_max = fixed_prices[code]
    return {"min": price_min, "max": price_max, "needs_consultation": False}


def calculate_earned_bonuses(paid_amount):
    try:
        paid_amount = max(0, int(paid_amount))
    except (ValueError, TypeError):
        return 0
    return (paid_amount // 100) * BONUS_PER_100_RUB


def calculate_bonus_discount(balance, service_price):
    try:
        balance = max(0, int(balance))
        service_price = max(0, int(service_price))
    except (ValueError, TypeError):
        return 0
    return min(balance, int(service_price / BONUS_RUB_VALUE))


def release_expired_bookings(cur):
    cur.execute("""
        UPDATE appointments
        SET status = 'expired'
        WHERE status = 'pending'
          AND expires_at IS NOT NULL
          AND expires_at < NOW()
        RETURNING slot_id
    """)
    expired = cur.fetchall()
    for appointment in expired:
        cur.execute("""
            UPDATE booking_slots
            SET status = 'available'
            WHERE id = %s
              AND NOT EXISTS (
                  SELECT 1 FROM appointments
                  WHERE slot_id = %s AND status IN ('pending', 'confirmed')
              )
        """, (appointment["slot_id"], appointment["slot_id"]))


def get_available_slots(booking_date):
    if isinstance(booking_date, str):
        booking_date = date.fromisoformat(booking_date)
    with get_connection() as conn:
        with conn.cursor() as cur:
            release_expired_bookings(cur)
            cur.execute("""
                SELECT s.id, s.starts_at, s.duration_hours, s.status
                FROM booking_slots s
                WHERE s.status = 'available'
                  AND DATE(s.starts_at AT TIME ZONE 'Europe/Moscow') = %s
                  AND s.starts_at > NOW()
                  AND NOT EXISTS (
                      SELECT 1 FROM appointments a
                      WHERE a.slot_id = s.id
                        AND a.status IN ('pending', 'confirmed')
                  )
                ORDER BY s.starts_at
            """, (booking_date,))
            return [{
                "id": row["id"],
                "starts_at": row["starts_at"].isoformat(),
                "duration_hours": row["duration_hours"],
                "status": row["status"],
            } for row in cur.fetchall()]


def create_booking_slot(starts_at, duration_hours):
    if isinstance(starts_at, str):
        starts_at = datetime.fromisoformat(starts_at.replace("Z", "+00:00"))
    if starts_at.tzinfo is None:
        starts_at = starts_at.replace(tzinfo=TIMEZONE)

    try:
        duration_hours = int(duration_hours)
    except (ValueError, TypeError):
        raise ValueError("Продолжительность должна быть 3 или 4 часа")

    if duration_hours not in (3, 4):
        raise ValueError("Продолжительность должна быть 3 или 4 часа")

    local_start = starts_at.astimezone(TIMEZONE)
    local_end = local_start + timedelta(hours=duration_hours)

    if local_start <= datetime.now(TIMEZONE):
        raise ValueError("Нельзя создать окно в прошлом")
    if local_start.minute != 0 or local_start.second != 0:
        raise ValueError("Время начала должно быть ровно в час")
    if local_start.hour < WORK_START:
        raise ValueError("Рабочий день начинается в 08:00")
    if local_end.hour > WORK_END or (local_end.hour == WORK_END and local_end.minute > 0):
        raise ValueError("Рабочий день заканчивается в 20:00")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(741852)")
            cur.execute("""
                SELECT id FROM booking_slots
                WHERE starts_at < %s
                  AND starts_at + duration_hours * INTERVAL '1 hour' > %s
                  AND status != 'cancelled'
                LIMIT 1
            """, (local_end, local_start))
            if cur.fetchone():
                raise ValueError("Это время пересекается с другим окном")

            cur.execute("""
                INSERT INTO booking_slots (starts_at, duration_hours, status)
                VALUES (%s, %s, 'available')
                RETURNING id, starts_at, duration_hours
            """, (local_start, duration_hours))
            slot = cur.fetchone()
            return {
                "id": slot["id"],
                "starts_at": slot["starts_at"].isoformat(),
                "duration_hours": slot["duration_hours"],
            }


def cancel_booking_slot(slot_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(741852)")
            cur.execute("""
                SELECT id FROM appointments
                WHERE slot_id = %s AND status IN ('pending', 'confirmed')
                LIMIT 1
            """, (slot_id,))
            if cur.fetchone():
                raise ValueError("Нельзя удалить окно с активной заявкой или записью")
            cur.execute("""
                UPDATE booking_slots SET status = 'cancelled'
                WHERE id = %s AND status != 'cancelled'
                RETURNING id
            """, (slot_id,))
            if not cur.fetchone():
                raise ValueError("Окно не найдено или уже отменено")
            return {"success": True}


def get_admin_calendar(year, month):
    try:
        year, month = int(year), int(month)
        first_day = date(year, month, 1)
        next_month = date(year + (month == 12), 1 if month == 12 else month + 1, 1)
    except (ValueError, TypeError):
        raise ValueError("Некорректный месяц")

    start_local = datetime.combine(first_day, datetime.min.time(), TIMEZONE)
    end_local = datetime.combine(next_month, datetime.min.time(), TIMEZONE)

    with get_connection() as conn:
        with conn.cursor() as cur:
            release_expired_bookings(cur)
            cur.execute("""
                SELECT
                    s.id AS slot_id,
                    s.starts_at,
                    s.duration_hours,
                    s.status AS slot_status,
                    a.id AS appointment_id,
                    a.status AS appointment_status,
                    a.telegram_id,
                    a.client_name,
                    a.username,
                    a.estimated_min,
                    a.estimated_max,
                    a.needs_consultation,
                    a.notes,
                    COALESCE(
                        (SELECT string_agg(aps.service_name, ', ' ORDER BY aps.id)
                         FROM appointment_services aps
                         WHERE aps.appointment_id = a.id),
                        ''
                    ) AS services
                FROM booking_slots s
                LEFT JOIN LATERAL (
                    SELECT *
                    FROM appointments ax
                    WHERE ax.slot_id = s.id
                    ORDER BY
                        CASE WHEN ax.status IN ('pending', 'confirmed', 'attended', 'no_show') THEN 0 ELSE 1 END,
                        ax.created_at DESC
                    LIMIT 1
                ) a ON TRUE
                WHERE s.starts_at >= %s AND s.starts_at < %s
                  AND s.status != 'cancelled'
                ORDER BY s.starts_at
            """, (start_local, end_local))

            events = []
            for row in cur.fetchall():
                appt_status = row["appointment_status"]
                active = appt_status in ("pending", "confirmed")
                if active:
                    status = appt_status
                elif appt_status in ("attended", "no_show", "cancelled"):
                    status = appt_status
                elif appt_status == "rejected":
                    status = "available"
                elif appt_status == "expired":
                    status = "available"
                else:
                    status = "available" if row["slot_status"] == "available" else row["slot_status"]

                events.append({
                    "slot_id": row["slot_id"],
                    "appointment_id": row["appointment_id"],
                    "starts_at": row["starts_at"].isoformat(),
                    "duration_hours": row["duration_hours"],
                    "status": status,
                    "is_available": row["slot_status"] == "available" or appt_status in ("rejected", "expired", "cancelled"),
                    "client_name": row["client_name"],
                    "username": row["username"],
                    "telegram_id": row["telegram_id"],
                    "services": row["services"],
                    "estimated_min": row["estimated_min"],
                    "estimated_max": row["estimated_max"],
                    "needs_consultation": row["needs_consultation"],
                    "notes": row["notes"],
                })

            return {"year": year, "month": month, "events": events}


def update_appointment_status(appointment_id, new_status):
    allowed = {
        "confirmed": {"pending"},
        "rejected": {"pending"},
        "attended": {"confirmed"},
        "no_show": {"confirmed"},
        "cancelled": {"pending", "confirmed"},
    }
    if new_status not in allowed:
        raise ValueError("Недопустимый статус")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(741852)")
            cur.execute("""
                SELECT id, slot_id, status
                FROM appointments
                WHERE id = %s
                FOR UPDATE
            """, (appointment_id,))
            appointment = cur.fetchone()
            if not appointment:
                raise ValueError("Заявка не найдена")
            if appointment["status"] not in allowed[new_status]:
                raise ValueError("Нельзя изменить этот статус из текущего состояния")

            cur.execute("""
                UPDATE appointments
                SET status = %s,
                    expires_at = CASE WHEN %s = 'confirmed' THEN NULL ELSE expires_at END
                WHERE id = %s
            """, (new_status, new_status, appointment_id))

            if new_status in ("rejected", "cancelled"):
                cur.execute("""
                    UPDATE booking_slots
                    SET status = 'available'
                    WHERE id = %s
                      AND NOT EXISTS (
                          SELECT 1 FROM appointments
                          WHERE slot_id = %s AND status IN ('pending', 'confirmed')
                      )
                """, (appointment["slot_id"], appointment["slot_id"]))
            elif new_status == "confirmed":
                cur.execute("""
                    UPDATE booking_slots SET status = 'reserved'
                    WHERE id = %s
                """, (appointment["slot_id"],))
            return {"success": True, "status": new_status}


def create_appointment(telegram_id, client_name, username, slot_id, services):
    if not telegram_id:
        raise ValueError("Не удалось определить Telegram ID")
    if not services or not isinstance(services, list):
        raise ValueError("Выберите хотя бы одну услугу")

    prepared_services = []
    total_min = total_max = 0
    needs_consultation = False

    for service in services:
        if not isinstance(service, dict):
            raise ValueError("Некорректные данные услуги")
        code = normalize_service_code(
            service.get("service_code") or service.get("code") or service.get("service")
        )
        if code not in SERVICES:
            raise ValueError("Неизвестная услуга")
        hair_length = service.get("hair_length")
        hair_thickness = service.get("hair_thickness")
        price = calculate_service_price(code, hair_length, hair_thickness)
        prepared_services.append({
            "code": code,
            "name": SERVICES[code],
            "hair_length": hair_length,
            "hair_thickness": hair_thickness,
            "price_min": price["min"],
            "price_max": price["max"],
            "needs_consultation": price["needs_consultation"],
        })
        if price["min"] is not None:
            total_min += price["min"]
        if price["max"] is not None:
            total_max += price["max"]
        if price["needs_consultation"]:
            needs_consultation = True

    total_min_value = None if needs_consultation else total_min
    total_max_value = None if needs_consultation else total_max

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(741852)")
            release_expired_bookings(cur)
            cur.execute("""
                SELECT id, starts_at, duration_hours, status
                FROM booking_slots WHERE id = %s FOR UPDATE
            """, (slot_id,))
            slot = cur.fetchone()
            if not slot:
                raise ValueError("Время не найдено")
            if slot["status"] != "available":
                raise ValueError("Это время уже занято")
            cur.execute("""
                SELECT id FROM appointments
                WHERE slot_id = %s AND status IN ('pending', 'confirmed')
                LIMIT 1
            """, (slot_id,))
            if cur.fetchone():
                raise ValueError("Это время уже занято")

            cur.execute("""
                INSERT INTO appointments (
                    telegram_id, client_name, username, slot_id, status,
                    expires_at, estimated_min, estimated_max, needs_consultation
                )
                VALUES (%s, %s, %s, %s, 'pending',
                        NOW() + INTERVAL '30 minutes', %s, %s, %s)
                RETURNING id
            """, (
                telegram_id, client_name, username, slot_id,
                total_min_value, total_max_value, needs_consultation
            ))
            appointment_id = cur.fetchone()["id"]

            for service in prepared_services:
                cur.execute("""
                    INSERT INTO appointment_services (
                        appointment_id, service_code, service_name, hair_length,
                        hair_thickness, price_min, price_max, needs_consultation
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    appointment_id, service["code"], service["name"],
                    service["hair_length"], service["hair_thickness"],
                    service["price_min"], service["price_max"],
                    service["needs_consultation"]
                ))

            cur.execute("UPDATE booking_slots SET status = 'reserved' WHERE id = %s", (slot_id,))
            return {
                "success": True,
                "appointment_id": appointment_id,
                "status": "pending",
                "estimated_min": total_min_value,
                "estimated_max": total_max_value,
                "needs_consultation": needs_consultation,
                "message": "Заявка отправлена мастеру",
            }
