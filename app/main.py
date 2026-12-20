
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
from psycopg.rows import dict_row
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup,
    InlineKeyboardButton, WebAppInfo, ChatMemberUpdated,
)
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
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
    update_appointment_duration,
    delete_appointment,
    update_appointment_payment,
    get_appointment,
    search_clients,
    get_client_history,
    get_bonus_balance,
    get_bonus_history,
    monetary_coupon_coins,
    adjust_client_bonuses,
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
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://graceful-sparkle-production-573e5804.up.railway.app/").rstrip("/") + "/"
TIMEZONE = ZoneInfo("Europe/Moscow")

DEFAULT_WHEEL_PRIZES = [
    {"sector_index": 1, "name": "Купон на 500 ₽", "code": "ЗОЛОТО500", "weight": 12, "max_wins": None, "is_active": True, "color": "#D9B56D"},
    {"sector_index": 2, "name": "Купон на 1 000 ₽", "code": "ЛЕПЕСТОК1000", "weight": 6, "max_wins": None, "is_active": True, "color": "#8C6BB1"},
    {"sector_index": 3, "name": "Холодный уход", "code": "ШЁЛК", "weight": 12, "max_wins": None, "is_active": True, "color": "#D9B56D"},
    {"sector_index": 4, "name": "Скидка 10%", "code": "КОМЕТА10", "weight": 12, "max_wins": None, "is_active": True, "color": "#8C6BB1"},
    {"sector_index": 5, "name": "Скидка 15%", "code": "ЖЕМЧУГ15", "weight": 7, "max_wins": None, "is_active": True, "color": "#D9B56D"},
    {"sector_index": 6, "name": "Скидка 20%", "code": "МАГИЯ20", "weight": 6, "max_wins": None, "is_active": True, "color": "#8C6BB1"},
    {"sector_index": 7, "name": "Бесплатная услуга", "code": "БЕСПЛАТНАЯУСЛУГА", "weight": 1, "max_wins": None, "is_active": True, "color": "#D9B56D"},
    {"sector_index": 8, "name": "Шампунь Tefia", "code": "TEFIAШАМПУНЬ", "weight": 6, "max_wins": None, "is_active": True, "color": "#8C6BB1"},
    {"sector_index": 9, "name": "Маска Tefia", "code": "TEFIAМАСКА", "weight": 6, "max_wins": None, "is_active": True, "color": "#D9B56D"},
    {"sector_index": 10, "name": "Расчёска Zinger", "code": "ZINGERРАСЧЁСКА", "weight": 10, "max_wins": None, "is_active": True, "color": "#8C6BB1"},
    {"sector_index": 11, "name": "Набор резинок", "code": "НАБОРРЕЗИНОК", "weight": 13, "max_wins": None, "is_active": True, "color": "#D9B56D"},
    {"sector_index": 12, "name": "Скидка 5%", "code": "СКИДКА5", "weight": 9, "max_wins": None, "is_active": True, "color": "#8C6BB1"},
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


# Короткий кэш положительного результата ускоряет повторные проверки
# при открытии приложения и нажатии «Проверить подписку».
_subscription_cache = {}
_SUBSCRIPTION_CACHE_TTL = 20


async def require_active_channel_subscription(telegram_id):
    if not bot:
        raise HTTPException(
            status_code=503,
            detail="Проверка подписки временно недоступна",
        )

    telegram_id = int(telegram_id)
    now = time.monotonic()
    cached = _subscription_cache.get(telegram_id)
    if cached and now - cached[1] < _SUBSCRIPTION_CACHE_TTL:
        return cached[0]

    try:
        member = await asyncio.wait_for(
            bot.get_chat_member(
                chat_id=CHANNEL_ID,
                user_id=telegram_id,
            ),
            timeout=4,
        )
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Не удалось проверить подписку. Попробуй ещё раз.",
        )

    subscribed = (
        member.status in ("creator", "administrator", "member")
        or (
            member.status == "restricted"
            and getattr(member, "is_member", False)
        )
    )
    # Кэшируем только активную подписку: после подписки пользователь
    # не ждёт истечения кэша с отрицательным результатом.
    if subscribed:
        _subscription_cache[telegram_id] = (True, now)
    else:
        _subscription_cache.pop(telegram_id, None)
    return subscribed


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


