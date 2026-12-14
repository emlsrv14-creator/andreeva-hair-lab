import os
import asyncio
import json
import hmac
import hashlib
import random
import time
import re
from urllib.parse import parse_qsl
from contextlib import asynccontextmanager
from datetime import date, datetime
from zoneinfo import ZoneInfo

import psycopg
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup,
    InlineKeyboardButton, WebAppInfo, Update, ChatMemberUpdated,
)
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse
from pydantic import BaseModel

from app.booking import (
    init_booking_db,
    get_available_slots,
    get_available_dates,
    create_appointment,
    create_admin_appointment,
    create_booking_slot,
    get_admin_calendar,
    update_appointment_status,
    cancel_booking_slot,
    list_services,
    save_service,
    set_service_active,
    delete_appointment,
    update_appointment_payment,
    get_appointment,
    search_clients,
    list_clients,
    get_client_history,
    get_bonus_balance,
    get_bonus_history,
    redeem_bonuses,
    set_marketing_consent,
    get_marketing_consent,
    list_marketing_consents,
    create_appointment_request,
    list_appointment_requests,
    decide_appointment_request,
    get_due_reminders,
    mark_reminder_sent,
    get_booking_stats,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_URL = os.getenv("DATABASE_URL")
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_TELEGRAM_ID = os.getenv("ADMIN_TELEGRAM_ID")
ADMIN_TELEGRAM_IDS = os.getenv("ADMIN_TELEGRAM_IDS", "")
EXTRA_ADMIN_IDS = {"1166841393"}
CHANNEL_ID = os.getenv("CHANNEL_ID", "@andreevahairlab")
TELEGRAM_WEBHOOK_SECRET = os.getenv("TELEGRAM_WEBHOOK_SECRET", "")
WEBAPP_URL = "https://graceful-sparkle-production-573e5804.up.railway.app/"
TIMEZONE = ZoneInfo("Europe/Moscow")


DEFAULT_WHEEL_PRIZES = [
    {"sector_index": 1, "name": "Купон на 500 ₽", "code": "ЗОЛОТО500", "weight": 12, "max_wins": None, "is_active": True, "color": "#241A30"},
    {"sector_index": 2, "name": "Купон на 1 000 ₽", "code": "ЛЕПЕСТОК1000", "weight": 6, "max_wins": None, "is_active": True, "color": "#30213D"},
    {"sector_index": 3, "name": "Холодный уход", "code": "ШЁЛК", "weight": 12, "max_wins": None, "is_active": True, "color": "#3B2A4B"},
    {"sector_index": 4, "name": "Скидка 10%", "code": "КОМЕТА10", "weight": 12, "max_wins": None, "is_active": True, "color": "#49365A"},
    {"sector_index": 5, "name": "Скидка 15%", "code": "ЖЕМЧУГ15", "weight": 7, "max_wins": None, "is_active": True, "color": "#241A30"},
    {"sector_index": 6, "name": "Скидка 20%", "code": "МАГИЯ20", "weight": 6, "max_wins": None, "is_active": True, "color": "#30213D"},
    {"sector_index": 7, "name": "Бесплатная услуга", "code": "FREE_SERVICE", "weight": 1, "max_wins": None, "is_active": True, "color": "#3B2A4B"},
    {"sector_index": 8, "name": "Шампунь Tefia", "code": "TEFIA_SHAMPOO", "weight": 6, "max_wins": None, "is_active": True, "color": "#49365A"},
    {"sector_index": 9, "name": "Маска Tefia", "code": "TEFIA_MASK", "weight": 6, "max_wins": None, "is_active": True, "color": "#241A30"},
    {"sector_index": 10, "name": "Расчёска Zinger", "code": "ZINGER_COMB", "weight": 10, "max_wins": None, "is_active": True, "color": "#30213D"},
    {"sector_index": 11, "name": "Набор резинок", "code": "HAIR_TIES", "weight": 13, "max_wins": None, "is_active": True, "color": "#3B2A4B"},
    {"sector_index": 12, "name": "Скидка 5%", "code": "DISCOUNT5", "weight": 9, "max_wins": None, "is_active": True, "color": "#49365A"},
]

DEFAULT_APP_SETTINGS = {
    "wheel_enabled": True,
    "wheel_background": "#171020",
    "app_background": "#100D16",
    "wheel_text_color": "#17131B",
}


# ---------------------------------------------------------
# АДМИНИСТРАТОРЫ
# ---------------------------------------------------------

def admin_ids():
    ids = set(EXTRA_ADMIN_IDS)
    if ADMIN_TELEGRAM_ID:
        ids.add(str(ADMIN_TELEGRAM_ID).strip())
    ids.update(
        item.strip()
        for item in ADMIN_TELEGRAM_IDS.split(",")
        if item.strip()
    )
    return ids


def is_admin(telegram_id):
    return str(telegram_id) in admin_ids()


def require_admin(init_data):
    user = verify_telegram_data(init_data)
    if not is_admin(user.get("id")):
        raise HTTPException(status_code=403, detail="Access denied")
    return user


async def ensure_channel_subscription(telegram_id: int) -> bool:
    """Проверяет подписку в Telegram. При ошибке запрещает доступ."""
    if not bot or not CHANNEL_ID:
        raise HTTPException(
            status_code=503,
            detail="Проверка подписки временно недоступна. Попробуй позже.",
        )
    try:
        member = await bot.get_chat_member(
            chat_id=CHANNEL_ID,
            user_id=int(telegram_id),
        )
    except Exception as error:
        print(f"Subscription check error for {telegram_id}: {type(error).__name__}")
        raise HTTPException(
            status_code=503,
            detail="Не удалось проверить подписку. Попробуй позже.",
        )

    return (
        member.status in ("creator", "administrator", "member")
        or (
            member.status == "restricted"
            and getattr(member, "is_member", False)
        )
    )


async def require_channel_subscription(init_data: str):
    user = verify_telegram_data(init_data)
    if not await ensure_channel_subscription(int(user["id"])):
        raise HTTPException(
            status_code=403,
            detail="Для доступа к приложению подпишись на канал @andreevahairlab.",
        )
    return user


# ---------------------------------------------------------
# TELEGRAM BOT
# ---------------------------------------------------------

bot = Bot(token=BOT_TOKEN) if BOT_TOKEN else None
dp = Dispatcher()
router = Router()
dp.include_router(router)


def subscription_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="Подписаться на канал",
            url="https://t.me/andreevahairlab",
        )],
        [InlineKeyboardButton(
            text="Я подписалась",
            callback_data="check_subscription",
        )],
    ])


def consent_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="Согласна, участвовать 💛",
            callback_data="accept_consent",
        )],
        [InlineKeyboardButton(
            text="Не согласна",
            callback_data="decline_consent",
        )],
    ])


def webapp_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="Открыть приложение",
            web_app=WebAppInfo(url=WEBAPP_URL),
        )]
    ])


def save_participant(user):
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("""
            INSERT INTO participants (telegram_id, name, username)
            VALUES (%s, %s, %s)
            ON CONFLICT (telegram_id)
            DO UPDATE SET
                name = EXCLUDED.name,
                username = EXCLUDED.username
        """, (user.id, user.full_name, user.username))


async def notify_appointment(telegram_id, message):
    if not bot or not telegram_id:
        return False
    try:
        await bot.send_message(int(telegram_id), message)
        return True
    except Exception:
        return False


@router.message(CommandStart())
async def start(message: Message):
    if not DATABASE_URL:
        await message.answer("Сервис временно недоступен.")
        return

    save_participant(message.from_user)
    await message.answer(
        "Привет, красавица! 💛\n\n"
        "Добро пожаловать в ANDREEVA HAIR LAB!\n\n"
        "Здесь ты можешь записаться на процедуры по уходу "
        "за волосами и познакомиться с нашими предложениями.\n\n"
        "Если колесо подарков доступно, после подписки и согласия "
        "ты также сможешь испытать удачу. 🎁\n\n"
        "Подпишись на наш канал, чтобы продолжить:\n"
        "@andreevahairlab\n\n"
        "Пусть сегодня будет прекрасный день! ✨",
        reply_markup=subscription_keyboard(),
    )


@router.message(Command("privacy"))
async def privacy_command(message: Message):
    await message.answer(
        "Информация об обработке данных:\n\n"
        "Telegram ID, имя и username используются для организации "
        "участия и учёта выигрыша. Телефон можно будет предоставить "
        "добровольно отдельно.\n\n"
        "По вопросам обработки данных: @nastaybluu и @emldzhan.\n\n"
        "Это предварительное уведомление. До публичного запуска "
        "его необходимо дополнить юридическими данными оператора "
        "и сроками хранения."
    )


