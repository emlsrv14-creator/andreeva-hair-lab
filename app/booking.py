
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

BONUS_PER_500_RUB = 25
BONUS_RUB_VALUE = 1
BONUS_EXPIRY_MONTHS = 6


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
        "code": "total_reconstruction",
        "name": "Тотальная реконструкция волос",
        "description": "Комплексная реконструкция и восстановление волос",
        "pricing_type": "fixed",
        "pricing": {"min_price": 4000, "max_price": 9000}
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


def _add_months(value, months):
    month = value.month - 1 + months
    year = value.year + month // 12
    month = month % 12 + 1
    import calendar
    day = min(value.day, calendar.monthrange(year, month)[1])
    return value.replace(year=year, month=month, day=day)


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
                    duration_minutes INTEGER NOT NULL DEFAULT 60,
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
                    ends_at TIMESTAMPTZ,
                    duration_hours INTEGER NOT NULL DEFAULT 3,
                    duration_minutes INTEGER NOT NULL DEFAULT 180,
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
                ALTER TABLE bonus_transactions
                ADD COLUMN IF NOT EXISTS source_transaction_id INTEGER
            """)
            cur.execute("""
    ALTER TABLE bonus_transactions
    ADD COLUMN IF NOT EXISTS transaction_type
    TEXT NOT NULL DEFAULT 'earn'