async def notify_admins(message):
    if not bot:
        return
    for admin_id in admin_ids():
        try:
            await bot.send_message(int(admin_id), message)
        except Exception as error:
            print(f"ADMIN_NOTIFICATION_FAILED:{type(error).__name__}", flush=True)


def appointment_notification_text(appointment, heading="Запись"):
    starts_at = appointment.get("starts_at")
    if starts_at:
        if starts_at.tzinfo is None:
            starts_at = starts_at.replace(tzinfo=TIMEZONE)
        starts_text = starts_at.astimezone(TIMEZONE).strftime("%d.%m.%Y в %H:%M")
    else:
        starts_text = "время уточняется"
    services = appointment.get("services") or []
    if isinstance(services, str):
        try:
            services = json.loads(services)
        except (TypeError, ValueError):
            services = []
    service_names = [
        str(item.get("service_name") or item.get("name") or item.get("service_code") or "Услуга")
        for item in services if isinstance(item, dict)
    ]
    service_text = ", ".join(service_names) if service_names else "Уточняется"
    return (
        f"{heading} №{appointment.get('id', appointment.get('appointment_id', '—'))} "
        f"в ANDREEVA HAIR LAB\n"
        f"Услуги: {service_text}\n"
        f"Дата и время: {starts_text}"
    )


@router.message(CommandStart())
async def start(message: Message):
    if not DATABASE_URL:
        await message.answer("Сервис временно недоступен.")
        return

    save_participant(message.from_user)
    await message.answer(
        "💜 Приложение скоро откроется, просто дождись загрузки."
    )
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


@router.chat_member()
async def track_channel_membership(event: ChatMemberUpdated):
    configured_channel = str(CHANNEL_ID).strip()
    event_chat_id = str(event.chat.id)
    event_username = str(getattr(event.chat, "username", "") or "").strip()
    channel_matches = (
        event_chat_id == configured_channel
        or (
            bool(event_username)
            and event_username.lower() == configured_channel.lstrip("@").lower()
        )
    )
    if not channel_matches:
        return

    old_status = event.old_chat_member.status
    new_status = event.new_chat_member.status

    active_statuses = {"creator", "administrator", "member"}

    was_subscribed = old_status in active_statuses
    is_subscribed = (
        new_status in active_statuses
        or (
            new_status == "restricted"
            and getattr(event.new_chat_member, "is_member", False)
        )
    )

    if was_subscribed == is_subscribed:
        return

    event_type = "subscribed" if is_subscribed else "unsubscribed"

    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("""
            INSERT INTO channel_membership_events (
                telegram_id, username, full_name,
                event_type, old_status, new_status,
                event_at, chat_id
            )
            VALUES (%s, %s, %s, %s, %s, %s, NOW(), %s)
        """, (
            event.from_user.id,
            event.from_user.username,
            event.from_user.full_name,
            event_type,
            old_status,
            new_status,
            event.chat.id,
        ))

    print("MEMBERSHIP_EVENT:", event_type, flush=True)
    label = "подписался на канал" if is_subscribed else "отписался от канала"
    await notify_admins(
        "📣 Изменение подписки ANDREEVA HAIR LAB\n\n"
        f"Клиент: {event.from_user.full_name or 'Без имени'}\n"
        f"Telegram: @{event.from_user.username or 'не указан'}\n"
        f"Telegram ID: {event.from_user.id}\n"
        f"Событие: {label}\n"
        f"Время: {datetime.now(TIMEZONE).strftime('%d.%m.%Y %H:%M')}"
    )


@router.callback_query(F.data == "decline_consent")
async def decline_consent(callback: CallbackQuery):
    await callback.answer("Без согласия участие невозможно.")
    await callback.message.answer(
        "Понимаю. Если передумаешь, снова нажми /start."
    )


# ---------------------------------------------------------
# TELEGRAM AUTHENTICATION
# ---------------------------------------------------------

def verify_telegram_data(init_data):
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
        # Telegram WebAppData: HMAC_SHA256(key=bot_token, msg="WebAppData").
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
    except Exception:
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
    duration_hours: int | None = None
    duration_minutes: int | None = None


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
    duration_minutes: int = 60


class AdminAppointmentDurationRequest(BaseModel):
    init_data: str
    appointment_id: int
    duration_minutes: int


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


class AdminClientHistoryRequest(BaseModel):
    init_data: str
    telegram_id: int