@router.callback_query(F.data == "check_subscription")
async def check_subscription(callback: CallbackQuery):
    try:
        member = await bot.get_chat_member(
            chat_id=CHANNEL_ID,
            user_id=callback.from_user.id,
        )
        subscribed = (
            member.status in ("creator", "administrator", "member")
            or (
                member.status == "restricted"
                and getattr(member, "is_member", False)
            )
        )
        if not subscribed:
            await callback.answer(
                "Пока не вижу подписку. Подпишись и попробуй ещё раз.",
                show_alert=True,
            )
            return

        await callback.answer("Подписка подтверждена! 💛")
        await callback.message.answer(
            "Ура! Ты подписана на наш канал! ✨\n\n"
            "Перед участием ознакомься с информацией об обработке "
            "данных командой /privacy.\n\n"
            "Если согласна, нажми кнопку ниже.",
            reply_markup=consent_keyboard(),
        )
    except Exception:
        await callback.answer(
            "Не удалось проверить подписку. Попробуй позже.",
            show_alert=True,
        )


@router.callback_query(F.data == "accept_consent")
async def accept_consent(callback: CallbackQuery):
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("""
            UPDATE participants
            SET consent_at = NOW()
            WHERE telegram_id = %s
        """, (callback.from_user.id,))

    await callback.answer("Согласие сохранено! 💛")
    await callback.message.answer(
        "Теперь можно открыть приложение!",
        reply_markup=webapp_keyboard(),
    )


@router.callback_query(F.data == "decline_consent")
async def decline_consent(callback: CallbackQuery):
    await callback.answer("Без согласия участие невозможно.")
    await callback.message.answer(
        "Понимаю. Если передумаешь, снова нажми /start."
    )


