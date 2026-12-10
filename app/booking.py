
import os
import psycopg


DATABASE_URL = os.getenv("DATABASE_URL")

WORK_START = "08:00"
WORK_END = "20:00"
TIMEZONE = "Europe/Moscow"

BONUSES_PER_100_RUB = 10
BONUS_RUB_VALUE = 0.1
BONUS_LIFETIME_MONTHS = 6


SERVICES = {
    "keratin": {
        "name": "Кератин / Ботокс",
        "prices": [
            (35, 2500, 3000),
            (45, 3000, 3500),
            (55, 3500, 4500),
            (65, 4500, 5500),
            (75, 5500, 6500),
        ],
    },
    "cold": {
        "name": "Холодное восстановление",
        "prices": [
            (35, 2000, 2500),
            (45, 2500, 3000),
            (55, 3000, 3500),
            (65, 3500, 4000),
            (75, 4000, 4500),
        ],
    },
    "spa": {
        "name": "SPA-уход",
        "min_price": 1500,
        "max_price": 3000,
    },
    "consultation": {
        "name": "Консультация",
        "min_price": 500,
        "max_price": 1500,
    },
    "trimming": {
        "name": "Подравнивание кончиков",
        "min_price": 300,
        "max_price": 500,
    },
}


THICKNESS_SURCHARGES = [
    (8, 500),
    (10, 1000),
    (11, 1500),
    (12, 2000),
]