class AdminClientBonusAdjustmentRequest(BaseModel):
    init_data: str
    telegram_id: int
    amount: int
    action: str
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

        for prize in DEFAULT_WHEEL_PRIZES:
            conn.execute("""
                INSERT INTO wheel_prizes (
                    sector_index, name, code, weight,
                    max_wins, is_active, color
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (sector_index) DO NOTHING
            """, (
                prize["sector_index"], prize["name"], prize["code"],
                prize["weight"], prize["max_wins"],
                prize["is_active"], prize["color"],
            ))

        # One-time restoration of the original 12-sector wheel and its exact weights.
        # The marker prevents overwriting subsequent administrator edits on restarts.
        migrated = conn.execute("""
            SELECT 1 FROM app_settings
            WHERE setting_key = 'wheel_prizes_restored_12_v1'
        """).fetchone()
        if not migrated:
            for prize in DEFAULT_WHEEL_PRIZES:
                conn.execute("""
                    UPDATE wheel_prizes
                    SET name = %s, code = %s, weight = %s,
                        max_wins = %s, is_active = %s, color = %s,
                        updated_at = NOW()
                    WHERE sector_index = %s
                """, (
                    prize["name"], prize["code"], prize["weight"],
                    prize["max_wins"], prize["is_active"], prize["color"],
                    prize["sector_index"],
                ))
            conn.execute("""
                INSERT INTO app_settings (setting_key, setting_value)
                VALUES ('wheel_prizes_restored_12_v1', 'true'::jsonb)
                ON CONFLICT (setting_key) DO NOTHING
            """)

        for key, value in DEFAULT_APP_SETTINGS.items():
            conn.execute("""
                INSERT INTO app_settings (setting_key, setting_value)
                VALUES (%s, %s::jsonb)
                ON CONFLICT (setting_key) DO NOTHING
            """, (key, json.dumps(value)))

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
                    event_type TEXT NOT NULL,
                    old_status TEXT,
                    new_status TEXT,
                    event_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    chat_id BIGINT
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_channel_membership_events_event_at
                ON channel_membership_events(event_at DESC)
            """)

        init_booking_db()
        init_wheel_db()

    # Polling is optional so a test web service can use the Bot API
    # without competing with the production webhook for the same token.
    enable_bot_polling = os.getenv("ENABLE_BOT_POLLING", "true").strip().lower() in {
        "1", "true", "yes", "on"
    }
    polling_task = (
        asyncio.create_task(dp.start_polling(bot))
        if bot and enable_bot_polling else None
    )
    reminders_task = (
        asyncio.create_task(reminder_worker())
        if bot and DATABASE_URL else None
    )

    try:
        yield
    finally:
        if reminders_task:
            reminders_task.cancel()
            try:
                await reminders_task
            except asyncio.CancelledError:
                pass

        if polling_task:
            await dp.stop_polling()
            try:
                await polling_task
            except asyncio.CancelledError:
                pass

        if bot:
            await bot.session.close()


app = FastAPI(
    title="ANDREEVA HAIR LAB",
    lifespan=lifespan,
)

# Serve Mini App assets (price list, icons, images, etc.).
app.mount("/static", StaticFiles(directory=os.path.join(ROOT, "static")), name="static")


# ---------------------------------------------------------
# BOOKING API: КЛИЕНТ
# ---------------------------------------------------------

@app.get("/api/booking/slots/{booking_date}")
def booking_slots(booking_date: str, min_duration_minutes: int = 1):
    try:
        selected_date = date.fromisoformat(booking_date)
        return {"slots": get_available_slots(selected_date, min_duration_minutes)}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить свободное время",
        )

@app.get("/api/booking/dates")
def booking_dates(start_date: str, end_date: str, min_duration_minutes: int = 1):
    try:
        selected_start = date.fromisoformat(start_date)
        selected_end = date.fromisoformat(end_date)

        if selected_end < selected_start:
            raise HTTPException(
                status_code=400,
                detail="Конечная дата не может быть раньше начальной",
            )

        return {
            "dates": get_available_dates(selected_start, selected_end, min_duration_minutes)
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
def booking_services():
    try:
        return {"services": list_services(active_only=True)}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить услуги",
        )



@app.post("/api/booking/create")
async def booking_create(request: BookingRequest):
    user = verify_telegram_data(request.init_data)

    try:
        result = create_appointment(
            telegram_id=int(user["id"]),
            client_name=user.get("first_name", ""),
            username=user.get("username"),
            slot_id=request.slot_id,
            services=request.services,
        )

        appointment = get_appointment(result["appointment_id"])
        if appointment:
            details = appointment_notification_text(appointment, "Новая заявка")
            await notify_admins(
                "📅 Новая заявка на запись!\n\n"
                f"Клиент: {user.get('first_name', 'Не указано')}\n"
                f"Username: @{user.get('username') or 'не указан'}\n"
                f"Telegram ID: {user['id']}\n"
                f"{details}\n\n"
                "Открой админ-панель, чтобы обработать заявку."
            )
            await notify_appointment(
                int(user["id"]),
                "💛 Мы получили твою заявку на запись!\n\n"
                + appointment_notification_text(appointment, "Твоя заявка")
                + "\n\nМастер скоро подтвердит запись. До подтверждения время ожидает согласования."
            )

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
    user = verify_telegram_data(request.init_data)
    telegram_id = int(user["id"])
    return {
        "balance": get_bonus_balance(telegram_id),
        "history": get_bonus_history(telegram_id),
    }


@app.post("/api/client/history")
async def client_history(request: AdminRequest):
    user = verify_telegram_data(request.init_data)
    result = get_client_history(int(user["id"]))
    return {"appointments": result["appointments"]}


@app.post("/api/participant/register")
async def register_mini_app_participant(request: AdminRequest):
    # Не блокируем открытие приложения сетевым запросом к Telegram.
    # Фактическая подписка проверяется отдельно перед вращением колеса.
    user = verify_telegram_data(request.init_data)
    telegram_id = int(user["id"])
    full_name = " ".join(
        part for part in (user.get("first_name"), user.get("last_name"))
        if part
    ).strip()
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("""
            INSERT INTO participants (telegram_id, name, username)
            VALUES (%s, %s, %s)
            ON CONFLICT (telegram_id) DO UPDATE SET
                name = EXCLUDED.name,
                username = EXCLUDED.username
        """, (telegram_id, full_name, user.get("username")))
        row = conn.execute(
            "SELECT consent_at FROM participants WHERE telegram_id = %s",
            (telegram_id,),
        ).fetchone()
    return {
        "subscribed": False,
        "consent": bool(row and row[0]),
    }


@app.post("/api/participant/access")
async def check_mini_app_access(request: AdminRequest):
    user = verify_telegram_data(request.init_data)
    try:
        subscribed = await require_active_channel_subscription(int(user["id"]))
    except HTTPException as error:
        if error.status_code != 503:
            raise
        subscribed = False
    if not subscribed:
        return {"subscribed": False, "consent": False}
    with psycopg.connect(DATABASE_URL) as conn:
        row = conn.execute(
            "SELECT consent_at FROM participants WHERE telegram_id = %s",
            (int(user["id"]),),
        ).fetchone()
    return {
        "subscribed": True,
        "consent": bool(row and row[0]),
    }


@app.post("/api/participant/consent")
async def accept_mini_app_consent(request: AdminRequest):
    user = verify_telegram_data(request.init_data)
    telegram_id = int(user["id"])
    subscribed = await require_active_channel_subscription(telegram_id)
    if not subscribed:
        raise HTTPException(
            status_code=403,
            detail="Для участия необходимо подписаться на канал",
        )
    full_name = " ".join(
        part for part in (user.get("first_name"), user.get("last_name"))
        if part
    ).strip()
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("""
            INSERT INTO participants (telegram_id, name, username, consent_at)
            VALUES (%s, %s, %s, NOW())
            ON CONFLICT (telegram_id) DO UPDATE SET
                name = EXCLUDED.name,
                username = EXCLUDED.username,
                consent_at = COALESCE(participants.consent_at, NOW())
        """, (telegram_id, full_name, user.get("username")))
    return {"success": True}


@app.post("/api/client/marketing-consent")
async def client_marketing_consent(request: ClientMarketingConsentRequest):
    user = verify_telegram_data(request.init_data)
    return set_marketing_consent(
        int(user["id"]),
        request.consent,
    )


@app.post("/api/client/appointment-request")
async def client_appointment_request(request: ClientAppointmentRequest):
    user = verify_telegram_data(request.init_data)
    try:
        result = create_appointment_request(
            appointment_id=request.appointment_id,
            telegram_id=int(user["id"]),
            request_type=request.request_type,
            requested_starts_at=request.requested_starts_at,
        )
        if bot:
            request_label = (
                "перенос записи"
                if request.request_type == "reschedule"
                else "отмена записи"
            )
            client_name = " ".join(
                part for part in (user.get("first_name"), user.get("last_name"))
                if part
            ).strip() or "Не указано"
            appointment = get_appointment(request.appointment_id)
            current_details = appointment_notification_text(appointment or {}, "Текущая запись")
            requested_time = request.requested_starts_at or "—"
            message = (
                "📩 Новый запрос клиента в ANDREEVA HAIR LAB\n\n"
                f"Клиент: {client_name}\n"
                f"Telegram: @{user.get('username') or 'не указан'}\n"
                f"Telegram ID: {user['id']}\n"
                f"{current_details}\n"
                f"Действие: {request_label}\n"
                f"Желаемое новое время: {requested_time}\n"
                f"Заявка №: {result.get('request_id', '—')}"
            )
            await notify_admins(message)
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
    user = verify_telegram_data(request.init_data)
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
def wheel_public_config():
    if not DATABASE_URL:
        raise HTTPException(status_code=503, detail="Database unavailable")

    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute("""
            SELECT sector_index, name, color, is_active
            FROM wheel_prizes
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
# SPIN
# ---------------------------------------------------------