@router.chat_member()
async def track_channel_membership(event: ChatMemberUpdated):
    """Сохраняет изменения статуса участников канала, где бот администратор."""
    if not DATABASE_URL:
        return

    # Принимаем события только от целевого канала, а не от любых чатов.
    configured_channel = str(CHANNEL_ID or "").strip()
    event_username = (event.chat.username or "").strip().lstrip("@")
    configured_username = configured_channel.lstrip("@")
    if configured_channel.startswith("-"):
        if str(event.chat.id) != configured_channel:
            return
    elif configured_username and event_username.lower() != configured_username.lower():
        return

    member = event.new_chat_member.user
    old_status = event.old_chat_member.status
    new_status = event.new_chat_member.status

    # Не записываем обновления, которые не меняют факт членства.
    member_statuses = {"creator", "administrator", "member"}
    old_is_member = old_status in member_statuses or (
        old_status == "restricted"
        and getattr(event.old_chat_member, "is_member", False)
    )
    new_is_member = new_status in member_statuses or (
        new_status == "restricted"
        and getattr(event.new_chat_member, "is_member", False)
    )
    if old_is_member == new_is_member:
        return

    event_type = "subscribed" if new_is_member else "unsubscribed"
    event_at = event.date

    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(
            """INSERT INTO participants (telegram_id, name, username)
               VALUES (%s, %s, %s)
               ON CONFLICT (telegram_id) DO UPDATE SET
                 name = EXCLUDED.name, username = EXCLUDED.username""",
            (member.id, member.full_name, member.username),
        )
        conn.execute(
            """INSERT INTO channel_membership_events
               (telegram_id, username, full_name, event_type,
                old_status, new_status, event_at, chat_id)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (member.id, member.username, member.full_name, event_type,
             old_status, new_status, event_at, event.chat.id),
        )

    # Уведомляем администраторов только после успешной записи события в БД.
    if bot:
        action = "подписался на канал" if event_type == "subscribed" else "отписался от канала"
        username_line = f"\nTelegram: @{member.username}" if member.username else ""
        notification = (
            ("🟢 Новая подписка" if event_type == "subscribed" else "🔴 Отписка от канала")
            + f"\n\nИмя: {member.full_name}"
            + username_line
            + f"\nTelegram ID: {member.id}"
            + f"\nДействие: {action}"
            + f"\nКанал: @{event_username or configured_username}"
            + f"\nВремя: {event_at.astimezone(TIMEZONE).strftime('%d.%m.%Y %H:%M:%S')} (МСК)"
        )
        for admin_id in admin_ids():
            try:
                await bot.send_message(int(admin_id), notification)
            except Exception as error:
                print(f"Membership notification failed for admin {admin_id}: {error}")


# ---------------------------------------------------------
# TELEGRAM AUTHENTICATION
# ---------------------------------------------------------


def verify_telegram_data(init_data):
    print(
        "AUTH INPUT CHECK:",
        "BOT_TOKEN_SET" if BOT_TOKEN else "BOT_TOKEN_MISSING",
        "INIT_DATA_LENGTH:",
        len(init_data or "")
    )

    if not BOT_TOKEN or not init_data:
        raise HTTPException(
            status_code=401,
            detail="Telegram authentication required",
        )

    try:
        values = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = values.pop("hash", None)

        if not received_hash:
            raise ValueError("Missing hash")

        data_check_string = "\n".join(
            f"{key}={value}"
            for key, value in sorted(values.items())
        )

        secret_key = hmac.new(
            b"WebAppData",
            BOT_TOKEN.encode(),
            hashlib.sha256,
        ).digest()

        calculated_hash = hmac.new(
            secret_key,
            data_check_string.encode(),
            hashlib.sha256,
        ).hexdigest()

        if not hmac.compare_digest(calculated_hash, received_hash):
            raise ValueError("Invalid hash")

        auth_date = int(values["auth_date"])

        if auth_date > time.time() + 60 or time.time() - auth_date > 86400:
            raise ValueError("Expired or invalid auth data")

        return json.loads(values["user"])

    except HTTPException:
        raise

    except Exception as error:
        print(
            "TELEGRAM AUTH ERROR:",
            type(error).__name__,
            str(error)
        )

        raise HTTPException(
            status_code=401,
            detail="Invalid Telegram authentication",
        )




# ---------------------------------------------------------
# REQUEST MODELS
# ---------------------------------------------------------

class SpinRequest(BaseModel):
    init_data: str


class AdminRequest(BaseModel):
    init_data: str


class RedeemRequest(BaseModel):
    init_data: str
    participant_telegram_id: int


class BookingRequest(BaseModel):
    init_data: str
    slot_id: int
    services: list[dict]


class AdminSlotRequest(BaseModel):
    init_data: str
    starts_at: str
    duration_hours: int


class AdminCalendarRequest(BaseModel):
    init_data: str
    year: int
    month: int


class AdminAppointmentStatusRequest(BaseModel):
    init_data: str
    appointment_id: int
    status: str


class AdminCancelSlotRequest(BaseModel):
    init_data: str
    slot_id: int


class AdminServiceSaveRequest(BaseModel):
    init_data: str
    name: str
    pricing_type: str
    pricing: dict
    code: str | None = None
    description: str = ""
    sort_order: int = 0
    is_active: bool = True


class AdminServiceToggleRequest(BaseModel):
    init_data: str
    code: str
    is_active: bool


class WheelSaveRequest(BaseModel):
    init_data: str
    prizes: list[dict]


class AdminSettingsSaveRequest(BaseModel):
    init_data: str
    wheel_enabled: bool | None = None
    wheel_background: str | None = None
    app_background: str | None = None
    wheel_text_color: str | None = None


class AdminCreateAppointmentRequest(BaseModel):
    init_data: str
    telegram_id: int
    slot_id: int
    services: list[dict]
    client_name: str | None = None
    username: str | None = None
    notes: str | None = None
    status: str = "confirmed"


class AdminDeleteAppointmentRequest(BaseModel):
    init_data: str
    appointment_id: int


class AdminPaymentRequest(BaseModel):
    init_data: str
    appointment_id: int
    actual_amount: int
    discount_amount: int = 0
    notes: str | None = None
class AdminRedeemBonusesRequest(BaseModel):
    init_data: str
    appointment_id: int
    bonus_amount: int

class AdminClientSearchRequest(BaseModel):
    init_data: str
    query: str


class AdminClientsListRequest(BaseModel):
    init_data: str


class AdminClientHistoryRequest(BaseModel):
    init_data: str
    telegram_id: int


class AdminCoinAdjustRequest(BaseModel):
    init_data: str
    telegram_id: int
    amount: int
    reason: str


class AdminRequestDecision(BaseModel):
    init_data: str
    request_id: int
    approve: bool


class AdminRequestsList(BaseModel):
    init_data: str
    status: str | None = "pending"


class AdminStatsRequest(BaseModel):
    init_data: str
    year: int | None = None
    month: int | None = None


class ClientAppointmentRequest(BaseModel):
    init_data: str
    appointment_id: int
    request_type: str
    requested_starts_at: str | None = None


class ClientBonusRequest(BaseModel):
    init_data: str
    appointment_id: int
    bonus_amount: int


class ClientMarketingConsentRequest(BaseModel):
    init_data: str
    consent: bool


class AdminMarketingListRequest(BaseModel):
    init_data: str
    consent: bool = True


# ---------------------------------------------------------
# DATABASE: WHEEL AND APP SETTINGS
# ---------------------------------------------------------

def init_wheel_db():
    print("WHEEL DEFAULT CHECK:", repr(DEFAULT_WHEEL_PRIZES[0]["name"]))
    if not DATABASE_URL:
        return

    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS wheel_prizes (
                sector_index INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                code TEXT NOT NULL,
                weight INTEGER NOT NULL DEFAULT 0,
                max_wins INTEGER,
                is_active BOOLEAN NOT NULL DEFAULT FALSE,
                color TEXT NOT NULL DEFAULT '#D9B56D',
                updated_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)

        conn.execute("""
            ALTER TABLE participants
            ADD COLUMN IF NOT EXISTS prize_sector_id INTEGER
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS app_settings (
                setting_key TEXT PRIMARY KEY,
                setting_value JSONB NOT NULL,
                updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)

        
        # Добавляем стандартные призы, не перезаписывая существующие.
        for prize in DEFAULT_WHEEL_PRIZES:
            conn.execute("""
                INSERT INTO wheel_prizes (
                    sector_index, name, code, weight,
                    max_wins, is_active, color
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (sector_index) DO NOTHING
            """, (
                prize["sector_index"],
                prize["name"],
                prize["code"],
                prize["weight"],
                prize["max_wins"],
                prize["is_active"],
                prize["color"],
            ))

        

        # Однократное обновление колеса до 12 секторов.
        migration_key = "wheel_12_prizes_v1"

        migration_done = conn.execute("""
            SELECT 1
            FROM app_settings
            WHERE setting_key = %s
        """, (migration_key,)).fetchone()

        if not migration_done:
            for prize in DEFAULT_WHEEL_PRIZES:
                conn.execute("""
                    UPDATE wheel_prizes
                    SET name = %s,
                        code = %s,
                        weight = %s,
                        max_wins = %s,
                        is_active = %s,
                        color = %s,
                        updated_at = NOW()
                    WHERE sector_index = %s
                """, (
                    prize["name"],
                    prize["code"],
                    prize["weight"],
                    prize["max_wins"],
                    prize["is_active"],
                    prize["color"],
                    prize["sector_index"],
                ))

            conn.execute("""
                INSERT INTO app_settings (
                    setting_key, setting_value
                )
                VALUES (%s, 'true'::jsonb)
                ON CONFLICT (setting_key) DO NOTHING
            """, (migration_key,))

        # Однократная миграция цветов секторов к актуальному стилю Dark Luxury Violet.
        # Не меняет названия, веса, активность, лимиты или уже выданные призы.
        color_migration_key = "wheel_dark_luxury_violet_v1"
        color_migration_done = conn.execute(
            "SELECT 1 FROM app_settings WHERE setting_key = %s",
            (color_migration_key,),
        ).fetchone()
        if not color_migration_done:
            dark_luxury_colors = ("#241A30", "#30213D", "#3B2A4B", "#49365A")
            for sector_index in range(1, 13):
                conn.execute(
                    "UPDATE wheel_prizes SET color = %s, updated_at = NOW() WHERE sector_index = %s",
                    (dark_luxury_colors[(sector_index - 1) % len(dark_luxury_colors)], sector_index),
                )
            conn.execute(
                "INSERT INTO app_settings (setting_key, setting_value) VALUES (%s, 'true'::jsonb) ON CONFLICT (setting_key) DO NOTHING",
                (color_migration_key,),
            )

        # Добавляем настройки приложения, если их ещё нет.
        for key, value in DEFAULT_APP_SETTINGS.items():
            conn.execute("""
                INSERT INTO app_settings (
                    setting_key, setting_value
                )
                VALUES (%s, %s::jsonb)
                ON CONFLICT (setting_key) DO NOTHING
            """, (key, json.dumps(value)))

        # Связываем старые выигрыши с номерами секторов.
        conn.execute("""
            UPDATE participants p
            SET prize_sector_id = w.sector_index
            FROM wheel_prizes w
            WHERE p.prize = w.name
              AND p.prize_sector_id IS NULL
        """)





def get_app_settings():
    settings = dict(DEFAULT_APP_SETTINGS)

    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute("""
            SELECT setting_key, setting_value
            FROM app_settings
        """).fetchall()

    for key, value in rows:
        if key in settings:
            settings[key] = value

    return settings


def get_public_wheel_config():
    settings = get_app_settings()

    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute("""
            SELECT sector_index, name, color, is_active
            FROM wheel_prizes
            WHERE is_active = TRUE
            ORDER BY sector_index
        """).fetchall()

    return {
        **settings,
        "sectors": [
            {
                "sector_index": row[0],
                "name": row[1],
                "color": row[2],
                "is_active": row[3],
            }
            for row in rows
        ],
    }


def valid_hex_color(value):
    return (
        isinstance(value, str)
        and re.fullmatch(r"#[0-9a-fA-F]{6}", value) is not None
    )


# ---------------------------------------------------------
# НАПОМИНАНИЯ
# ---------------------------------------------------------

async def reminder_worker():
    while True:
        try:
            if bot and DATABASE_URL:
                reminders = get_due_reminders()
                for item in reminders:
                    starts_at = item["starts_at"]
                    if starts_at.tzinfo is None:
                        starts_at = starts_at.replace(tzinfo=ZoneInfo("UTC"))
                    local_time = starts_at.astimezone(TIMEZONE)
                    formatted = local_time.strftime("%d.%m.%Y в %H:%M")

                    if item["reminder_type"] == "24h":
                        message = (
                            "💛 Напоминаем о твоей записи "
                            "в ANDREEVA HAIR LAB завтра!\n\n"
                            f"Дата и время: {formatted}\n"
                            f"Продолжительность: {item['duration_hours']} ч.\n\n"
                            "Будем ждать тебя! ✨"
                        )
                    else:
                        message = (
                            "✨ Уже совсем скоро увидимся в "
                            "ANDREEVA HAIR LAB!\n\n"
                            f"Твоя запись сегодня: {formatted}\n\n"
                            "До встречи! 💛"
                        )

                    sent = await notify_appointment(
                        item["telegram_id"], message
                    )
                    if sent:
                        mark_reminder_sent(
                            item["appointment_id"],
                            item["reminder_type"],
                        )
        except asyncio.CancelledError:
            raise
        except Exception as error:
            print(f"Reminder worker error: {error}")

        await asyncio.sleep(60)


# ---------------------------------------------------------
# LIFESPAN
# ---------------------------------------------------------

@asynccontextmanager
async def lifespan(app):
    print("LIFESPAN_DIAGNOSTIC_STARTED", flush=True)
    print("BEFORE_DATABASE_CHECK", flush=True)
    if DATABASE_URL:
        with psycopg.connect(DATABASE_URL) as conn:
            conn.execute("""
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
            """)
            conn.execute("""
                ALTER TABLE participants
                ADD COLUMN IF NOT EXISTS consent_at TIMESTAMPTZ
            """)
            conn.execute("""
                ALTER TABLE participants
                ADD COLUMN IF NOT EXISTS coupon_used BOOLEAN DEFAULT FALSE
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS channel_membership_events (
                    id BIGSERIAL PRIMARY KEY,
                    telegram_id BIGINT NOT NULL,
                    username TEXT,
                    full_name TEXT,
                    event_type TEXT NOT NULL CHECK (event_type IN ('subscribed', 'unsubscribed')),
                    old_status TEXT,
                    new_status TEXT,
                    event_at TIMESTAMPTZ NOT NULL,
                    chat_id BIGINT
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_channel_membership_events_time
                ON channel_membership_events (event_at DESC)
            """)

        init_booking_db()
        init_wheel_db()

        polling_task = None
    reminders_task = None

    try:
        webhook_info = await bot.get_webhook_info()
        print(
            "WEBHOOK_DIAGNOSTIC:",
            {
                "url_is_set": bool(webhook_info.url),
                "pending_updates": webhook_info.pending_update_count,
                "allowed_updates": webhook_info.allowed_updates,
            },
            flush=True,
        )
    except Exception as e:
        print("WEBHOOK_DIAGNOSTIC_ERROR:", type(e).__name__, flush=True)

    print("BEFORE_WEBHOOK_DIAGNOSTIC", flush=True)
    webhook_enabled = os.getenv("TELEGRAM_WEBHOOK_ENABLED", "false").strip().lower() == "true"
    webhook_base_url = os.getenv("TELEGRAM_WEBHOOK_URL", "").strip().rstrip("/")
    if webhook_enabled:
        if not bot or not TELEGRAM_WEBHOOK_SECRET or not webhook_base_url:
            raise RuntimeError(
                "Webhook enabled but BOT_TOKEN, TELEGRAM_WEBHOOK_SECRET or TELEGRAM_WEBHOOK_URL is missing"
            )
        await bot.set_webhook(
            url=f"{webhook_base_url}/telegram/webhook",
            secret_token=TELEGRAM_WEBHOOK_SECRET,
            allowed_updates=dp.resolve_used_update_types(),
            drop_pending_updates=False,
        )
        print("Telegram webhook configured; allowed updates:", dp.resolve_used_update_types())
    else:
        print("Telegram webhook is disabled; no Telegram updates will be consumed by this service")

    try:
        yield
    finally:
        if bot:
            await bot.session.close()


app = FastAPI(
    title="ANDREEVA HAIR LAB",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=os.path.join(ROOT, "static")), name="static")


