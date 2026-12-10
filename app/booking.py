
import os
import json
import re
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

# Начальный каталог. Добавляется в базу только при первом запуске.
# Последующие изменения в админке не перезаписываются.
DEFAULT_SERVICES = [
    {
        "code": "keratin",
        "name": "Кератин",
        "description": "Кератиновое выпрямление волос",
        "pricing_type": "hair",
        "pricing": {
            "length_tiers": [
                {"max": 35, "min_price": 2500, "max_price": 3000},
                {"max": 45, "min_price": 3000, "max_price": 3500},
                {"max": 55, "min_price": 3500, "max_price": 4500},
                {"max": 65, "min_price": 4500, "max_price": 5500},
                {"max": 75, "min_price": 5500, "max_price": 6500}
            ],
            "thickness_surcharges": [
                {"max": 8, "amount": 500},
                {"max": 10, "amount": 1000},
                {"max": 11, "amount": 1500},
                {"max": 12, "amount": 2000}
            ]
        }
    },
    {
        "code": "botox",
        "name": "Ботокс",
        "description": "Ботокс для волос",
        "pricing_type": "hair",
        "pricing": {
            "length_tiers": [
                {"max": 35, "min_price": 2500, "max_price": 3000},
                {"max": 45, "min_price": 3000, "max_price": 3500},
                {"max": 55, "min_price": 3500, "max_price": 4500},
                {"max": 65, "min_price": 4500, "max_price": 5500},
                {"max": 75, "min_price": 5500, "max_price": 6500}
            ],
            "thickness_surcharges": [
                {"max": 8, "amount": 500},
                {"max": 10, "amount": 1000},
                {"max": 11, "amount": 1500},
                {"max": 12, "amount": 2000}
            ]
        }
    },
    {
        "code": "cold_restoration",
        "name": "Холодное восстановление",
        "description": "Восстановление волос без нагрева",
        "pricing_type": "hair",
        "pricing": {
            "length_tiers": [
                {"max": 35, "min_price": 2000, "max_price": 2500},
                {"max": 45, "min_price": 2500, "max_price": 3000},
                {"max": 55, "min_price": 3000, "max_price": 3500},
                {"max": 65, "min_price": 3500, "max_price": 4000},
                {"max": 75, "min_price": 4000, "max_price": 4500}
            ],
            "thickness_surcharges": [
                {"max": 8, "amount": 500},
                {"max": 10, "amount": 1000},
                {"max": 11, "amount": 1500},
                {"max": 12, "amount": 2000}
            ]
        }
    },
    {
        "code": "spa",
        "name": "SPA-уход",
        "description": "Уходовая процедура",
        "pricing_type": "fixed",
        "pricing": {"min_price": 1500, "max_price": 3000}
    },
    {
        "code": "consultation",
        "name": "Консультация",
        "description": "Консультация мастера",
        "pricing_type": "fixed",
        "pricing": {"min_price": 500, "max_price": 1500}
    },
    {
        "code": "trimming",
        "name": "Подравнивание кончиков",
        "description": "Подравнивание кончиков волос",
        "pricing_type": "fixed",
        "pricing": {"min_price": 300, "max_price": 500}
    }
]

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