""")

            cur.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_bonus_transactions_source
                ON bonus_transactions(source_transaction_id)
            """)

            cur.execute("ALTER TABLE service_catalog ADD COLUMN IF NOT EXISTS duration_minutes INTEGER NOT NULL DEFAULT 60")
            cur.execute("ALTER TABLE appointments ADD COLUMN IF NOT EXISTS duration_minutes INTEGER")
            # Ensure the slot duration column exists before appointment backfill.
            # Older production schemas only had duration_hours.
            cur.execute("ALTER TABLE booking_slots ADD COLUMN IF NOT EXISTS duration_minutes INTEGER")
            cur.execute("ALTER TABLE booking_slots ADD COLUMN IF NOT EXISTS ends_at TIMESTAMPTZ")
            cur.execute("""
                UPDATE booking_slots
                SET duration_minutes = COALESCE(duration_minutes, duration_hours * 60),
                    ends_at = COALESCE(ends_at, starts_at + make_interval(hours => duration_hours))
                WHERE duration_minutes IS NULL OR ends_at IS NULL
            """)
            cur.execute("ALTER TABLE booking_slots ALTER COLUMN duration_minutes SET DEFAULT 180")
            cur.execute("ALTER TABLE booking_slots ALTER COLUMN duration_minutes SET NOT NULL")
            # Apply legacy service defaults once only. Running startup migrations
            # must never overwrite a duration subsequently edited by the admin.
            cur.execute("""
                CREATE TABLE IF NOT EXISTS app_schema_migrations (
                    version TEXT PRIMARY KEY,
                    applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            cur.execute("SELECT 1 FROM app_schema_migrations WHERE version = 'service-duration-defaults-v1'")
            if not cur.fetchone():
                cur.execute("""
                    UPDATE service_catalog SET duration_minutes = CASE
                        WHEN code IN ('keratin', 'botox', 'keratin_botox') THEN 210
                        WHEN code IN ('cold_restoration', 'cold_recovery') THEN 90
                        WHEN code IN ('total_reconstruction', 'reconstruction') THEN 240
                        WHEN code = 'spa' THEN 90
                        WHEN code IN ('consultation', 'consult') THEN 60
                        WHEN code IN ('trimming', 'trim') THEN 30
                        ELSE duration_minutes END
                """)
                cur.execute("INSERT INTO app_schema_migrations(version) VALUES ('service-duration-defaults-v1')")
            cur.execute("""
                UPDATE appointments a SET duration_minutes = s.duration_minutes
                FROM booking_slots s WHERE a.slot_id = s.id AND a.duration_minutes IS NULL
            """)

            cur.execute("""
                ALTER TABLE appointment_services
                ADD COLUMN IF NOT EXISTS needs_consultation
                BOOLEAN NOT NULL DEFAULT FALSE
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
                CREATE TABLE IF NOT EXISTS appointment_requests (
                    id SERIAL PRIMARY KEY,
                    appointment_id INTEGER NOT NULL
                        REFERENCES appointments(id) ON DELETE CASCADE,
                    telegram_id BIGINT NOT NULL,
                    request_type TEXT NOT NULL,
                    requested_starts_at TIMESTAMPTZ,
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    decided_at TIMESTAMPTZ
                )
            """)

            for column_sql in (
                "ADD COLUMN IF NOT EXISTS expires_at TIMESTAMPTZ",
                "ADD COLUMN IF NOT EXISTS estimated_min INTEGER",
                "ADD COLUMN IF NOT EXISTS estimated_max INTEGER",
                "ADD COLUMN IF NOT EXISTS needs_consultation BOOLEAN NOT NULL DEFAULT FALSE",
                "ADD COLUMN IF NOT EXISTS actual_amount INTEGER NOT NULL DEFAULT 0",
                "ADD COLUMN IF NOT EXISTS discount_amount INTEGER NOT NULL DEFAULT 0",
                "ADD COLUMN IF NOT EXISTS notes TEXT",
                "ADD COLUMN IF NOT EXISTS reminder_24_sent BOOLEAN NOT NULL DEFAULT FALSE",
                "ADD COLUMN IF NOT EXISTS reminder_2_sent BOOLEAN NOT NULL DEFAULT FALSE",
                "ADD COLUMN IF NOT EXISTS bonuses_awarded INTEGER NOT NULL DEFAULT 0",
            ):
                cur.execute(f"ALTER TABLE appointments {column_sql}")

            cur.execute("""
                ALTER TABLE booking_slots
                ADD COLUMN IF NOT EXISTS status TEXT NOT NULL DEFAULT 'available'
            """)
            # Backward-compatible migration: preserve existing slots and derive
            # precise duration/end time from the legacy hours column.


            for index, service in enumerate(DEFAULT_SERVICES):
                cur.execute("""
                    INSERT INTO service_catalog
                        (code, name, description, pricing_type, pricing, duration_minutes, sort_order)
                    VALUES (%s, %s, %s, %s, %s::jsonb, %s, %s)
                    ON CONFLICT (code) DO NOTHING
                """, (
                    service["code"],
                    service["name"],
                    service["description"],
                    service["pricing_type"],
                    json.dumps(service["pricing"], ensure_ascii=False),
                    {"keratin": 210, "botox": 210, "cold_restoration": 90,
                     "total_reconstruction": 240, "spa": 90,
                     "consultation": 60, "trimming": 30}.get(service["code"], 60),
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
        "duration_minutes": row.get("duration_minutes", 60),
        "sort_order": row["sort_order"],
        "is_active": row["is_active"],
    }


def list_services(active_only=False):
    with get_connection() as conn:
        with conn.cursor() as cur:
            query = """
                SELECT id, code, name, description, pricing_type,
                       pricing, duration_minutes, sort_order, is_active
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
                       pricing, duration_minutes, sort_order, is_active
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
    is_active=True,
    duration_minutes=60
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
        duration_minutes = int(duration_minutes)
    except (ValueError, TypeError):
        raise ValueError("Проверь порядок и длительность услуги")
    if duration_minutes < 15 or duration_minutes > 720 or duration_minutes % 15:
        raise ValueError("Длительность услуги: от 15 минут до 12 часов, шаг 15 минут")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO service_catalog
                    (code, name, description, pricing_type, pricing,
                     duration_minutes, sort_order, is_active, updated_at)
                VALUES (%s, %s, %s, %s, %s::jsonb, %s, %s, %s, NOW())
                ON CONFLICT (code) DO UPDATE SET
                    name = EXCLUDED.name,
                    description = EXCLUDED.description,
                    pricing_type = EXCLUDED.pricing_type,
                    pricing = EXCLUDED.pricing,
                    duration_minutes = EXCLUDED.duration_minutes,
                    sort_order = EXCLUDED.sort_order,
                    is_active = EXCLUDED.is_active,
                    updated_at = NOW()
                RETURNING id, code, name, description, pricing_type,
                          pricing, duration_minutes, sort_order, is_active
            """, (
                code, name, description, pricing_type,
                json.dumps(pricing, ensure_ascii=False),
                duration_minutes, sort_order, bool(is_active)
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



# -------------------- БОНУСЫ / ANDREEVA COINS --------------------

def monetary_coupon_coins(prize_name):
    """Return the face value of a monetary wheel coupon as coins."""
    match = re.search(r"(\d[\d\s]*)\s*₽", str(prize_name or ""))
    if not match:
        return 0
    try:
        return int(re.sub(r"\s+", "", match.group(1)))
    except (TypeError, ValueError):
        return 0


def calculate_earned_bonuses(actual_amount):
    """
    25 коинов за каждые полные 500 рублей фактической оплаты.
    Скидка отдельно не вычитается.
    """
    try:
        actual_amount = max(0, int(actual_amount))
    except (ValueError, TypeError):
        return 0

    return (actual_amount // 500) * BONUS_PER_500_RUB


def calculate_bonus_discount(balance, service_price):
    """
    Стоимость одного коина — 1 рубль.
    Функция оставлена для совместимости с существующим кодом.
    """
    try:
        balance = max(0, int(balance))
        service_price = max(0, int(service_price))
    except (ValueError, TypeError):
        return 0

    return min(balance, service_price)

def _get_bonus_balance_cursor(cur, telegram_id):
    cur.execute("""
        SELECT COALESCE(SUM(
            GREATEST(
                e.amount - COALESCE((
                    SELECT SUM(ABS(r.amount))
                    FROM bonus_transactions r
                    WHERE r.transaction_type = 'redeem'
                      AND r.source_transaction_id = e.id
                ), 0),
                0
            )
        ), 0) AS balance
        FROM bonus_transactions e
        WHERE e.telegram_id = %s
          AND e.transaction_type = 'earn'
          AND (e.expires_at IS NULL OR e.expires_at > NOW())
    """, (telegram_id,))

    earned_balance = int(cur.fetchone()["balance"] or 0)

    # Совместимость со старыми списаниями,
    # у которых ещё нет привязки к начислению.
    cur.execute("""
        SELECT COALESCE(SUM(ABS(amount)), 0) AS redeemed
        FROM bonus_transactions
        WHERE telegram_id = %s
          AND transaction_type = 'redeem'
          AND source_transaction_id IS NULL
    """, (telegram_id,))

    legacy_redeemed = int(cur.fetchone()["redeemed"] or 0)

    return max(0, earned_balance - legacy_redeemed)


def get_bonus_balance(telegram_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            return _get_bonus_balance_cursor(cur, telegram_id)


def get_bonus_history(telegram_id, limit=50):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    id,
                    amount,
                    transaction_type,
                    description,
                    appointment_id,
                    CASE
                        WHEN appointment_id IS NOT NULL THEN 'visit'
                        WHEN starts_with(description, 'Денежный купон с колеса:') THEN 'wheel_coupon'
                        WHEN starts_with(description, 'Ручное начисление администратором:') THEN 'manual'
                        ELSE 'other'
                    END AS source_type,
                    expires_at,
                    created_at
                FROM bonus_transactions
                WHERE telegram_id = %s
                ORDER BY created_at DESC
                LIMIT %s
            """, (
                telegram_id,
                max(1, min(int(limit), 200))
            ))

            return [dict(row) for row in cur.fetchall()]