@app.post("/telegram/webhook")
async def telegram_webhook(request: Request):
    """Принимает Telegram updates. Webhook включается отдельно при миграции."""
    if not bot or not TELEGRAM_WEBHOOK_SECRET:
        raise HTTPException(status_code=503, detail="Telegram webhook is not configured")

    supplied_secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if not hmac.compare_digest(supplied_secret, TELEGRAM_WEBHOOK_SECRET):
        raise HTTPException(status_code=403, detail="Invalid webhook secret")

    try:
        payload = await request.json()
        update = Update.model_validate(payload, context={"bot": bot})
        await dp.feed_update(bot, update)
    except HTTPException:
        raise
    except Exception as error:
        print(f"Telegram webhook error: {error}")
        raise HTTPException(status_code=400, detail="Invalid Telegram update")

    return {"ok": True}


@app.post("/api/admin/membership/events")
async def admin_membership_events(request: AdminRequest):
    require_admin(request.init_data)
    if not DATABASE_URL:
        raise HTTPException(status_code=503, detail="Database is not configured")
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            rows = conn.execute(
                """SELECT e.telegram_id, e.username, e.full_name, e.event_type,
                          e.old_status, e.new_status, e.event_at,
                          latest.event_type AS current_event_type
                   FROM channel_membership_events e
                   LEFT JOIN LATERAL (
                       SELECT event_type FROM channel_membership_events x
                       WHERE x.telegram_id = e.telegram_id AND x.chat_id = e.chat_id
                       ORDER BY event_at DESC, id DESC LIMIT 1
                   ) latest ON TRUE
                   ORDER BY e.event_at DESC, e.id DESC
                   LIMIT 300"""
            ).fetchall()
        events = [{
            "telegram_id": row[0], "username": row[1], "full_name": row[2],
            "event_type": row[3], "old_status": row[4], "new_status": row[5],
            "event_at": row[6].isoformat() if row[6] else None,
            "is_subscribed": row[7] == "subscribed",
        } for row in rows]
        return {"events": events}
    except Exception as error:
        print(f"Membership events query error: {error}")
        raise HTTPException(status_code=500, detail="Не удалось загрузить события подписки")


# ---------------------------------------------------------
# BOOKING API: КЛИЕНТ
# ---------------------------------------------------------

@app.get("/api/booking/slots/{booking_date}")
async def booking_slots(booking_date: str, init_data: str):
    await require_channel_subscription(init_data)
    try:
        selected_date = date.fromisoformat(booking_date)
        return {"slots": get_available_slots(selected_date)}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить свободное время",
        )

@app.get("/api/booking/dates")
async def booking_dates(start_date: str, end_date: str, init_data: str):
    await require_channel_subscription(init_data)
    try:
        selected_start = date.fromisoformat(start_date)
        selected_end = date.fromisoformat(end_date)

        if selected_end < selected_start:
            raise HTTPException(
                status_code=400,
                detail="Конечная дата не может быть раньше начальной",
            )

        return {
            "dates": get_available_dates(selected_start, selected_end)
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить доступные даты",
        )


@app.get("/api/booking/services")
async def booking_services(init_data: str):
    await require_channel_subscription(init_data)
    try:
        return {"services": list_services(active_only=True)}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить услуги",
        )



@app.post("/api/booking/create")
async def booking_create(request: BookingRequest):
    user = await require_channel_subscription(request.init_data)

    try:
        result = create_appointment(
            telegram_id=int(user["id"]),
            client_name=user.get("first_name", ""),
            username=user.get("username"),
            slot_id=request.slot_id,
            services=request.services,
        )

        # Подробная квитанция-заявка клиенту. Статус остаётся pending
        # до подтверждения мастером.
        appointment_info = get_appointment(result["appointment_id"])
        starts_value = appointment_info.get("starts_at") if appointment_info else None
        if starts_value:
            starts_dt = starts_value if isinstance(starts_value, datetime) else datetime.fromisoformat(str(starts_value).replace("Z", "+00:00"))
            if starts_dt.tzinfo is None:
                starts_dt = starts_dt.replace(tzinfo=TIMEZONE)
            starts_local = starts_dt.astimezone(TIMEZONE)
            date_label = starts_local.strftime("%d.%m.%Y")
            time_label = starts_local.strftime("%H:%M")
        else:
            date_label, time_label = "уточняется", "уточняется"
        if result.get("needs_consultation"):
            cost_label = "Определяется после консультации"
        else:
            low = result.get("estimated_min")
            high = result.get("estimated_max")
            if low is not None and high is not None and int(low) != int(high):
                cost_label = f"примерно {int(low):,}–{int(high):,} ₽".replace(",", " ")
            elif low is not None:
                cost_label = f"примерно {int(low):,} ₽".replace(",", " ")
            else:
                cost_label = "уточняется мастером"
        await notify_appointment(
            int(user["id"]),
            "💜 Заявка на запись отправлена!\n\n"
            f"Дата: {date_label}\n"
            f"Время: {time_label} (МСК)\n"
            f"Примерная стоимость: {cost_label}\n"
            "Адрес: Новокузнечихинская, 10\n"
            "Телефон мастера: 8 996 066-69-39\n"
            "Telegram-канал: https://t.me/andreevahairlab\n\n"
            "Мастер подтвердит запись отдельным сообщением."
        )

        if bot:
            for admin_id in admin_ids():
                try:
                    await bot.send_message(
                        int(admin_id),
                        "📅 Новая заявка на запись!\n\n"
                        f"Клиент: {user.get('first_name', 'Не указано')}\n"
                        f"Username: @{user.get('username') or 'не указан'}\n"
                        f"Telegram ID: {user['id']}\n"
                        f"Номер заявки: {result['appointment_id']}\n\n"
                        "Открой админ-панель, чтобы обработать заявку.",
                    )
                except Exception:
                    import traceback
                    traceback.print_exc()

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="Не удалось создать заявку",
        )



@app.post("/api/client/bonuses")
async def client_bonuses(request: AdminRequest):
    user = await require_channel_subscription(request.init_data)
    telegram_id = int(user["id"])
    return {
        "balance": get_bonus_balance(telegram_id),
        "history": get_bonus_history(telegram_id),
    }

@app.post("/api/client/history")
async def client_history(request: AdminRequest):
    user = await require_channel_subscription(request.init_data)
    telegram_id = int(user["id"])

    try:
        return get_client_history(telegram_id)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить историю записей",
        )
@app.post("/api/client/marketing-consent")
async def client_marketing_consent(request: ClientMarketingConsentRequest):
    user = await require_channel_subscription(request.init_data)
    return set_marketing_consent(
        int(user["id"]),
        request.consent,
    )