@app.post("/api/spin")
async def spin(request: SpinRequest):
    user = verify_telegram_data(request.init_data)
    telegram_id = int(user["id"])

    # Проверяем актуальную подписку при каждом обращении к вращению.
    # Одной старой проверки через кнопку бота недостаточно: пользователь
    # мог отписаться уже после получения доступа.
    if not bot:
        raise HTTPException(
            status_code=503,
            detail="Проверка подписки временно недоступна",
        )
    try:
        member = await bot.get_chat_member(
            chat_id=CHANNEL_ID,
            user_id=telegram_id,
        )
        subscribed = (
            member.status in ("creator", "administrator", "member")
            or (
                member.status == "restricted"
                and getattr(member, "is_member", False)
            )
        )
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Не удалось проверить подписку. Попробуй позже.",
        )

    if not subscribed:
        raise HTTPException(
            status_code=403,
            detail="Для вращения колеса нужна действующая подписка на канал",
        )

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

        # Денежный купон сразу превращается в коины 1:1.
        # Запись о выигрыше и начисление выполняются в одной транзакции.
        coupon_coins = monetary_coupon_coins(prize_name)
        if coupon_coins > 0:
                conn.execute("""
                    INSERT INTO bonus_transactions (
                        telegram_id, amount, transaction_type,
                        description, expires_at
                    )
                    VALUES (%s, %s, 'earn', %s, NOW() + INTERVAL '6 months')
                """, (
                    telegram_id,
                    coupon_coins,
                    f"Денежный купон с колеса: {prize_name}",
                ))

    if bot and coupon_coins > 0:
        try:
            await bot.send_message(
                telegram_id,
                "🎉 Ура! Ты выиграла купон на "
                f"{prize_name.replace('Купон на ', '')}! 💎\n\n"
                f"На твой счёт уже начислено {coupon_coins:,} коинов "
                "(1 коин = 1 ₽).\n"
                "Используй их в счёт оплаты своей процедуры "
                "в ANDREEVA HAIR LAB! 💜",
            )
        except Exception:
            # The prize and coin credit are already committed; notification
            # failure must not undo the win.
            pass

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

    return {
        "prize": prize_name,
        "code": prize_code,
        "sector_index": sector_index,
        "already_played": False,
        "coins_awarded": coupon_coins,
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


@app.get("/")
def index():
    # Telegram Mini Apps may keep an older WebView document; force a fresh entry page.
    return FileResponse(
        os.path.join(ROOT, "static", "index.html"),
        headers={
            "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
            "Pragma": "no-cache",
            "Expires": "0",
        },
    )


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
            duration_minutes=request.duration_minutes,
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
        "discounts": booking_stats["discounts"],
        "coins_earned": booking_stats["coins_earned"],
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
            request.duration_minutes,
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

        appointment = get_appointment(result["appointment_id"])
        if appointment:
            await notify_appointment(
                request.telegram_id,
                "💛 Для тебя создана запись!\n\n"
                + appointment_notification_text(appointment, "Твоя запись")
                + "\n\nЕсли понадобится изменить запись, отправь запрос через личный кабинет."
            )
        await notify_admins(
            "🗓 Администратор создал запись\n"
            f"Клиент: {client_name or 'Клиент'}\n"
            f"Telegram ID: {request.telegram_id}\n"
            + appointment_notification_text(appointment or {}, "Запись")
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

@app.post("/api/admin/appointments/duration")
async def admin_update_appointment_duration(request: AdminAppointmentDurationRequest):
    require_admin(request.init_data)
    try:
        return update_appointment_duration(request.appointment_id, request.duration_minutes)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(status_code=500, detail="Не удалось изменить длительность записи")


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
            details = appointment_notification_text(appointment, "Твоя запись")
            messages = {
                "confirmed": "💛 Запись подтверждена! Ждём тебя.\n\n" + details,
                "rejected": "К сожалению, мастер не смог подтвердить выбранное время. Пожалуйста, выбери другое время в приложении.\n\n" + details,
                "cancelled": "Твоя запись отменена. Освободившееся время снова доступно для записи.\n\n" + details,
                "attended": "Спасибо за визит в ANDREEVA HAIR LAB! 💛\n\n" + details,
                "no_show": "Мы не увидели тебя на записи. Если захочешь записаться снова, будем рады помочь.\n\n" + details,
            }
            await notify_appointment(appointment["telegram_id"], messages[request.status])
            if request.status in ("confirmed", "rejected", "cancelled"):
                await notify_admins(
                    f"🔔 Статус записи №{request.appointment_id}: "
                    f"{ {'confirmed':'подтверждена','rejected':'отклонена','cancelled':'отменена'}[request.status] }\n"
                    f"Клиент: {appointment.get('client_name') or 'Клиент'}"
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
async def admin_clients_list(request: AdminRequest):
    require_admin(request.init_data)
    try:
        return {"clients": search_clients("%", limit=100)}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить список клиентов",
        )


@app.post("/api/admin/membership/events")
async def admin_membership_events(request: AdminRequest):
    require_admin(request.init_data)
    try:
        with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
            events = conn.execute("""
                SELECT telegram_id, username, full_name,
                       event_type, old_status, new_status, event_at, chat_id
                FROM channel_membership_events
                ORDER BY event_at DESC
                LIMIT 200
            """).fetchall()
        return {"events": events}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить историю подписок",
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


@app.post("/api/admin/clients/bonuses/adjust")
async def admin_adjust_client_bonuses(request: AdminClientBonusAdjustmentRequest):
    require_admin(request.init_data)
    try:
        return adjust_client_bonuses(
            telegram_id=request.telegram_id,
            amount=request.amount,
            action=request.action,
            reason=request.reason,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось изменить баланс коинов",
        )


@app.post("/api/admin/clients/history")
async def admin_client_history(request: AdminClientHistoryRequest):
    require_admin(request.init_data)
    try:
        result = get_client_history(request.telegram_id)
        result["bonus_history"] = get_bonus_history(request.telegram_id)
        with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
            participant = conn.execute("""
                SELECT telegram_id, name, username, phone, prize, code,
                       coupon_used, created_at, consent_at
                FROM participants
                WHERE telegram_id = %s
            """, (request.telegram_id,)).fetchone()
            result["profile"] = dict(participant) if participant else {
                "telegram_id": request.telegram_id
            }
            result["membership_events"] = conn.execute("""
                SELECT event_type, old_status, new_status, event_at
                FROM channel_membership_events
                WHERE telegram_id = %s
                ORDER BY event_at DESC
                LIMIT 50
            """, (request.telegram_id,)).fetchall()
        return result
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Не удалось загрузить историю клиента",
        )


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
            appointment = get_appointment(row[2])
            if result["status"] == "approved":
                if row[1] == "cancel":
                    message = "💛 Твой запрос на отмену записи одобрен. Запись отменена."
                else:
                    message = (
                        "💛 Перенос записи одобрен!\n\n"
                        + appointment_notification_text(appointment or {}, "Новая запись")
                    )
            else:
                message = (
                    "Твой запрос на изменение записи отклонён. "
                    "Текущая запись остаётся без изменений. Если нужна помощь, свяжись с мастером."
                )
            await notify_appointment(row[0], message)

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


# ---------------------------------------------------------
# ADMIN PAGE
# ---------------------------------------------------------

@app.get("/admin")
def admin_page():
    return FileResponse(
        os.path.join(ROOT, "static", "admin.html")
    )