def get_connection():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL не задана")
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def init_booking_db():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS service_catalog (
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

            # Добавляем стандартные услуги, не затрагивая уже настроенные.
            for index, service in enumerate(DEFAULT_SERVICES):
                cur.execute("""
                    INSERT INTO service_catalog
                        (code, name, description, pricing_type, pricing, sort_order)
                    VALUES (%s, %s, %s, %s, %s::jsonb, %s)
                    ON CONFLICT (code) DO NOTHING
                """, (
                    service["code"],
                    service["name"],
                    service["description"],
                    service["pricing_type"],
                    json.dumps(service["pricing"], ensure_ascii=False),
                    index
                ))


# -------------------- КАТАЛОГ УСЛУГ --------------------

def _service_dict(row):
    if not row:
        return None
    return {
        "id": row["id"],
        "code": row["code"],
        "name": row["name"],
        "description": row["description"],
        "pricing_type": row["pricing_type"],
        "pricing": row["pricing"],
        "sort_order": row["sort_order"],
        "is_active": row["is_active"],
    }


def list_services(active_only=False):
    with get_connection() as conn:
        with conn.cursor() as cur:
            query = """
                SELECT id, code, name, description, pricing_type,
                       pricing, sort_order, is_active
                FROM service_catalog
            """
            if active_only:
                query += " WHERE is_active = TRUE"
            query += " ORDER BY sort_order, id"
            cur.execute(query)
            return [_service_dict(row) for row in cur.fetchall()]


def get_service(service_code, active_only=False):
    with get_connection() as conn:
        with conn.cursor() as cur:
            query = """
                SELECT id, code, name, description, pricing_type,
                       pricing, sort_order, is_active
                FROM service_catalog
                WHERE code = %s
            """
            if active_only:
                query += " AND is_active = TRUE"
            cur.execute(query, (service_code,))
            return _service_dict(cur.fetchone())


def save_service(
    name,
    pricing_type,
    pricing,
    code=None,
    description="",
    sort_order=0,
    is_active=True
):
    name = str(name or "").strip()
    description = str(description or "").strip()
    pricing_type = str(pricing_type or "").strip().lower()

    if not name:
        raise ValueError("Укажи название услуги")
    if pricing_type not in ("fixed", "hair"):
        raise ValueError("Тип расчёта должен быть fixed или hair")
    if not isinstance(pricing, dict):
        raise ValueError("Некорректные настройки цены")

    if code:
        code = str(code).strip().lower()
    else:
        code = "custom_" + re.sub(
            r"[^a-z0-9_]+", "_", name.lower()
        ).strip("_")
        if not code or code == "custom_":
            raise ValueError("Не удалось создать код услуги")

    if not re.fullmatch(r"[a-z0-9_]{2,60}", code):
        raise ValueError("Код услуги может содержать латинские буквы, цифры и _")

    if pricing_type == "fixed":
        minimum = int(pricing.get("min_price", 0))
        maximum = int(pricing.get("max_price", minimum))
        if minimum < 0 or maximum < minimum:
            raise ValueError("Проверь минимальную и максимальную цену")
        pricing = {"min_price": minimum, "max_price": maximum}

    if pricing_type == "hair":
        tiers = pricing.get("length_tiers")
        surcharges = pricing.get("thickness_surcharges", [])
        if not isinstance(tiers, list) or not tiers:
            raise ValueError("Добавь ценовые диапазоны по длине волос")
        for tier in tiers:
            minimum = int(tier["min_price"])
            maximum = int(tier["max_price"])
            if minimum < 0 or maximum < minimum:
                raise ValueError("Проверь цены в диапазонах длины")
        for surcharge in surcharges:
            if int(surcharge["amount"]) < 0:
                raise ValueError("Доплата не может быть отрицательной")

    try:
        sort_order = int(sort_order)
    except (ValueError, TypeError):
        sort_order = 0

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO service_catalog
                    (code, name, description, pricing_type, pricing,
                     sort_order, is_active, updated_at)
                VALUES (%s, %s, %s, %s, %s::jsonb, %s, %s, NOW())
                ON CONFLICT (code) DO UPDATE SET
                    name = EXCLUDED.name,
                    description = EXCLUDED.description,
                    pricing_type = EXCLUDED.pricing_type,
                    pricing = EXCLUDED.pricing,
                    sort_order = EXCLUDED.sort_order,
                    is_active = EXCLUDED.is_active,
                    updated_at = NOW()
                RETURNING id, code, name, description, pricing_type,
                          pricing, sort_order, is_active
            """, (
                code, name, description, pricing_type,
                json.dumps(pricing, ensure_ascii=False),
                sort_order, bool(is_active)
            ))
            return _service_dict(cur.fetchone())


def set_service_active(service_code, is_active):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE service_catalog
                SET is_active = %s, updated_at = NOW()
                WHERE code = %s
                RETURNING code, is_active
            """, (bool(is_active), service_code))
            row = cur.fetchone()
            if not row:
                raise ValueError("Услуга не найдена")
            return {"code": row["code"], "is_active": row["is_active"]}


def normalize_service_code(code):
    value = str(code or "").strip().lower()
    return SERVICE_ALIASES.get(value, value or None)


# -------------------- РАСЧЁТ СТОИМОСТИ --------------------

def calculate_service_price(service_code, hair_length=None, hair_thickness=None):
    code = normalize_service_code(service_code)
    service = get_service(code, active_only=True)

    if not service:
        raise ValueError("Услуга не найдена или отключена")

    pricing = service["pricing"]

    if service["pricing_type"] == "fixed":
        return {
            "min": int(pricing.get("min_price", 0)),
            "max": int(pricing.get("max_price", 0)),
            "needs_consultation": False
        }

    try:
        length = int(hair_length) if hair_length is not None else None
    except (ValueError, TypeError):
        length = None

    if length is None or length <= 0:
        return {"min": None, "max": None, "needs_consultation": True}

    tiers = sorted(
        pricing.get("length_tiers", []),
        key=lambda item: int(item["max"])
    )

    selected = None
    for tier in tiers:
        if length <= int(tier["max"]):
            selected = tier
            break

    if selected is None:
        return {"min": None, "max": None, "needs_consultation": True}

    price_min = int(selected["min_price"])
    price_max = int(selected["max_price"])
    needs_consultation = False

    try:
        thickness = int(hair_thickness) if hair_thickness is not None else None
    except (ValueError, TypeError):
        thickness = None

    surcharges = sorted(
        pricing.get("thickness_surcharges", []),
        key=lambda item: int(item["max"])
    )

    if thickness is None or thickness <= 0:
        needs_consultation = True
    else:
        surcharge = None
        for item in surcharges:
            if thickness <= int(item["max"]):
                surcharge = int(item["amount"])
                break

        if surcharge is None:
            needs_consultation = True
        else:
            price_min += surcharge
            price_max += surcharge

    return {
        "min": price_min,
        "max": price_max,
        "needs_consultation": needs_consultation
    }


# -------------------- БОНУСЫ --------------------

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


# -------------------- ЗАПИСЬ И СЛОТЫ --------------------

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
                if appt_status in ("pending", "confirmed", "attended", "no_show", "cancelled"):
                    status = appt_status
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
        if not code:
            raise ValueError("Неизвестная услуга")

        catalog_service = get_service(code, active_only=True)
        if not catalog_service:
            raise ValueError("Услуга не найдена или отключена")

        hair_length = service.get("hair_length")
        hair_thickness = service.get("hair_thickness")
        price = calculate_service_price(code, hair_length, hair_thickness)

        prepared_services.append({
            "code": code,
            "name": catalog_service["name"],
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

            cur.execute(
                "UPDATE booking_slots SET status = 'reserved' WHERE id = %s",
                (slot_id,)
            )

            return {
                "success": True,
                "appointment_id": appointment_id,
                "status": "pending",
                "estimated_min": total_min_value,
                "estimated_max": total_max_value,
                "needs_consultation": needs_consultation,
                "message": "Заявка отправлена мастеру",
            }