def adjust_client_bonuses(telegram_id, amount, action, reason=""):
    """Admin-only manual coin credit/debit with an auditable transaction."""
    try:
        telegram_id = int(telegram_id)
        amount = int(amount)
    except (ValueError, TypeError):
        raise ValueError("Укажи корректный Telegram ID и количество коинов")

    action = str(action or "").lower().strip()
    if telegram_id <= 0 or amount <= 0:
        raise ValueError("Telegram ID и количество коинов должны быть больше нуля")
    if action not in ("credit", "debit"):
        raise ValueError("Неизвестная операция")

    reason = str(reason or "").strip()[:250]
    if not reason:
        raise ValueError("Укажи причину операции")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(%s)", (telegram_id,))
            balance = _get_bonus_balance_cursor(cur, telegram_id)

            if action == "credit":
                cur.execute("""
                    INSERT INTO bonus_transactions (
                        telegram_id, amount, transaction_type,
                        description, expires_at
                    )
                    VALUES (%s, %s, 'earn', %s, NOW() + INTERVAL '6 months')
                """, (
                    telegram_id, amount,
                    f"Ручное начисление администратором: {reason}"
                ))
                new_balance = balance + amount
            else:
                if amount > balance:
                    raise ValueError(f"Недостаточно коинов. Доступно: {balance}")

                cur.execute("""
                    SELECT e.id, e.amount,
                        COALESCE((
                            SELECT SUM(ABS(r.amount))
                            FROM bonus_transactions r
                            WHERE r.transaction_type = 'redeem'
                              AND r.source_transaction_id = e.id
                        ), 0) AS already_redeemed
                    FROM bonus_transactions e
                    WHERE e.telegram_id = %s
                      AND e.transaction_type = 'earn'
                      AND (e.expires_at IS NULL OR e.expires_at > NOW())
                    ORDER BY e.created_at ASC, e.id ASC
                    FOR UPDATE
                """, (telegram_id,))

                remaining = amount
                for lot in cur.fetchall():
                    available = max(0, int(lot["amount"]) - int(lot["already_redeemed"]))
                    take = min(available, remaining)
                    if take <= 0:
                        continue
                    cur.execute("""
                        INSERT INTO bonus_transactions (
                            telegram_id, amount, transaction_type,
                            description, source_transaction_id
                        )
                        VALUES (%s, %s, 'redeem', %s, %s)
                    """, (
                        telegram_id, take,
                        f"Ручное списание администратором: {reason}",
                        lot["id"]
                    ))
                    remaining -= take
                    if remaining == 0:
                        break

                if remaining:
                    raise ValueError("Не удалось списать указанное количество коинов")
                new_balance = balance - amount

            return {
                "success": True,
                "telegram_id": telegram_id,
                "action": action,
                "amount": amount,
                "balance": new_balance,
            }


def redeem_bonuses(appointment_id, bonus_amount):
    """
    Ручное списание коинов администратором.
    Не меняет фактическую оплату и скидку.
    Списывает сначала самые старые действующие коины.
    """
    try:
        bonus_amount = int(bonus_amount)
        appointment_id = int(appointment_id)
    except (ValueError, TypeError):
        raise ValueError("Укажи корректное количество коинов и номер записи")

    if bonus_amount <= 0:
        raise ValueError("Количество коинов должно быть больше нуля")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT telegram_id, status
                FROM appointments
                WHERE id = %s
                FOR UPDATE
            """, (appointment_id,))

            appointment = cur.fetchone()

            if not appointment:
                raise ValueError("Запись не найдена")

            if appointment["status"] != "attended":
                raise ValueError(
                    "Списывать коины можно только по посещённой записи"
                )

            telegram_id = int(appointment["telegram_id"])

            cur.execute(
                "SELECT pg_advisory_xact_lock(%s)",
                (telegram_id,)
            )

            balance = _get_bonus_balance_cursor(cur, telegram_id)

            if bonus_amount > balance:
                raise ValueError(
                    f"Недостаточно коинов. Доступно: {balance}"
                )

            # Получаем начисления, у которых ещё остались коины.
            # Списываем сначала самые старые.
            cur.execute("""
                SELECT
                    e.id,
                    e.amount,
                    COALESCE((
                        SELECT SUM(ABS(r.amount))
                        FROM bonus_transactions r
                        WHERE r.transaction_type = 'redeem'
                          AND r.source_transaction_id = e.id
                    ), 0) AS already_redeemed
                FROM bonus_transactions e
                WHERE e.telegram_id = %s
                  AND e.transaction_type = 'earn'
                  AND (e.expires_at IS NULL OR e.expires_at > NOW())
                ORDER BY e.created_at ASC, e.id ASC
                FOR UPDATE
            """, (telegram_id,))

            remaining_to_redeem = bonus_amount

            for lot in cur.fetchall():
                available = max(
                    0,
                    int(lot["amount"]) - int(lot["already_redeemed"])
                )

                if available <= 0:
                    continue

                take = min(available, remaining_to_redeem)

                cur.execute("""
                    INSERT INTO bonus_transactions (
                        telegram_id,
                        amount,
                        transaction_type,
                        description,
                        appointment_id,
                        source_transaction_id
                    )
                    VALUES (%s, %s, 'redeem', %s, %s, %s)
                """, (
                    telegram_id,
                    take,
                    f"Ручное списание {take} коинов за запись №{appointment_id}",
                    appointment_id,
                    lot["id"]
                ))

                remaining_to_redeem -= take

                if remaining_to_redeem == 0:
                    break

            if remaining_to_redeem > 0:
                raise ValueError("Не удалось списать указанное количество коинов")

            return {
                "success": True,
                "redeemed": bonus_amount,
                "rub_value": bonus_amount,
                "balance": balance - bonus_amount
            }



# -------------------- СОГЛАСИЕ НА РАССЫЛКУ --------------------

def set_marketing_consent(telegram_id, consent):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO marketing_consents (telegram_id, consent, updated_at)
                VALUES (%s, %s, NOW())
                ON CONFLICT (telegram_id) DO UPDATE
                SET consent = EXCLUDED.consent, updated_at = NOW()
                RETURNING telegram_id, consent, updated_at
            """, (telegram_id, bool(consent)))
            row = cur.fetchone()
            return dict(row)


def get_marketing_consent(telegram_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT consent, updated_at
                FROM marketing_consents
                WHERE telegram_id = %s
            """, (telegram_id,))
            row = cur.fetchone()
            return dict(row) if row else {"consent": False, "updated_at": None}


def list_marketing_consents(consent=True):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT telegram_id, consent, updated_at
                FROM marketing_consents
                WHERE consent = %s
                ORDER BY updated_at DESC
            """, (bool(consent),))
            return [dict(row) for row in cur.fetchall()]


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