@app.post("/api/client/appointment-request")
async def client_appointment_request(request: ClientAppointmentRequest):
    user = await require_channel_subscription(request.init_data)
    try:
        result = create_appointment_request(
            appointment_id=request.appointment_id,
            telegram_id=int(user["id"]),
            request_type=request.request_type,
            requested_starts_at=request.requested_starts_at,
        )
        if bot:
            request_label = "отмену" if request.request_type == "cancel" else "перенос"
            for admin_id in admin_ids():
                try:
                    await bot.send_message(
                        int(admin_id),
                        f"🔔 Клиент запросил {request_label} записи.\\n"
                        f"Клиент: {user.get('first_name') or 'Не указано'}\\n"
                        f"Telegram ID: {user['id']}\\n"
                        f"Номер записи: {request.appointment_id}\\n"
                        f"Номер запроса: {result['request_id']}\\n\\n"
                        "Открой админ-панель → Записи и календарь."
                    )
                except Exception:
                    pass
        return result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось отправить запрос",
        )


@app.post("/api/client/bonuses/redeem")
async def client_redeem_bonuses(request: ClientBonusRequest):
    user = await require_channel_subscription(request.init_data)
    try:
        return redeem_bonuses(
            telegram_id=int(user["id"]),
            appointment_id=request.appointment_id,
            bonus_amount=request.bonus_amount,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось списать бонусы",
        )


# ---------------------------------------------------------
# HEALTH CHECK
# ---------------------------------------------------------

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/db-health")
def db_health():
    if not DATABASE_URL:
        return JSONResponse(
            status_code=503,
            content={"status": "database_url_missing"},
        )
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            conn.execute("SELECT 1")
        return {"status": "database_connected"}
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "database_connection_error"},
        )


# ---------------------------------------------------------
# PUBLIC APP CONFIG
# ---------------------------------------------------------


@app.get("/api/wheel/config")
async def wheel_public_config(init_data: str):
    await require_channel_subscription(init_data)
    if not DATABASE_URL:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    try:
        return get_public_wheel_config()
    except Exception:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить настройки колеса"
        )

@app.get("/api/admin/debug-wheel")
async def debug_wheel(init_data: str):
    await require_channel_subscription(init_data)
    if not DATABASE_URL:
        raise HTTPException(status_code=503, detail="Database unavailable")

    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute("""
            SELECT sector_index, name
            FROM wheel_prizes
            ORDER BY sector_index
        """).fetchall()

    return {
        "sectors": [
            {"sector_index": row[0], "name": row[1]}
            for row in rows
        ]
    }

def debug_wheel():
    if not DATABASE_URL:
        raise HTTPException(status_code=503, detail="Database unavailable")

    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute("""
            SELECT sector_index, name
            FROM wheel_prizes
            ORDER BY sector_index
        """).fetchall()

    return {
        "sectors": [
            {"sector_index": row[0], "name": row[1]}
            for row in rows
        ]
    }
    if not DATABASE_URL:
        raise HTTPException(status_code=503, detail="Database unavailable")

    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute("""
            SELECT sector_index, name, color, is_active
            FROM wheel_prizes
            WHERE is_active = TRUE
            ORDER BY sector_index
        """).fetchall()

    settings = get_app_settings()
    return {
        "wheel_enabled": bool(settings["wheel_enabled"]),
        "wheel_background": settings["wheel_background"],
        "app_background": settings["app_background"],
        "wheel_text_color": settings["wheel_text_color"],
        "sectors": [
            {
                "sector_index": row[0],
                "name": row[1],
                "color": row[2],
                "is_active": row[3],
            }
            for row in rows
        ],
    }


# ---------------------------------------------------------
# WHEEL ADMIN
# ---------------------------------------------------------

def wheel_prizes_with_probability(rows):
    active_weight = sum(
        row[3] for row in rows if row[5] and row[3] > 0
    )
    result = []
    for row in rows:
        probability = (
            round(row[3] / active_weight * 100, 2)
            if row[5] and row[3] > 0 and active_weight > 0
            else 0
        )
        result.append({
            "sector_index": row[0],
            "name": row[1],
            "code": row[2],
            "weight": row[3],
            "max_wins": row[4],
            "is_active": row[5],
            "color": row[6],
            "probability": probability,
        })
    return result


def fetch_wheel_prizes():
    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute("""
            SELECT sector_index, name, code, weight,
                   max_wins, is_active, color
            FROM wheel_prizes
            ORDER BY sector_index
        """).fetchall()
    return wheel_prizes_with_probability(rows)


@app.post("/api/admin/wheel/list")
async def admin_wheel_list(request: AdminRequest):
    require_admin(request.init_data)
    return {"prizes": fetch_wheel_prizes()}


@app.post("/api/admin/wheel/save")
async def admin_wheel_save(request: WheelSaveRequest):
    require_admin(request.init_data)
    if not request.prizes:
        raise HTTPException(
            status_code=400,
            detail="Выбери хотя бы один сектор для сохранения",
        )

    prepared = []
    indexes = set()

    for item in request.prizes:
        try:
            index = int(item["sector_index"])
            name = str(item["name"]).strip()
            code = str(item["code"]).strip()
            weight = int(item["weight"])
            max_wins = item.get("max_wins")
            active_value = item["is_active"]
            color = str(item["color"]).strip()
        except (KeyError, TypeError, ValueError):
            raise HTTPException(
                status_code=400,
                detail="Проверь заполнение настроек секторов",
            )

        if index < 1 or index > 12 or index in indexes:
            raise HTTPException(
                status_code=400,
                detail="Номера секторов должны быть от 1 до 12 без повторов",
            )
        indexes.add(index)

        if not name or not code:
            raise HTTPException(
                status_code=400,
                detail="Название и код приза не могут быть пустыми",
            )
        if weight < 0 or weight > 1000000:
            raise HTTPException(
                status_code=400,
                detail="Вес должен быть от 0 до 1000000",
            )
        if not isinstance(active_value, bool):
            raise HTTPException(
                status_code=400,
                detail="Статус сектора должен быть true или false",
            )
        if active_value and weight == 0:
            raise HTTPException(
                status_code=400,
                detail="У активного сектора вес должен быть больше нуля",
            )

        if max_wins in ("", None):
            max_wins = None
        else:
            try:
                max_wins = int(max_wins)
            except (TypeError, ValueError):
                raise HTTPException(
                    status_code=400,
                    detail="Лимит должен быть целым числом",
                )
            if max_wins < 1:
                raise HTTPException(
                    status_code=400,
                    detail="Лимит выигрышей должен быть положительным числом",
                )

        if not valid_hex_color(color):
            raise HTTPException(
                status_code=400,
                detail="Цвет должен быть в формате #RRGGBB",
            )

        prepared.append({
            "sector_index": index,
            "name": name,
            "code": code,
            "weight": weight,
            "max_wins": max_wins,
            "is_active": active_value,
            "color": color,
        })

    with psycopg.connect(DATABASE_URL) as conn:
        for item in prepared:
            result = conn.execute("""
                UPDATE wheel_prizes
                SET name = %s, code = %s, weight = %s,
                    max_wins = %s, is_active = %s, color = %s,
                    updated_at = NOW()
                WHERE sector_index = %s
                RETURNING sector_index
            """, (
                item["name"], item["code"], item["weight"],
                item["max_wins"], item["is_active"], item["color"],
                item["sector_index"],
            )).fetchone()

            if not result:
                raise HTTPException(
                    status_code=404,
                    detail=f"Сектор {item['sector_index']} не найден",
                )

    return {
        "success": True,
        "saved_sectors": sorted(indexes),
        "prizes": fetch_wheel_prizes(),
    }


# ---------------------------------------------------------
# ADMIN: APP SETTINGS
# ---------------------------------------------------------

@app.post("/api/admin/settings")
async def admin_settings(request: AdminRequest):
    require_admin(request.init_data)
    return {"settings": get_app_settings()}


@app.post("/api/admin/settings/save")
async def admin_settings_save(request: AdminSettingsSaveRequest):
    require_admin(request.init_data)
    updates = {}

    if request.wheel_enabled is not None:
        updates["wheel_enabled"] = request.wheel_enabled

    for key, value, error_text in (
        ("wheel_background", request.wheel_background, "Цвет колеса"),
        ("app_background", request.app_background, "Цвет фона приложения"),
        ("wheel_text_color", request.wheel_text_color, "Цвет текста колеса"),
    ):
        if value is not None:
            if not valid_hex_color(value):
                raise HTTPException(
                    status_code=400,
                    detail=f"{error_text} должен быть в формате #RRGGBB",
                )
            updates[key] = value

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="Нет настроек для сохранения",
        )

    with psycopg.connect(DATABASE_URL) as conn:
        for key, value in updates.items():
            conn.execute("""
                INSERT INTO app_settings (
                    setting_key, setting_value, updated_at
                )
                VALUES (%s, %s::jsonb, NOW())
                ON CONFLICT (setting_key) DO UPDATE SET
                    setting_value = EXCLUDED.setting_value,
                    updated_at = NOW()
            """, (key, json.dumps(value)))

    return {"success": True, "settings": get_app_settings()}