def init_booking_db():
    """Создаёт таблицы системы записи и бонусов."""

    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL не настроен")

    with psycopg.connect(DATABASE_URL) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS booking_slots (
                id BIGSERIAL PRIMARY KEY,
                starts_at TIMESTAMPTZ NOT NULL,
                ends_at TIMESTAMPTZ NOT NULL,
                duration_hours INTEGER NOT NULL
                    CHECK (duration_hours IN (3, 4)),
                is_active BOOLEAN NOT NULL DEFAULT TRUE,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                CHECK (ends_at > starts_at),
                UNIQUE (starts_at)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id BIGSERIAL PRIMARY KEY,
                telegram_id BIGINT NOT NULL,
                client_name TEXT,
                username TEXT,
                slot_id BIGINT REFERENCES booking_slots(id),
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (status IN (
                        'pending',
                        'confirmed',
                        'attended',
                        'no_show',
                        'cancelled',
                        'rejected'
                    )),
                estimated_price NUMERIC(10,2) DEFAULT 0,
                final_price NUMERIC(10,2),
                paid_amount NUMERIC(10,2) DEFAULT 0,
                discount_amount NUMERIC(10,2) DEFAULT 0,
                bonus_spent INTEGER DEFAULT 0,
                admin_note TEXT,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS appointment_services (
                id BIGSERIAL PRIMARY KEY,
                appointment_id BIGINT NOT NULL
                    REFERENCES appointments(id) ON DELETE CASCADE,
                service_code TEXT NOT NULL,
                service_name TEXT NOT NULL,
                hair_length INTEGER,
                hair_thickness INTEGER,
                price_min NUMERIC(10,2),
                price_max NUMERIC(10,2),
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS bonus_transactions (
                id BIGSERIAL PRIMARY KEY,
                telegram_id BIGINT NOT NULL,
                appointment_id BIGINT REFERENCES appointments(id),
                amount INTEGER NOT NULL,
                operation TEXT NOT NULL
                    CHECK (operation IN ('earned', 'spent', 'adjustment', 'expired')),
                description TEXT,
                expires_at TIMESTAMPTZ,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS marketing_consents (
                telegram_id BIGINT PRIMARY KEY,
                consented_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                revoked_at TIMESTAMPTZ
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_appointments_client
            ON appointments(telegram_id, created_at DESC)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_appointments_slot
            ON appointments(slot_id, status)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_bonus_client
            ON bonus_transactions(telegram_id, created_at DESC)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_bonus_expiry
            ON bonus_transactions(expires_at)
        """)

def calculate_service_price(
    service_code,
    hair_length=None,
    hair_thickness=None
):
    service = SERVICES.get(service_code)

    if not service:
        raise ValueError("Неизвестная услуга")

    if service_code in ("keratin", "cold"):
        if hair_length is None or hair_length == 0:
    return {
        "min": None,
        "max": None,
        "needs_consultation": True
    }
        price_range = None

        for limit, min_price, max_price in service["prices"]:
            if hair_length <= limit:
                price_range = (min_price, max_price)
                break

        if price_range is None:
            return {
                "min": None,
                "max": None,
                "needs_consultation": True
            }

        min_price, max_price = price_range

        if hair_thickness is not None:
            for limit, surcharge in THICKNESS_SURCHARGES:
                if hair_thickness <= limit:
                    min_price += surcharge
                    max_price += surcharge
                    break
            else:
                return {
                    "min": None,
                    "max": None,
                    "needs_consultation": True
                }

        return {
            "min": min_price,
            "max": max_price,
            "needs_consultation": False
        }

    return {
        "min": service["min_price"],
        "max": service["max_price"],
        "needs_consultation": False
    }


def calculate_earned_bonuses(paid_amount):
    return int(paid_amount // 100) * BONUSES_PER_100_RUB


def calculate_bonus_discount(bonus_balance):
    return round(bonus_balance * BONUS_RUB_VALUE, 2)


def get_available_slots(booking_date):
    """Возвращает свободные окна на выбранную дату."""

    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL не настроен")

    with psycopg.connect(DATABASE_URL) as conn:

        # Снимаем просроченные заявки, удерживавшие окно более 30 минут.
        conn.execute("""
            UPDATE appointments
            SET status = 'rejected',
                updated_at = NOW()
            WHERE status = 'pending'
              AND created_at < NOW() - INTERVAL '30 minutes'
        """)

        rows = conn.execute("""
            SELECT
                s.id,
                s.starts_at,
                s.ends_at,
                s.duration_hours
            FROM booking_slots s
            WHERE s.is_active = TRUE
              AND (s.starts_at AT TIME ZONE 'Europe/Moscow')::date = %s
              AND NOT EXISTS (
                  SELECT 1
                  FROM appointments a
                  WHERE a.slot_id = s.id
                    AND a.status IN ('pending', 'confirmed')
              )
            ORDER BY s.starts_at
        """, (booking_date,)).fetchall()

        return [
            {
                "id": row[0],
                "starts_at": row[1].isoformat(),
                "ends_at": row[2].isoformat(),
                "duration_hours": row[3]
            }
            for row in rows
        ]


def create_booking_slot(starts_at, duration_hours):
    """Создаёт свободное окно записи без пересечений."""

    from datetime import timedelta
    from zoneinfo import ZoneInfo

    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL не настроен")

    if duration_hours not in (3, 4):
        raise ValueError("Длительность должна быть 3 или 4 часа")

    if starts_at.tzinfo is None or starts_at.utcoffset() is None:
        raise ValueError("Укажите дату и время с часовым поясом")

    local_start = starts_at.astimezone(ZoneInfo(TIMEZONE))
    local_end = (starts_at + timedelta(hours=duration_hours)).astimezone(
        ZoneInfo(TIMEZONE)
    )

    if local_start.hour < 8 or (
        local_end.hour > 20 or
        (local_end.hour == 20 and local_end.minute > 0)
    ):
        raise ValueError("Окно должно находиться в пределах 08:00–20:00")

    ends_at = starts_at + timedelta(hours=duration_hours)

    with psycopg.connect(DATABASE_URL) as conn:
        # Блокировка защищает от одновременного создания пересекающихся окон.
        conn.execute("SELECT pg_advisory_xact_lock(4815162342)")

        overlap = conn.execute("""
            SELECT id
            FROM booking_slots
            WHERE is_active = TRUE
              AND starts_at < %s
              AND ends_at > %s
            LIMIT 1
        """, (ends_at, starts_at)).fetchone()

        if overlap:
            raise ValueError("Это время пересекается с другим окном")

        row = conn.execute("""
            INSERT INTO booking_slots (
                starts_at,
                ends_at,
                duration_hours
            )
            VALUES (%s, %s, %s)
            RETURNING id
        """, (starts_at, ends_at, duration_hours)).fetchone()

        return row[0]


def create_appointment(
    telegram_id,
    client_name,
    username,
    slot_id,
    services
):
    """Создаёт заявку клиента на свободное время."""

    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL не настроен")

    if not services:
        raise ValueError("Выберите хотя бы одну услугу")

    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("SELECT pg_advisory_xact_lock(4815162342)")

        slot = conn.execute("""
            SELECT id, starts_at, ends_at
            FROM booking_slots
            WHERE id = %s
              AND is_active = TRUE
              AND starts_at > NOW()
            FOR UPDATE
        """, (slot_id,)).fetchone()

        if not slot:
            raise ValueError("Это время уже недоступно")

        overlap = conn.execute("""
            SELECT id
            FROM appointments
            WHERE slot_id = %s
              AND status IN ('pending', 'confirmed')
            LIMIT 1
        """, (slot_id,)).fetchone()

        if overlap:
            raise ValueError("Это время уже занято")

        total_min = 0
        total_max = 0
        needs_consultation = False
        prepared_services = []

        for item in services:
            code = item["service_code"]
            length = item.get("hair_length")
            thickness = item.get("hair_thickness")

            price = calculate_service_price(
                code,
                length,
                thickness
            )

            if price["needs_consultation"]:
                needs_consultation = True
            else:
                total_min += price["min"]
                total_max += price["max"]

            prepared_services.append({
                "code": code,
                "name": SERVICES[code]["name"],
                "length": length,
                "thickness": thickness,
                "min": price["min"],
                "max": price["max"]
            })

        estimated_price = (
            (total_min + total_max) / 2
            if not needs_consultation
            else 0
        )

        appointment = conn.execute("""
            INSERT INTO appointments (
                telegram_id,
                client_name,
                username,
                slot_id,
                status,
                estimated_price
            )
            VALUES (%s, %s, %s, %s, 'pending', %s)
            RETURNING id
        """, (
            telegram_id,
            client_name,
            username,
            slot_id,
            estimated_price
        )).fetchone()

        appointment_id = appointment[0]

        for item in prepared_services:
            conn.execute("""
                INSERT INTO appointment_services (
                    appointment_id,
                    service_code,
                    service_name,
                    hair_length,
                    hair_thickness,
                    price_min,
                    price_max
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                appointment_id,
                item["code"],
                item["name"],
                item["length"],
                item["thickness"],
                item["min"],
                item["max"]
            ))

        return {
            "appointment_id": appointment_id,
            "status": "pending",
            "estimated_price_min": total_min,
            "estimated_price_max": total_max,
            "needs_consultation": needs_consultation,
            "message": "Заявка отправлена мастеру на подтверждение"
        }