def get_available_slots(booking_date, min_duration_minutes=1):
    if isinstance(booking_date, str):
        booking_date = date.fromisoformat(booking_date)
    with get_connection() as conn:
        with conn.cursor() as cur:
            release_expired_bookings(cur)
            cur.execute("""
                SELECT s.id, s.starts_at, s.ends_at, s.duration_hours, s.duration_minutes, s.status
                FROM booking_slots s
                WHERE s.status = 'available'
                  AND DATE(s.starts_at AT TIME ZONE 'Europe/Moscow') = %s
                  AND s.starts_at > NOW()
                  AND COALESCE(s.duration_minutes, s.duration_hours * 60) >= %s
                  AND NOT EXISTS (
                      SELECT 1 FROM appointments a
                      WHERE a.slot_id = s.id
                        AND a.status IN ('pending', 'confirmed')
                  )
                ORDER BY s.starts_at
            """, (booking_date, max(1, int(min_duration_minutes))))
            return [{
                "id": row["id"],
                "starts_at": row["starts_at"].isoformat(),
                "duration_hours": row["duration_hours"],
                "duration_minutes": row["duration_minutes"],
                "ends_at": row["ends_at"].isoformat() if row["ends_at"] else None,
                "status": row["status"],
            } for row in cur.fetchall()]


def get_available_dates(start_date, end_date, min_duration_minutes=1):
    if isinstance(start_date, str):
        start_date = date.fromisoformat(start_date)

    if isinstance(end_date, str):
        end_date = date.fromisoformat(end_date)

    with get_connection() as conn:
        with conn.cursor() as cur:
            release_expired_bookings(cur)

            cur.execute("""
                SELECT DISTINCT
                    DATE(s.starts_at AT TIME ZONE 'Europe/Moscow') AS booking_date
                FROM booking_slots s
                WHERE s.status = 'available'
                  AND DATE(s.starts_at AT TIME ZONE 'Europe/Moscow')
                      BETWEEN %s AND %s
                  AND s.starts_at > NOW()
                  AND COALESCE(s.duration_minutes, s.duration_hours * 60) >= %s
                  AND NOT EXISTS (
                      SELECT 1
                      FROM appointments a
                      WHERE a.slot_id = s.id
                        AND a.status IN ('pending', 'confirmed')
                  )
                ORDER BY booking_date
            """, (start_date, end_date, max(1, int(min_duration_minutes))))

            return [
                row["booking_date"].isoformat()
                for row in cur.fetchall()
            ]