# ---------------------------------------------------------
# MINI APP PARTICIPANT REGISTRATION / CONSENT
# ---------------------------------------------------------

@app.post("/api/participant/register")
async def register_mini_app_participant(request: AdminRequest):
    user = verify_telegram_data(request.init_data)
    telegram_id = int(user["id"])

    if not await ensure_channel_subscription(telegram_id):
        return {"registered": False, "subscribed": False, "consent": False}

    first_name = str(user.get("first_name") or "").strip()
    last_name = str(user.get("last_name") or "").strip()
    name = " ".join(part for part in (first_name, last_name) if part) or None
    username = user.get("username")

    if not DATABASE_URL:
        raise HTTPException(status_code=503, detail="Сервис временно недоступен")

    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("""
            INSERT INTO participants (telegram_id, name, username)
            VALUES (%s, %s, %s)
            ON CONFLICT (telegram_id)
            DO UPDATE SET
                name = EXCLUDED.name,
                username = EXCLUDED.username
        """, (telegram_id, name, username))
        participant = conn.execute("""
            SELECT consent_at
            FROM participants
            WHERE telegram_id = %s
        """, (telegram_id,)).fetchone()

    return {"registered": True, "subscribed": True, "consent": bool(participant and participant[0])}


@app.post("/api/participant/access")
async def check_mini_app_access(request: AdminRequest):
    user = verify_telegram_data(request.init_data)
    subscribed = await ensure_channel_subscription(int(user["id"]))
    return {"subscribed": subscribed}


@app.post("/api/participant/consent")
async def accept_mini_app_consent(request: AdminRequest):
    user = await require_channel_subscription(request.init_data)
    telegram_id = int(user["id"])

    if not DATABASE_URL:
        raise HTTPException(status_code=503, detail="Сервис временно недоступен")

    with psycopg.connect(DATABASE_URL) as conn:
        participant = conn.execute("""
            SELECT telegram_id
            FROM participants
            WHERE telegram_id = %s
            FOR UPDATE
        """, (telegram_id,)).fetchone()

        if not participant:
            raise HTTPException(
                status_code=404,
                detail="Сначала открой приложение через Telegram",
            )

        conn.execute("""
            UPDATE participants
            SET consent_at = COALESCE(consent_at, NOW())
            WHERE telegram_id = %s
        """, (telegram_id,))

    return {"success": True, "consent": True}


# ---------------------------------------------------------
# SPIN
# ---------------------------------------------------------


@app.post("/api/spin")
async def spin(request: SpinRequest):
    user = await require_channel_subscription(request.init_data)
    telegram_id = int(user["id"])

    # Сначала проверяем участника и наличие ранее выданного приза.
    with psycopg.connect(DATABASE_URL) as conn:
        participant = conn.execute("""
            SELECT name, username, prize, code,
                   consent_at, prize_sector_id
            FROM participants
            WHERE telegram_id = %s
        """, (telegram_id,)).fetchone()

    if not participant:
        raise HTTPException(
            status_code=403,
            detail="Start the bot first",
        )

    name, username, old_prize, old_code, consent_at, old_sector = participant

    if not consent_at:
        raise HTTPException(status_code=403, detail="Consent required")

    # Уже выданный приз сохраняется, даже если человек отписался.
    if old_prize:
        return {
            "prize": old_prize,
            "code": old_code,
            "sector_index": old_sector,
            "already_played": True,
        }

    # Повторно проверяем участника под блокировкой,
    # чтобы исключить повторную выдачу при одновременных запросах.
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("SELECT pg_advisory_xact_lock(847291)")

        participant = conn.execute("""
            SELECT name, username, prize, code,
                   consent_at, prize_sector_id
            FROM participants
            WHERE telegram_id = %s
            FOR UPDATE
        """, (telegram_id,)).fetchone()

        if not participant:
            raise HTTPException(
                status_code=403,
                detail="Start the bot first",
            )

        name, username, old_prize, old_code, consent_at, old_sector = participant

        if not consent_at:
            raise HTTPException(status_code=403, detail="Consent required")

        if old_prize:
            return {
                "prize": old_prize,
                "code": old_code,
                "sector_index": old_sector,
                "already_played": True,
            }

        settings = get_app_settings()
        if not settings["wheel_enabled"]:
            raise HTTPException(
                status_code=403,
                detail="Колесо подарков сейчас отключено",
            )

        available = conn.execute("""
            SELECT w.sector_index, w.name, w.code, w.weight
            FROM wheel_prizes w
            WHERE w.is_active = TRUE
              AND w.weight > 0
              AND (
                  w.max_wins IS NULL
                  OR (
                      SELECT COUNT(*)
                      FROM participants p
                      WHERE p.prize_sector_id = w.sector_index
                  ) < w.max_wins
              )
            ORDER BY w.sector_index
        """).fetchall()

        if not available:
            raise HTTPException(
                status_code=503,
                detail="Сейчас нет доступных призов. Попробуй позже.",
            )

        selected = random.choices(
            available,
            weights=[row[3] for row in available],
            k=1,
        )[0]

        sector_index, prize_name, prize_code = selected[:3]

        conn.execute("""
            UPDATE participants
            SET prize = %s, code = %s, prize_sector_id = %s
            WHERE telegram_id = %s
        """, (prize_name, prize_code, sector_index, telegram_id))

        # Денежный купон сразу конвертируется в коины один раз,
        # в той же транзакции, что и фиксация выигрыша.
        money_match = re.search(
            r"(?:купон|сертификат).*?(\d[\d\s]*)\s*(?:₽|руб)",
            str(prize_name),
            flags=re.IGNORECASE,
        )
        coin_credit = 0
        if money_match:
            try:
                coin_credit = int(re.sub(r"\D", "", money_match.group(1)))
            except (TypeError, ValueError):
                coin_credit = 0
        if coin_credit > 0:
            conn.execute("""
                INSERT INTO bonus_transactions
                    (telegram_id, amount, transaction_type, description, expires_at)
                VALUES (%s, %s, 'earn', %s, NULL)
            """, (
                telegram_id,
                coin_credit,
                f"Выигрыш в колесе: {prize_name}",
            ))

    if bot:
        for admin_id in admin_ids():
            try:
                await bot.send_message(
                    int(admin_id),
                    "🎉 Новый участник колеса!\n\n"
                    f"Имя: {name or 'Не указано'}\n"
                    f"Telegram: @{username or 'не указан'}\n"
                    f"Приз: {prize_name}\n"
                    f"Код: {prize_code}\n"
                    f"Сектор: {sector_index}",
                )
            except Exception:
                pass

    if coin_credit > 0:
        if bot:
            try:
                new_balance = get_bonus_balance(telegram_id)
                await notify_appointment(
                    telegram_id,
                    f"🎉 Поздравляем с выигрышем!\\n\\n"
                    f"{prize_name}\\n"
                    f"💎 На баланс сразу зачислено: {coin_credit} коинов.\\n"
                    f"Текущий баланс: {new_balance} коинов.\\n\\n"
                    "Коины можно использовать для скидки на услуги."
                )
            except Exception:
                pass

    return {
        "prize": prize_name,
        "code": prize_code,
        "sector_index": sector_index,
        "already_played": False,
        "coin_credit": coin_credit,
    }



# ---------------------------------------------------------
# PRIVACY AND MAIN PAGE
# ---------------------------------------------------------

@app.get("/privacy")
def privacy():
    return {
        "notice": (
            "Предварительное уведомление ANDREEVA HAIR LAB. "
            "Используются Telegram ID, имя и username для организации "
            "участия и учёта выигрышей. Телефон предоставляется добровольно. "
            "По вопросам: @nastaybluu и @emldzhan. До публичного запуска "
            "необходимо дополнить сведения о юридическом операторе "
            "и сроках хранения данных."
        )
    }


@app.get("/admin", response_class=HTMLResponse)
def admin_page():
    admin_html_path = os.path.join(ROOT, "static", "admin.html")

    if not os.path.isfile(admin_html_path):
        raise HTTPException(
            status_code=404,
            detail="Файл панели администратора не найден в static/admin.html",
        )

    with open(admin_html_path, "r", encoding="utf-8") as file:
        return HTMLResponse(content=file.read())


@app.get("/")
def index():
    html_path = os.path.join(ROOT, "static", "index.html")

    with open(html_path, "r", encoding="utf-8") as file:
        html = file.read()

    return HTMLResponse(content=html)

# ---------------------------------------------------------
# ADMIN: SERVICE CATALOG
# ---------------------------------------------------------

@app.post("/api/admin/services/list")
async def admin_services_list(request: AdminRequest):
    require_admin(request.init_data)
    try:
        return {"services": list_services(active_only=False)}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить каталог услуг",
        )


@app.post("/api/admin/services/save")
async def admin_services_save(request: AdminServiceSaveRequest):
    require_admin(request.init_data)
    try:
        service = save_service(
            code=request.code,
            name=request.name,
            description=request.description,
            pricing_type=request.pricing_type,
            pricing=request.pricing,
            sort_order=request.sort_order,
            is_active=request.is_active,
        )
        return {"success": True, "service": service}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось сохранить услугу",
        )


@app.post("/api/admin/services/toggle")
async def admin_services_toggle(request: AdminServiceToggleRequest):
    require_admin(request.init_data)
    try:
        return {
            "success": True,
            "service": set_service_active(
                request.code,
                request.is_active,
            ),
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось изменить статус услуги",
        )


# ---------------------------------------------------------
# ADMIN: PARTICIPANTS AND WHEEL STATISTICS
# ---------------------------------------------------------

@app.post("/api/admin/participants")
async def admin_participants(request: AdminRequest):
    require_admin(request.init_data)
    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute("""
            SELECT telegram_id, name, username, prize,
                   code, created_at, coupon_used
            FROM participants
            WHERE prize IS NOT NULL
            ORDER BY created_at DESC
        """).fetchall()

    return {
        "participants": [
            {
                "telegram_id": row[0],
                "name": row[1],
                "username": row[2],
                "prize": row[3],
                "code": row[4],
                "created_at": row[5].isoformat() if row[5] else None,
                "coupon_used": row[6],
            }
            for row in rows
        ]
    }


@app.post("/api/admin/stats")
async def admin_stats(request: AdminStatsRequest):
    require_admin(request.init_data)

    with psycopg.connect(DATABASE_URL) as conn:
        total = conn.execute(
            "SELECT COUNT(*) FROM participants"
        ).fetchone()[0]
        winners = conn.execute(
            "SELECT COUNT(*) FROM participants WHERE prize IS NOT NULL"
        ).fetchone()[0]
        unused = conn.execute("""
            SELECT COUNT(*) FROM participants
            WHERE prize IS NOT NULL AND coupon_used = FALSE
        """).fetchone()[0]
        used = conn.execute("""
            SELECT COUNT(*) FROM participants
            WHERE prize IS NOT NULL AND coupon_used = TRUE
        """).fetchone()[0]
        prizes = conn.execute("""
            SELECT prize, COUNT(*)
            FROM participants
            WHERE prize IS NOT NULL
            GROUP BY prize
            ORDER BY prize
        """).fetchall()

    booking_stats = get_booking_stats(request.year, request.month)

    return {
        "total_participants": total,
        "winners": winners,
        "unused_coupons": unused,
        "used_coupons": used,
        "prizes": [
            {"name": row[0], "count": row[1]}
            for row in prizes
        ],
        "total_bookings": (
            booking_stats["confirmed"]
            + booking_stats["attended"]
            + booking_stats["no_show"]
            + booking_stats["pending"]
        ),
        "confirmed_bookings": booking_stats["confirmed"],
        "attended_bookings": booking_stats["attended"],
        "no_show_bookings": booking_stats["no_show"],
        "pending_bookings": booking_stats["pending"],
        "revenue": booking_stats["revenue"],
    }


@app.post("/api/admin/redeem")
async def redeem_coupon(request: RedeemRequest):
    require_admin(request.init_data)
    with psycopg.connect(DATABASE_URL) as conn:
        result = conn.execute("""
            UPDATE participants
            SET coupon_used = TRUE
            WHERE telegram_id = %s
              AND prize IS NOT NULL
              AND coupon_used = FALSE
            RETURNING telegram_id
        """, (request.participant_telegram_id,)).fetchone()

    if not result:
        raise HTTPException(
            status_code=400,
            detail="Купон уже использован или участница не найдена",
        )
    return {"status": "redeemed"}


# ---------------------------------------------------------
# ADMIN: BOOKING CALENDAR AND SLOTS
# ---------------------------------------------------------

@app.post("/api/admin/calendar")
async def admin_calendar(request: AdminCalendarRequest):
    require_admin(request.init_data)
    try:
        return get_admin_calendar(request.year, request.month)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить календарь",
        )


@app.post("/api/admin/slots")
async def admin_create_slot(request: AdminSlotRequest):
    require_admin(request.init_data)
    try:
        slot = create_booking_slot(
            request.starts_at,
            request.duration_hours,
            allow_overlap=True,
        )
        return {"success": True, "slot": slot}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail="Не удалось создать окно",
        )


@app.post("/api/admin/slots/cancel")
async def admin_cancel_slot(request: AdminCancelSlotRequest):
    require_admin(request.init_data)
    try:
        return cancel_booking_slot(request.slot_id)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось отменить окно",
        )


# ---------------------------------------------------------
# ADMIN: APPOINTMENTS
# ---------------------------------------------------------

@app.post("/api/admin/appointments/create")
async def admin_create_appointment(request: AdminCreateAppointmentRequest):
    require_admin(request.init_data)

    if request.status not in ("pending", "confirmed"):
        raise HTTPException(
            status_code=400,
            detail="Начальный статус может быть pending или confirmed",
        )

    try:
        client_name = request.client_name
        username = request.username

        if not client_name:
            with psycopg.connect(DATABASE_URL) as conn:
                participant = conn.execute("""
                    SELECT name, username
                    FROM participants
                    WHERE telegram_id = %s
                """, (request.telegram_id,)).fetchone()
            if participant:
                client_name = participant[0]
                username = username or participant[1]

        result = create_admin_appointment(
            telegram_id=request.telegram_id,
            client_name=client_name or "Клиент",
            username=username,
            slot_id=request.slot_id,
            services=request.services,
            notes=request.notes,
            status=request.status,
        )

        await notify_appointment(
            request.telegram_id,
            "💛 Для тебя создана запись в ANDREEVA HAIR LAB. "
            "Подробности можно уточнить у мастера.",
        )
        return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось создать запись",
        )


@app.post("/api/admin/appointments/delete")
async def admin_delete_appointment(request: AdminDeleteAppointmentRequest):
    require_admin(request.init_data)
    try:
        appointment = get_appointment(request.appointment_id)
        if not appointment:
            raise HTTPException(status_code=404, detail="Запись не найдена")

        result = delete_appointment(request.appointment_id)
        await notify_appointment(
            appointment["telegram_id"],
            "Твоя запись в ANDREEVA HAIR LAB была удалена администратором. "
            "Если это ошибка, пожалуйста, свяжись с мастером.",
        )
        return result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))



@app.post("/api/admin/appointments/payment")
async def admin_appointment_payment(request: AdminPaymentRequest):
    require_admin(request.init_data)
    try:
        result = update_appointment_payment(
            appointment_id=request.appointment_id,
            actual_amount=request.actual_amount,
            discount_amount=request.discount_amount,
            notes=request.notes,
        )
        return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось сохранить оплату",
        )


@app.post("/api/admin/appointments/redeem-bonuses")
async def admin_redeem_appointment_bonuses(
    request: AdminRedeemBonusesRequest
):
    require_admin(request.init_data)

    try:
        result = redeem_bonuses(
            appointment_id=request.appointment_id,
            bonus_amount=request.bonus_amount,
        )
        return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось списать коины",
        )






@app.post("/api/admin/appointments/get")
async def admin_get_appointment(request: AdminDeleteAppointmentRequest):
    require_admin(request.init_data)

    appointment = get_appointment(request.appointment_id)

    if not appointment:
        raise HTTPException(status_code=404, detail="Запись не найдена")

    telegram_id = appointment.get("telegram_id")

    appointment["bonus_balance"] = (
        get_bonus_balance(telegram_id) if telegram_id else 0
    )

    return {"appointment": appointment}