def create_booking_slot(starts_at, duration_hours=None, duration_minutes=None):
    if isinstance(starts_at, str):
        starts_at = datetime.fromisoformat(starts_at.replace("Z", "+00:00"))

    if starts_at.tzinfo is None:
        starts_at = starts_at.replace(tzinfo=TIMEZONE)

    try:
        if duration_minutes is None:
            duration_minutes = int(duration_hours) * 60
        else:
            duration_minutes = int(duration_minutes)
    except (ValueError, TypeError):
        raise ValueError("Укажи длительность в минутах")

    if duration_minutes < 15 or duration_minutes > 720 or duration_minutes % 15:
        raise ValueError("Длительность должна быть от 15 минут до 12 часов с шагом 15 минут")

    local_start = starts_at.astimezone(TIMEZONE)
    local_end = local_start + timedelta(minutes=duration_minutes)

    if local_start <= datetime.now(TIMEZONE):
        raise ValueError("Нельзя создать окно в прошлом")

    if local_start.second != 0 or local_start.minute % 15:
        raise ValueError("Время начала должно быть кратно 15 минутам")

    if local_start.hour < WORK_START:
        raise ValueError("Рабочий день начинается в 08:00")

    if local_end.hour > WORK_END or (local_end.hour == WORK_END and local_end.minute > 0):
        raise ValueError("Рабочий день заканчивается в 20:00")

    # Keep duration_hours for older clients; duration_minutes is authoritative.
    legacy_hours = max(1, (duration_minutes + 59) // 60)
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(741852)")
            cur.execute("""
                SELECT id FROM booking_slots
                WHERE starts_at < %s AND ends_at > %s
                  AND status != 'cancelled'
                LIMIT 1
            """, (local_end, local_start))
            if cur.fetchone():
                raise ValueError("Это время пересекается с другим окном")

            cur.execute("""
                INSERT INTO booking_slots (
                    starts_at, ends_at, duration_hours, duration_minutes, status
                ) VALUES (%s, %s, %s, %s, 'available')
                RETURNING id, starts_at, ends_at, duration_hours, duration_minutes
            """, (local_start, local_end, legacy_hours, duration_minutes))
            slot = cur.fetchone()
            return {
                "id": slot["id"],
                "starts_at": slot["starts_at"].isoformat(),
                "ends_at": slot["ends_at"].isoformat(),
                "duration_hours": slot["duration_hours"],
                "duration_minutes": slot["duration_minutes"],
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
                    COALESCE(a.duration_minutes, s.duration_minutes) AS duration_minutes,
                    s.ends_at,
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
                    a.actual_amount,
                    a.discount_amount,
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
                    "duration_minutes": row["duration_minutes"],
                    "ends_at": row["ends_at"].isoformat() if row["ends_at"] else None,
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
                    "actual_amount": row["actual_amount"],
                    "discount_amount": row["discount_amount"],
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
    total_duration_minutes = 0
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

        service_duration = int(catalog_service.get("duration_minutes") or 60)
        total_duration_minutes += service_duration
        prepared_services.append({
            "code": code,
            "name": catalog_service["name"],
            "duration_minutes": service_duration,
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
                SELECT id, starts_at, ends_at, duration_hours, duration_minutes, status
                FROM booking_slots WHERE id = %s FOR UPDATE
            """, (slot_id,))
            slot = cur.fetchone()
            if not slot:
                raise ValueError("Время не найдено")
            if slot["status"] != "available":
                raise ValueError("Это время уже занято")
            slot_duration = int(slot.get("duration_minutes") or slot["duration_hours"] * 60)
            if total_duration_minutes > slot_duration:
                raise ValueError(
                    f"Выбранные услуги занимают {total_duration_minutes} минут, "
                    f"а доступное окно — {slot_duration} минут. Выберите более длинное окно."
                )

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
                    expires_at, estimated_min, estimated_max, needs_consultation,
                    duration_minutes
                )
                VALUES (%s, %s, %s, %s, 'pending',
                        NOW() + INTERVAL '30 minutes', %s, %s, %s, %s)
                RETURNING id
            """, (
                telegram_id, client_name, username, slot_id,
                total_min_value, total_max_value, needs_consultation,
                total_duration_minutes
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
                "duration_minutes": total_duration_minutes,
                "message": "Заявка отправлена мастеру",
            }


# -------------------- АДМИНИСТРАТОР: ЗАПИСИ --------------------

def create_admin_appointment(
    telegram_id, client_name, username, slot_id, services,
    notes=None, status="confirmed"
):
    result = create_appointment(
        telegram_id, client_name, username, slot_id, services
    )
    appointment_id = result["appointment_id"]

    if status == "confirmed":
        update_appointment_status(appointment_id, "confirmed")
    elif status != "pending":
        raise ValueError("Недопустимый начальный статус")

    if notes:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE appointments SET notes = %s WHERE id = %s",
                    (str(notes)[:2000], appointment_id)
                )

    result["status"] = status
    return result


def delete_appointment(appointment_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(741852)")
            cur.execute("""
                SELECT id, slot_id
                FROM appointments
                WHERE id = %s
                FOR UPDATE
            """, (appointment_id,))
            appointment = cur.fetchone()
            if not appointment:
                raise ValueError("Запись не найдена")

            cur.execute(
                "DELETE FROM appointments WHERE id = %s",
                (appointment_id,)
            )
            cur.execute("""
                UPDATE booking_slots
                SET status = 'available'
                WHERE id = %s
                  AND status != 'cancelled'
                  AND NOT EXISTS (
                      SELECT 1 FROM appointments
                      WHERE slot_id = %s AND status IN ('pending', 'confirmed')
                  )
            """, (appointment["slot_id"], appointment["slot_id"]))
            return {"success": True}



def update_appointment_payment(
    appointment_id,
    actual_amount,
    discount_amount=0,
    notes=None
):
    actual_amount = int(actual_amount or 0)
    discount_amount = int(discount_amount or 0)

    if actual_amount < 0 or discount_amount < 0:
        raise ValueError("Суммы не могут быть отрицательными")

    if discount_amount > actual_amount:
        raise ValueError("Скидка не может быть больше фактической оплаты")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, telegram_id, status, bonuses_awarded,
                       actual_amount, discount_amount
                FROM appointments
                WHERE id = %s
                FOR UPDATE
            """, (appointment_id,))

            appointment = cur.fetchone()

            if not appointment:
                raise ValueError("Запись не найдена")

            if appointment["status"] != "attended":
                raise ValueError(
                    "Начислить коины можно только после отметки «Пришёл»"
                )

            telegram_id = appointment["telegram_id"]

            cur.execute(
                "SELECT pg_advisory_xact_lock(%s)",
                (int(telegram_id),)
            )

            cur.execute("""
                UPDATE appointments
                SET actual_amount = %s,
                    discount_amount = %s,
                    notes = %s
                WHERE id = %s
            """, (
                actual_amount,
                discount_amount,
                notes,
                appointment_id
            ))

            previous_awarded = int(
                appointment["bonuses_awarded"] or 0
            )

            # После первой фиксации начисления финансовые суммы неизменяемы.
            # Исправление количества коинов выполняется отдельной ручной
            # операцией администратора с причиной, чтобы не менять историю.
            if previous_awarded != 0 and (
                int(appointment["actual_amount"] or 0) != actual_amount
                or int(appointment["discount_amount"] or 0) != discount_amount
            ):
                raise ValueError(
                    "Оплата уже зафиксирована. Для исправления коинов "
                    "используй ручную корректировку баланса клиента."
                )

            earned = 0

            if previous_awarded == 0:
                earned = calculate_earned_bonuses(actual_amount)

                if earned > 0:
                    cur.execute("""
                        INSERT INTO bonus_transactions (
                            telegram_id,
                            amount,
                            transaction_type,
                            description,
                            appointment_id,
                            expires_at
                        )
                        VALUES (
                            %s, %s, 'earn', %s, %s,
                            NOW() + (%s * INTERVAL '1 month')
                        )
                    """, (
                        telegram_id,
                        earned,
                        f"Начисление за посещение: {actual_amount} ₽",
                        appointment_id,
                        BONUS_EXPIRY_MONTHS
                    ))

                cur.execute("""
                    UPDATE appointments
                    SET bonuses_awarded = %s
                    WHERE id = %s
                """, (
                    earned if earned > 0 else -1,
                    appointment_id
                ))

            elif previous_awarded > 0:
                earned = previous_awarded

            balance = _get_bonus_balance_cursor(cur, telegram_id)

            return {
                "success": True,
                "appointment_id": appointment_id,
                "actual_amount": actual_amount,
                "discount_amount": discount_amount,
                "paid_amount": actual_amount,
                "bonuses_earned": earned,
                "bonus_balance": balance
            }

def update_appointment_duration(appointment_id, duration_minutes):
    try:
        appointment_id, duration_minutes = int(appointment_id), int(duration_minutes)
    except (TypeError, ValueError):
        raise ValueError("Укажи длительность в минутах")
    if duration_minutes < 15 or duration_minutes > 720 or duration_minutes % 15:
        raise ValueError("Длительность должна быть от 15 минут до 12 часов с шагом 15 минут")
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(741852)")
            cur.execute("""SELECT a.id, a.slot_id, a.status, s.starts_at
                FROM appointments a JOIN booking_slots s ON s.id=a.slot_id
                WHERE a.id=%s FOR UPDATE OF a, s""", (appointment_id,))
            a = cur.fetchone()
            if not a:
                raise ValueError("Запись не найдена")
            if a["status"] not in ("pending", "confirmed"):
                raise ValueError("Длительность можно менять только у активной записи")
            end = a["starts_at"] + timedelta(minutes=duration_minutes)
            local_start, local_end = a["starts_at"].astimezone(TIMEZONE), end.astimezone(TIMEZONE)
            if local_end.date() != local_start.date() or local_end.hour > WORK_END or (local_end.hour == WORK_END and local_end.minute > 0):
                raise ValueError("Запись выходит за пределы рабочего дня (08:00–20:00)")
            cur.execute("""SELECT id FROM booking_slots WHERE id != %s AND status != 'cancelled'
                AND starts_at < %s AND ends_at > %s LIMIT 1""", (a["slot_id"], end, a["starts_at"]))
            if cur.fetchone():
                raise ValueError("Новое время пересекается с другим окном")
            cur.execute("""UPDATE booking_slots SET ends_at=%s, duration_minutes=%s,
                duration_hours=GREATEST(1, CEIL(%s / 60.0)::integer) WHERE id=%s""",
                (end, duration_minutes, duration_minutes, a["slot_id"]))
            cur.execute("UPDATE appointments SET duration_minutes=%s WHERE id=%s", (duration_minutes, appointment_id))
            return {"success": True, "duration_minutes": duration_minutes, "ends_at": end.isoformat()}


def get_appointment(appointment_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT a.*,
                       s.starts_at,
                       s.duration_hours,
                       COALESCE(a.duration_minutes, s.duration_minutes) AS duration_minutes,
                       s.ends_at,
                       COALESCE(
                           (SELECT json_agg(json_build_object(
                               'service_code', aps.service_code,
                               'service_name', aps.service_name,
                               'hair_length', aps.hair_length,
                               'hair_thickness', aps.hair_thickness,
                               'price_min', aps.price_min,
                               'price_max', aps.price_max,
                               'needs_consultation', aps.needs_consultation
                           ) ORDER BY aps.id)
                           FROM appointment_services aps
                           WHERE aps.appointment_id = a.id),
                           '[]'::json
                       ) AS services
                FROM appointments a
                JOIN booking_slots s ON s.id = a.slot_id
                WHERE a.id = %s
            """, (appointment_id,))
            row = cur.fetchone()
            return dict(row) if row else None


# -------------------- КЛИЕНТЫ И ИСТОРИЯ --------------------

def search_clients(query, limit=50):
    query = str(query or "").strip()
    if not query:
        return []

    search_text = query[1:] if query.startswith("@") else query
    pattern = "%" + search_text + "%"
    try:
        telegram_id = int(query)
    except ValueError:
        telegram_id = None

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                WITH client_ids AS (
                    SELECT telegram_id FROM appointments
                    UNION
                    SELECT telegram_id FROM participants
                    WHERE telegram_id IS NOT NULL
                ),
                appointment_stats AS (
                    SELECT
                        telegram_id,
                        MAX(client_name) AS client_name,
                        MAX(username) AS username,
                        COUNT(*) AS appointments_count,
                        MAX(created_at) AS last_visit,
                        COALESCE(SUM(
                            CASE WHEN status = 'attended'
                            THEN GREATEST(actual_amount, 0)
                            ELSE 0 END
                        ), 0) AS total_paid
                    FROM appointments
                    GROUP BY telegram_id
                )
                SELECT
                    ids.telegram_id,
                    COALESCE(p.name, a.client_name) AS client_name,
                    COALESCE(p.username, a.username) AS username,
                    COALESCE(a.appointments_count, 0) AS appointments_count,
                    (COALESCE(a.appointments_count, 0) = 0) AS wheel_only,
                    a.last_visit,
                    COALESCE(a.total_paid, 0) AS total_paid
                FROM client_ids ids
                LEFT JOIN participants p ON p.telegram_id = ids.telegram_id
                LEFT JOIN appointment_stats a ON a.telegram_id = ids.telegram_id
                WHERE COALESCE(p.name, a.client_name, '') ILIKE %s
                   OR COALESCE(p.username, a.username, '') ILIKE %s
                   OR ids.telegram_id = COALESCE(%s::BIGINT, -1)
                ORDER BY COALESCE(a.last_visit, p.created_at) DESC NULLS LAST
                LIMIT %s
            """, (
                pattern, pattern, telegram_id,
                max(1, min(int(limit), 100))
            ))
            return [dict(row) for row in cur.fetchall()]


def get_client_history(telegram_id, limit=100):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    a.id AS appointment_id,
                    a.status,
                    a.created_at,
                    a.actual_amount,
                    a.discount_amount,
                    COALESCE((
                        SELECT SUM(bt.amount)
                        FROM bonus_transactions bt
                        WHERE bt.appointment_id = a.id
                          AND bt.transaction_type = 'earn'
                    ), 0)::integer AS earned_coins,
                    a.estimated_min,
                    a.estimated_max,
                    a.needs_consultation,
                    a.notes,
                    s.starts_at,
                    s.duration_hours,
                    s.duration_minutes,
                    COALESCE(
                        string_agg(aps.service_name, ', ' ORDER BY aps.id),
                        ''
                    ) AS services
                FROM appointments a
                JOIN booking_slots s ON s.id = a.slot_id
                LEFT JOIN appointment_services aps
                    ON aps.appointment_id = a.id
                WHERE a.telegram_id = %s
                GROUP BY a.id, s.starts_at, s.duration_hours, s.duration_minutes
                ORDER BY s.starts_at DESC
                LIMIT %s
            """, (telegram_id, max(1, min(int(limit), 200))))
            appointments = [dict(row) for row in cur.fetchall()]

            cur.execute("""
                SELECT
                    COUNT(*) FILTER (WHERE a.status = 'attended')::integer AS visits_count,
                    COALESCE(SUM(GREATEST(a.actual_amount, 0))
                        FILTER (WHERE a.status = 'attended'), 0)::integer AS total_paid,
                    COALESCE(SUM(GREATEST(a.discount_amount, 0))
                        FILTER (WHERE a.status = 'attended'), 0)::integer AS total_discount,
                    COALESCE((
                        SELECT SUM(bt.amount)
                        FROM bonus_transactions bt
                        WHERE bt.telegram_id = %s
                          AND bt.transaction_type = 'earn'
                          AND bt.appointment_id IS NOT NULL
                    ), 0)::integer AS total_earned_coins,
                    COALESCE((
                        SELECT SUM(bt.amount)
                        FROM bonus_transactions bt
                        WHERE bt.telegram_id = %s
                          AND starts_with(bt.description, 'Денежный купон с колеса:')
                    ), 0)::integer AS wheel_coupon_coins,
                    MAX(s.starts_at) FILTER (WHERE a.status = 'attended') AS last_visit
                FROM appointments a
                JOIN booking_slots s ON s.id = a.slot_id
                WHERE a.telegram_id = %s
            """, (telegram_id, telegram_id, telegram_id))
            summary_row = cur.fetchone()

    return {
        "telegram_id": telegram_id,
        "bonus_balance": get_bonus_balance(telegram_id),
        "marketing_consent": get_marketing_consent(telegram_id)["consent"],
        "summary": dict(summary_row) if summary_row else {},
        "appointments": appointments
    }


# -------------------- ЗАПРОСЫ НА ПЕРЕНОС И ОТМЕНУ --------------------

def create_appointment_request(
    appointment_id, telegram_id, request_type, requested_starts_at=None
):
    request_type = str(request_type or "").lower()
    if request_type not in ("cancel", "reschedule"):
        raise ValueError("Неизвестный тип запроса")

    if request_type == "reschedule":
        if not requested_starts_at:
            raise ValueError("Укажи желаемую дату и время")
        if isinstance(requested_starts_at, str):
            try:
                requested_starts_at = datetime.fromisoformat(
                    requested_starts_at.replace("Z", "+00:00")
                )
            except ValueError:
                raise ValueError("Некорректная дата и время переноса")
        if requested_starts_at.tzinfo is None:
            requested_starts_at = requested_starts_at.replace(tzinfo=TIMEZONE)
        requested_starts_at = requested_starts_at.astimezone(TIMEZONE)
        if requested_starts_at <= datetime.now(TIMEZONE):
            raise ValueError("Нельзя перенести запись на прошедшее время")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(741852)")
            cur.execute("""
                SELECT a.id, a.telegram_id, a.status, s.starts_at,
                       COALESCE(a.duration_minutes, s.duration_minutes,
                                s.duration_hours * 60) AS duration_minutes
                FROM appointments a
                JOIN booking_slots s ON s.id = a.slot_id
                WHERE a.id = %s AND a.telegram_id = %s
                FOR UPDATE OF a, s
            """, (appointment_id, telegram_id))
            appointment = cur.fetchone()
            if not appointment:
                raise ValueError("Запись не найдена")
            if appointment["status"] != "confirmed":
                raise ValueError("Изменить можно только подтверждённую запись")

            now = datetime.now(TIMEZONE)
            starts_at = appointment["starts_at"].astimezone(TIMEZONE)
            if starts_at - now < timedelta(hours=24):
                raise ValueError("Отмена или перенос доступны не позднее чем за 24 часа")

            if request_type == "reschedule":
                cur.execute("""
                    SELECT s.id
                    FROM booking_slots s
                    WHERE s.starts_at = %s
                      AND s.status = 'available'
                      AND s.starts_at > NOW()
                      AND COALESCE(s.duration_minutes, s.duration_hours * 60) >= %s
                      AND NOT EXISTS (
                          SELECT 1 FROM appointments a
                          WHERE a.slot_id = s.id
                            AND a.status IN ('pending', 'confirmed')
                      )
                    LIMIT 1
                    FOR UPDATE OF s
                """, (requested_starts_at, appointment["duration_minutes"]))
                if not cur.fetchone():
                    raise ValueError(
                        "Выбранное время больше недоступно или не подходит по длительности"
                    )

            cur.execute("""
                SELECT id FROM appointment_requests
                WHERE appointment_id = %s AND status = 'pending'
                LIMIT 1
            """, (appointment_id,))
            if cur.fetchone():
                raise ValueError("По этой записи уже есть ожидающий запрос")

            cur.execute("""
                INSERT INTO appointment_requests
                    (appointment_id, telegram_id, request_type, requested_starts_at)
                VALUES (%s, %s, %s, %s)
                RETURNING id
            """, (
                appointment_id, telegram_id, request_type,
                requested_starts_at if request_type == "reschedule" else None
            ))
            return {"success": True, "request_id": cur.fetchone()["id"]}

def list_appointment_requests(status="pending"):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    r.id,
                    r.appointment_id,
                    r.telegram_id,
                    r.request_type,
                    r.requested_starts_at,
                    r.status,
                    r.created_at,
                    a.client_name,
                    a.username,
                    s.starts_at AS current_starts_at
                FROM appointment_requests r
                JOIN appointments a ON a.id = r.appointment_id
                JOIN booking_slots s ON s.id = a.slot_id
                WHERE (%s IS NULL OR r.status = %s)
                ORDER BY r.created_at
            """, (status, status))
            return [dict(row) for row in cur.fetchall()]


def decide_appointment_request(request_id, approve):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(741852)")
            cur.execute("""
                SELECT r.*, a.slot_id, a.status AS appointment_status,
                       COALESCE(a.duration_minutes, old_slot.duration_minutes,
                                old_slot.duration_hours * 60) AS appointment_duration
                FROM appointment_requests r
                JOIN appointments a ON a.id = r.appointment_id
                JOIN booking_slots old_slot ON old_slot.id = a.slot_id
                WHERE r.id = %s
                FOR UPDATE OF r, a, old_slot
            """, (request_id,))
            request = cur.fetchone()
            if not request:
                raise ValueError("Запрос не найден")
            if request["status"] != "pending":
                raise ValueError("Запрос уже обработан")
            if request["appointment_status"] != "confirmed":
                raise ValueError("Исходная запись больше не подтверждена")

            if not approve:
                cur.execute("""
                    UPDATE appointment_requests
                    SET status = 'rejected', decided_at = NOW()
                    WHERE id = %s
                """, (request_id,))
                return {"success": True, "status": "rejected"}

            if request["request_type"] == "cancel":
                cur.execute("""
                    UPDATE appointments SET status = 'cancelled'
                    WHERE id = %s AND status = 'confirmed'
                """, (request["appointment_id"],))
                if cur.rowcount != 1:
                    raise ValueError("Исходная запись больше не активна")
                cur.execute("""
                    UPDATE booking_slots SET status = 'available'
                    WHERE id = %s
                      AND status != 'cancelled'
                      AND NOT EXISTS (
                          SELECT 1 FROM appointments
                          WHERE slot_id = %s AND status IN ('pending', 'confirmed')
                      )
                """, (request["slot_id"], request["slot_id"]))

            elif request["request_type"] == "reschedule":
                new_start = request["requested_starts_at"]
                if not new_start:
                    raise ValueError("В запросе не указана новая дата")
                cur.execute("""
                    SELECT id, duration_minutes, duration_hours
                    FROM booking_slots
                    WHERE status = 'available'
                      AND starts_at = %s
                      AND starts_at > NOW()
                      AND COALESCE(duration_minutes, duration_hours * 60) >= %s
                      AND NOT EXISTS (
                          SELECT 1 FROM appointments
                          WHERE slot_id = booking_slots.id
                            AND status IN ('pending', 'confirmed')
                      )
                    LIMIT 1
                    FOR UPDATE
                """, (new_start, request["appointment_duration"]))
                new_slot = cur.fetchone()
                if not new_slot:
                    raise ValueError(
                        "Новое время уже недоступно или не подходит по длительности"
                    )

                cur.execute("""
                    UPDATE appointments
                    SET slot_id = %s, reminder_24_sent = FALSE,
                        reminder_2_sent = FALSE
                    WHERE id = %s AND status = 'confirmed'
                """, (new_slot["id"], request["appointment_id"]))
                if cur.rowcount != 1:
                    raise ValueError("Исходная запись больше не активна")
                cur.execute("""
                    UPDATE booking_slots SET status = 'reserved'
                    WHERE id = %s
                """, (new_slot["id"],))
                cur.execute("""
                    UPDATE booking_slots SET status = 'available'
                    WHERE id = %s
                      AND status != 'cancelled'
                      AND NOT EXISTS (
                          SELECT 1 FROM appointments
                          WHERE slot_id = %s AND status IN ('pending', 'confirmed')
                      )
                """, (request["slot_id"], request["slot_id"]))
            else:
                raise ValueError("Неизвестный тип запроса")

            cur.execute("""
                UPDATE appointment_requests
                SET status = 'approved', decided_at = NOW()
                WHERE id = %s
            """, (request_id,))
            return {"success": True, "status": "approved"}


# -------------------- НАПОМИНАНИЯ --------------------

def get_due_reminders():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    a.id AS appointment_id,
                    a.telegram_id,
                    a.client_name,
                    a.username,
                    s.starts_at,
                    s.duration_hours,
                    s.duration_minutes,
                    CASE
                        WHEN a.reminder_24_sent = FALSE
                             AND s.starts_at BETWEEN NOW() + INTERVAL '23 hours'
                                                 AND NOW() + INTERVAL '24 hours'
                        THEN '24h'
                        WHEN a.reminder_2_sent = FALSE
                             AND s.starts_at BETWEEN NOW() + INTERVAL '1 hour'
                                                 AND NOW() + INTERVAL '2 hours'
                        THEN '2h'
                    END AS reminder_type
                FROM appointments a
                JOIN booking_slots s ON s.id = a.slot_id
                WHERE a.status = 'confirmed'
                  AND (
                    (a.reminder_24_sent = FALSE
                     AND s.starts_at BETWEEN NOW() + INTERVAL '23 hours'
                                         AND NOW() + INTERVAL '24 hours')
                    OR
                    (a.reminder_2_sent = FALSE
                     AND s.starts_at BETWEEN NOW() + INTERVAL '1 hour'
                                         AND NOW() + INTERVAL '2 hours')
                  )
                ORDER BY s.starts_at
            """)
            return [dict(row) for row in cur.fetchall()]


def mark_reminder_sent(appointment_id, reminder_type):
    column = {
        "24h": "reminder_24_sent",
        "2h": "reminder_2_sent"
    }.get(reminder_type)
    if not column:
        raise ValueError("Неизвестный тип напоминания")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE appointments SET {column} = TRUE WHERE id = %s",
                (appointment_id,)
            )
            return {"success": cur.rowcount > 0}


# -------------------- СТАТИСТИКА --------------------

def get_booking_stats(year=None, month=None):
    params = []
    date_filter = ""
    if year is not None and month is not None:
        first_day = date(int(year), int(month), 1)
        next_month = date(
            int(year) + (int(month) == 12),
            1 if int(month) == 12 else int(month) + 1,
            1
        )
        start = datetime.combine(first_day, datetime.min.time(), TIMEZONE)
        end = datetime.combine(next_month, datetime.min.time(), TIMEZONE)
        date_filter = " AND s.starts_at >= %s AND s.starts_at < %s"
        params = [start, end]

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(f"""
                SELECT
                    COUNT(*) FILTER (WHERE a.status = 'confirmed') AS confirmed,
                    COUNT(*) FILTER (WHERE a.status = 'attended') AS attended,
                    COUNT(*) FILTER (WHERE a.status = 'no_show') AS no_show,
                    COUNT(*) FILTER (WHERE a.status = 'pending') AS pending,
                    COALESCE(SUM(
                        CASE WHEN a.status = 'attended'
                        THEN GREATEST(a.actual_amount, 0)
                        ELSE 0 END
                    ), 0) AS revenue,
                    COALESCE(SUM(
                        CASE WHEN a.status = 'attended'
                        THEN GREATEST(a.discount_amount, 0)
                        ELSE 0 END
                    ), 0) AS discounts,
                    COALESCE(SUM(
                        CASE WHEN a.status = 'attended' THEN (
                            SELECT COALESCE(SUM(bt.amount), 0)
                            FROM bonus_transactions bt
                            WHERE bt.appointment_id = a.id
                              AND bt.transaction_type = 'earn'
                        ) ELSE 0 END
                    ), 0) AS coins_earned
                FROM appointments a
                JOIN booking_slots s ON s.id = a.slot_id
                WHERE 1=1 {date_filter}
            """, params)
            row = cur.fetchone()
            return {key: int(value or 0) for key, value in dict(row).items()}