@app.post("/api/admin/appointments/status")
async def admin_update_appointment(request: AdminAppointmentStatusRequest):
    require_admin(request.init_data)
    try:
        result = update_appointment_status(
            request.appointment_id,
            request.status,
        )

        appointment = get_appointment(request.appointment_id)
        if appointment and request.status in (
            "confirmed", "rejected", "cancelled", "attended", "no_show"
        ):
            messages = {
                "confirmed": (
                    "💛 Твоя запись подтверждена! "
                    "Ждём тебя в ANDREEVA HAIR LAB."
                ),
                "rejected": (
                    "К сожалению, мастер не смог подтвердить "
                    "это время. Пожалуйста, выбери другое."
                ),
                "cancelled": "Твоя запись отменена.",
                "attended": "Спасибо за визит в ANDREEVA HAIR LAB! 💛",
                "no_show": (
                    "Мы не увидели тебя на записи. "
                    "Если хочешь записаться снова, будем рады помочь."
                ),
            }
            await notify_appointment(
                appointment["telegram_id"],
                messages[request.status],
            )
        return result

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось изменить статус записи",
        )


# ---------------------------------------------------------
# ADMIN: CLIENTS, HISTORY, REQUESTS, BONUSES
# ---------------------------------------------------------

@app.post("/api/admin/clients/list")
async def admin_clients_list(request: AdminClientsListRequest):
    require_admin(request.init_data)
    try:
        return {"clients": list_clients()}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить список клиентов",
        )


@app.post("/api/admin/clients/search")
async def admin_clients_search(request: AdminClientSearchRequest):
    require_admin(request.init_data)
    try:
        return {"clients": search_clients(request.query)}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось выполнить поиск клиентов",
        )


@app.post("/api/admin/clients/history")
async def admin_client_history(request: AdminClientHistoryRequest):
    require_admin(request.init_data)
    try:
        return get_client_history(request.telegram_id)
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить историю клиента",
        )


@app.post("/api/admin/coins/clients")
async def admin_coins_clients(request: AdminClientsListRequest):
    require_admin(request.init_data)
    try:
        clients = list_clients(limit=500)
        result = []
        for client in clients:
            item = dict(client)
            item["bonus_balance"] = get_bonus_balance(item["telegram_id"])
            result.append(item)
        return {"clients": result}
    except Exception:
        raise HTTPException(status_code=500, detail="Не удалось загрузить балансы коинов")


@app.post("/api/admin/coins/adjust")
async def admin_coins_adjust(request: AdminCoinAdjustRequest):
    admin = require_admin(request.init_data)
    amount = int(request.amount)
    reason = str(request.reason or "").strip()[:300]
    if amount == 0:
        raise HTTPException(status_code=400, detail="Укажи ненулевое изменение")
    if not reason:
        raise HTTPException(status_code=400, detail="Укажи причину изменения")
    if abs(amount) > 100000:
        raise HTTPException(status_code=400, detail="Слишком большое изменение")
    telegram_id = int(request.telegram_id)
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            conn.execute("SELECT pg_advisory_xact_lock(%s)", (telegram_id,))
            cur = conn.cursor()
            cur.execute("""
                SELECT COALESCE(SUM(
                    GREATEST(e.amount - COALESCE((
                        SELECT SUM(ABS(r.amount)) FROM bonus_transactions r
                        WHERE r.transaction_type='redeem'
                          AND r.source_transaction_id=e.id
                    ),0),0)
                ),0)
                FROM bonus_transactions e
                WHERE e.telegram_id=%s AND e.transaction_type='earn'
                  AND (e.expires_at IS NULL OR e.expires_at > NOW())
            """, (telegram_id,))
            earned = int(cur.fetchone()[0] or 0)
            cur.execute("""
                SELECT COALESCE(SUM(ABS(amount)),0)
                FROM bonus_transactions
                WHERE telegram_id=%s AND transaction_type='redeem'
                  AND source_transaction_id IS NULL
            """, (telegram_id,))
            balance = max(0, earned - int(cur.fetchone()[0] or 0))
            if amount < 0 and abs(amount) > balance:
                raise HTTPException(status_code=400, detail=f"Недостаточно коинов. Баланс: {balance}")
            cur.execute("""
                INSERT INTO bonus_transactions
                    (telegram_id, amount, transaction_type, description, expires_at)
                VALUES (%s,%s,%s,%s,NULL)
            """, (
                telegram_id, abs(amount), "earn" if amount > 0 else "redeem",
                f"Ручная корректировка администратором {admin.get('id')}: {reason}"
            ))
            new_balance = balance + amount
        notification_sent = False
        if bot:
            sign = "+" if amount > 0 else ""
            notification_sent = await notify_appointment(
                telegram_id,
                f"💎 Изменение баланса коинов\n\n"
                f"Изменение: {sign}{amount} коинов\n"
                f"Причина: {reason}\n"
                f"Новый баланс: {new_balance} коинов"
            )
        return {
            "success": True,
            "balance": new_balance,
            "change": amount,
            "notification_sent": notification_sent,
        }
    except HTTPException:
        raise
    except Exception:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Не удалось изменить баланс коинов")


@app.post("/api/admin/requests/list")
async def admin_requests_list(request: AdminRequestsList):
    require_admin(request.init_data)
    try:
        return {
            "requests": list_appointment_requests(request.status)
        }
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить запросы",
        )


@app.post("/api/admin/requests/decide")
async def admin_requests_decide(request: AdminRequestDecision):
    require_admin(request.init_data)
    try:
        result = decide_appointment_request(
            request.request_id,
            request.approve,
        )

        with psycopg.connect(DATABASE_URL) as conn:
            row = conn.execute("""
                SELECT telegram_id, request_type, appointment_id
                FROM appointment_requests
                WHERE id = %s
            """, (request.request_id,)).fetchone()

        if row:
            telegram_id, request_type, appointment_id = row
            if result["status"] != "approved":
                message = (
                    "Твой запрос на изменение записи не был одобрен. "
                    "Пожалуйста, свяжись с мастером."
                )
            elif request_type == "cancel":
                message = "Твоя запись отменена по запросу. Будем рады видеть тебя снова! 💜"
            else:
                updated = get_appointment(appointment_id)
                starts = updated.get("starts_at") if updated else None
                if starts:
                    starts_dt = starts if isinstance(starts, datetime) else datetime.fromisoformat(str(starts).replace("Z", "+00:00"))
                    if starts_dt.tzinfo is None:
                        starts_dt = starts_dt.replace(tzinfo=TIMEZONE)
                    starts_dt = starts_dt.astimezone(TIMEZONE)
                    date_text = starts_dt.strftime("%d.%m.%Y")
                    time_text = starts_dt.strftime("%H:%M")
                else:
                    date_text, time_text = "уточняется", "уточняется"
                message = (
                    "💜 Твоя запись перенесена!\\n\\n"
                    f"Дата: {date_text}\\nВремя: {time_text} (МСК)\\n"
                    "Адрес: Новокузнечихинская, 10\\n"
                    "Телефон мастера: 8 996 066-69-39\\n"
                    "Telegram-канал: https://t.me/andreevahairlab"
                )
            await notify_appointment(telegram_id, message)

        return result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось обработать запрос",
        )


@app.post("/api/admin/clients/marketing")
async def admin_marketing_list(request: AdminMarketingListRequest):
    require_admin(request.init_data)
    try:
        return {
            "clients": list_marketing_consents(request.consent)
        }
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить список согласий",
        )


@app.post("/api/admin/clients/marketing/update")
async def admin_marketing_update(request: ClientMarketingConsentRequest):
    require_admin(request.init_data)
    try:
        raise HTTPException(
            status_code=400,
            detail="Для изменения согласия используйте клиентский endpoint",
        )
    except HTTPException:
        raise


# ---------------------------------------------------------
# ADMIN BOT COMMAND
# ---------------------------------------------------------

@router.message(Command("admin"))
async def admin_command(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("Доступ запрещён.")
        return

    keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="Открыть админ-панель 🔐",
            web_app=WebAppInfo(url=WEBAPP_URL + "admin"),
        )
    ]])
    await message.answer(
        "Панель управления ANDREEVA HAIR LAB 💜",
        reply_markup=keyboard,
    )


@app.get("/admin")
def admin_page():
    return FileResponse(
        os.path.join(ROOT, "static", "admin.html")
    )
