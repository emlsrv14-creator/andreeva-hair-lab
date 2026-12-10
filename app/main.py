
import os
import asyncio
import json
import hmac
import hashlib
import random
import time
from urllib.parse import parse_qsl
from contextlib import asynccontextmanager
from datetime import date

import psycopg
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup,
    InlineKeyboardButton, WebAppInfo,
)
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from app.booking import (
    init_booking_db,
    get_available_slots,
    create_appointment,
    create_booking_slot,
    get_admin_calendar,
    update_appointment_status,
    cancel_booking_slot,
    list_services,
    save_service,
    set_service_active,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_URL = os.getenv("DATABASE_URL")
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_TELEGRAM_ID = os.getenv("ADMIN_TELEGRAM_ID")
ADMIN_TELEGRAM_IDS = os.getenv("ADMIN_TELEGRAM_IDS", "")
EXTRA_ADMIN_IDS = {"1166841393"}
CHANNEL_ID = os.getenv("CHANNEL_ID", "@andreevahairlab")
WEBAPP_URL = "https://andreeva-hair-lab-production.up.railway.app/"

PRIZES = [
    {"name": "Купон на 500 ₽", "code": "ЗОЛОТО500", "weight": 18},
    {"name": "Купон на 1 000 ₽", "code": "ЛЕПЕСТОК1000", "weight": 14},
    {"name": "Холодный уход", "code": "ШЁЛК", "weight": 18},
    {"name": "Скидка 10%", "code": "КОМЕТА10", "weight": 18},
    {"name": "Скидка 15%", "code": "ЖЕМЧУГ15", "weight": 18},
    {"name": "Скидка 20%", "code": "МАГИЯ20", "weight": 14},
]


def admin_ids():
    ids = set(EXTRA_ADMIN_IDS)
    if ADMIN_TELEGRAM_ID:
        ids.add(str(ADMIN_TELEGRAM_ID).strip())
    ids.update(x.strip() for x in ADMIN_TELEGRAM_IDS.split(",") if x.strip())
    return ids


def is_admin(telegram_id):
    return str(telegram_id) in admin_ids()


bot = Bot(token=BOT_TOKEN) if BOT_TOKEN else None
dp = Dispatcher()
router = Router()
dp.include_router(router)


def subscription_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Подписаться на канал", url="https://t.me/andreevahairlab")],
        [InlineKeyboardButton(text="Я подписалась", callback_data="check_subscription")],
    ])


def consent_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Согласна, участвовать 💛", callback_data="accept_consent")],
        [InlineKeyboardButton(text="Не согласна", callback_data="decline_consent")],
    ])


def webapp_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Открыть колесо удачи", web_app=WebAppInfo(url=WEBAPP_URL))]
    ])


def save_participant(user):
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("""
            INSERT INTO participants (telegram_id, name, username)
            VALUES (%s, %s, %s)
            ON CONFLICT (telegram_id)
            DO UPDATE SET name = EXCLUDED.name, username = EXCLUDED.username
        """, (user.id, user.full_name, user.username))


@router.message(CommandStart())
async def start(message: Message):
    if not DATABASE_URL:
        await message.answer("Сервис временно недоступен.")
        return
    save_participant(message.from_user)
    await message.answer(
        "Привет, красавица! 💛\n\n"
        "Добро пожаловать в ANDREEVA HAIR LAB!\n\n"
        "Я приготовила для тебя небольшой подарок в благодарность "
        "за то, что ты доверяешь мне заботу о своих волосах. ✨\n\n"
        "После посещения ты можешь испытать удачу и покрутить "
        "наше Колесо подарков!\n\n"
        "Тебя ждут приятные бонусы, скидки и подарки для красоты "
        "и здоровья волос. 🎁\n\n"
        "Подпишись на наш канал, чтобы продолжить:\n\n"
        "@andreevahairlab\n\n"
        "Пусть сегодня удача будет на твоей стороне! 💛",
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
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=callback.from_user.id)
        subscribed = (
            member.status in ("creator", "administrator", "member")
            or (member.status == "restricted" and getattr(member, "is_member", False))
        )
        if not subscribed:
            await callback.answer("Пока не вижу подписку. Подпишись и попробуй ещё раз.", show_alert=True)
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
        await callback.answer("Не удалось проверить подписку. Попробуй позже.", show_alert=True)


@router.callback_query(F.data == "accept_consent")
async def accept_consent(callback: CallbackQuery):
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("UPDATE participants SET consent_at = NOW() WHERE telegram_id = %s", (callback.from_user.id,))
    await callback.answer("Согласие сохранено! 💛")
    await callback.message.answer("Теперь можно открыть колесо удачи!", reply_markup=webapp_keyboard())


@router.callback_query(F.data == "decline_consent")
async def decline_consent(callback: CallbackQuery):
    await callback.answer("Без согласия участие невозможно.")
    await callback.message.answer("Понимаю. Если передумаешь, снова нажми /start.")


def verify_telegram_data(init_data):
    if not BOT_TOKEN or not init_data:
        raise HTTPException(status_code=401, detail="Telegram authentication required")
    try:
        values = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = values.pop("hash", None)
        if not received_hash:
            raise ValueError("Missing hash")
        data_check_string = "\n".join(f"{key}={value}" for key, value in sorted(values.items()))
        secret_key = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
        calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(calculated_hash, received_hash):
            raise ValueError("Invalid hash")
        auth_date = int(values["auth_date"])
        if auth_date > time.time() + 60 or time.time() - auth_date > 86400:
            raise ValueError("Expired or invalid auth data")
        return json.loads(values["user"])
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid Telegram authentication")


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


# Новые модели управления каталогом услуг.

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


def require_admin(init_data):
    user = verify_telegram_data(init_data)
    if not is_admin(user.get("id")):
        raise HTTPException(status_code=403, detail="Access denied")
    return user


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
            conn.execute("ALTER TABLE participants ADD COLUMN IF NOT EXISTS consent_at TIMESTAMPTZ")
            conn.execute("ALTER TABLE participants ADD COLUMN IF NOT EXISTS coupon_used BOOLEAN DEFAULT FALSE")
        init_booking_db()

    task = asyncio.create_task(dp.start_polling(bot)) if bot else None
    try:
        yield
    finally:
        if task:
            await dp.stop_polling()
            await task
        if bot:
            await bot.session.close()


app = FastAPI(title="ANDREEVA HAIR LAB Prize Wheel", lifespan=lifespan)


@app.get("/api/booking/slots/{booking_date}")
def booking_slots(booking_date: str):
    try:
        selected_date = date.fromisoformat(booking_date)
        return {"slots": get_available_slots(selected_date)}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(status_code=500, detail="Не удалось загрузить свободное время")


@app.get("/api/booking/services")
def booking_services():
    """Активные услуги для клиентской формы записи."""
    try:
        return {"services": list_services(active_only=True)}
    except Exception:
        raise HTTPException(status_code=500, detail="Не удалось загрузить услуги")


@app.post("/api/booking/create")
async def booking_create(request: BookingRequest):
    user = verify_telegram_data(request.init_data)
    try:
        return create_appointment(
            telegram_id=int(user["id"]),
            client_name=user.get("first_name", ""),
            username=user.get("username"),
            slot_id=request.slot_id,
            services=request.services,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(status_code=500, detail="Не удалось создать заявку")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/db-health")
def db_health():
    if not DATABASE_URL:
        return JSONResponse(status_code=503, content={"status": "database_url_missing"})
    try:
        with psycopg.connect(DATABASE_URL) as conn:
            conn.execute("SELECT 1")
        return {"status": "database_connected"}
    except Exception:
        return JSONResponse(status_code=503, content={"status": "database_connection_error"})


@app.post("/api/spin")
async def spin(request: SpinRequest):
    user = verify_telegram_data(request.init_data)
    telegram_id = int(user["id"])
    with psycopg.connect(DATABASE_URL) as conn:
        participant = conn.execute("""
            SELECT name, username, prize, code, consent_at
            FROM participants WHERE telegram_id = %s FOR UPDATE
        """, (telegram_id,)).fetchone()
        if not participant:
            raise HTTPException(status_code=403, detail="Start the bot first")
        name, username, old_prize, old_code, consent_at = participant
        if not consent_at:
            raise HTTPException(status_code=403, detail="Consent required")
        if old_prize:
            return {"prize": old_prize, "code": old_code, "already_played": True}
        selected = random.choices(PRIZES, weights=[item["weight"] for item in PRIZES], k=1)[0]
        conn.execute(
            "UPDATE participants SET prize = %s, code = %s WHERE telegram_id = %s",
            (selected["name"], selected["code"], telegram_id),
        )

    if bot:
        for admin_id in admin_ids():
            try:
                await bot.send_message(
                    int(admin_id),
                    "🎉 Новый участник колеса!\n\n"
                    f"Имя: {name or 'Не указано'}\n"
                    f"Telegram: @{username or 'не указан'}\n"
                    f"Приз: {selected['name']}\n"
                    f"Код: {selected['code']}",
                )
            except Exception:
                pass
    return {"prize": selected["name"], "code": selected["code"], "already_played": False}


@app.get("/privacy")
def privacy():
    return {"notice": (
        "Предварительное уведомление ANDREEVA HAIR LAB. "
        "Используются Telegram ID, имя и username для организации "
        "участия и учёта выигрышей. Телефон предоставляется добровольно. "
        "По вопросам: @nastaybluu и @emldzhan. До публичного запуска "
        "необходимо дополнить сведения о юридическом операторе и сроках хранения данных."
    )}


@app.get("/")
def index():
    return FileResponse(os.path.join(ROOT, "static", "index.html"))


# -------------------- АДМИНИСТРИРОВАНИЕ УСЛУГ --------------------

@app.post("/api/admin/services/list")
async def admin_services_list(request: AdminRequest):
    require_admin(request.init_data)
    try:
        return {"services": list_services(active_only=False)}
    except Exception:
        raise HTTPException(status_code=500, detail="Не удалось загрузить каталог услуг")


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
        raise HTTPException(status_code=500, detail="Не удалось сохранить услугу")


@app.post("/api/admin/services/toggle")
async def admin_services_toggle(request: AdminServiceToggleRequest):
    require_admin(request.init_data)
    try:
        return {
            "success": True,
            "service": set_service_active(request.code, request.is_active),
        }
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(status_code=500, detail="Не удалось изменить статус услуги")


# -------------------- СТАРАЯ АДМИН-ПАНЕЛЬ --------------------

@app.post("/api/admin/participants")
async def admin_participants(request: AdminRequest):
    require_admin(request.init_data)
    with psycopg.connect(DATABASE_URL) as conn:
        rows = conn.execute("""
            SELECT telegram_id, name, username, prize, code, created_at, coupon_used
            FROM participants WHERE prize IS NOT NULL ORDER BY created_at DESC
        """).fetchall()
    return {"participants": [{
        "telegram_id": row[0], "name": row[1], "username": row[2],
        "prize": row[3], "code": row[4],
        "created_at": row[5].isoformat() if row[5] else None,
        "coupon_used": row[6],
    } for row in rows]}


@app.post("/api/admin/stats")
async def admin_stats(request: AdminRequest):
    require_admin(request.init_data)
    with psycopg.connect(DATABASE_URL) as conn:
        total = conn.execute("SELECT COUNT(*) FROM participants").fetchone()[0]
        winners = conn.execute("SELECT COUNT(*) FROM participants WHERE prize IS NOT NULL").fetchone()[0]
        unused = conn.execute("SELECT COUNT(*) FROM participants WHERE prize IS NOT NULL AND coupon_used = FALSE").fetchone()[0]
        used = conn.execute("SELECT COUNT(*) FROM participants WHERE prize IS NOT NULL AND coupon_used = TRUE").fetchone()[0]
        prizes = conn.execute("""
            SELECT prize, COUNT(*) FROM participants
            WHERE prize IS NOT NULL GROUP BY prize ORDER BY prize
        """).fetchall()
    return {
        "total_participants": total, "winners": winners,
        "unused_coupons": unused, "used_coupons": used,
        "prizes": [{"name": row[0], "count": row[1]} for row in prizes],
    }


@app.post("/api/admin/redeem")
async def redeem_coupon(request: RedeemRequest):
    require_admin(request.init_data)
    with psycopg.connect(DATABASE_URL) as conn:
        result = conn.execute("""
            UPDATE participants SET coupon_used = TRUE
            WHERE telegram_id = %s AND prize IS NOT NULL AND coupon_used = FALSE
            RETURNING telegram_id
        """, (request.participant_telegram_id,)).fetchone()
    if not result:
        raise HTTPException(status_code=400, detail="Купон уже использован или участница не найдена")
    return {"status": "redeemed"}


@app.post("/api/admin/calendar")
async def admin_calendar(request: AdminCalendarRequest):
    require_admin(request.init_data)
    try:
        return get_admin_calendar(request.year, request.month)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(status_code=500, detail="Не удалось загрузить календарь")


@app.post("/api/admin/slots")
async def admin_create_slot(request: AdminSlotRequest):
    require_admin(request.init_data)
    try:
        slot = create_booking_slot(request.starts_at, request.duration_hours)
        return {"success": True, "slot": slot}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(status_code=500, detail="Не удалось создать окно")


@app.post("/api/admin/slots/cancel")
async def admin_cancel_slot(request: AdminCancelSlotRequest):
    require_admin(request.init_data)
    try:
        return cancel_booking_slot(request.slot_id)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(status_code=500, detail="Не удалось отменить окно")


@app.post("/api/admin/appointments/status")
async def admin_update_appointment(request: AdminAppointmentStatusRequest):
    require_admin(request.init_data)
    try:
        result = update_appointment_status(request.appointment_id, request.status)
        if bot and request.status in ("confirmed", "rejected", "cancelled"):
            with psycopg.connect(DATABASE_URL) as conn:
                row = conn.execute(
                    "SELECT telegram_id FROM appointments WHERE id = %s",
                    (request.appointment_id,),
                ).fetchone()
            if row:
                messages = {
                    "confirmed": "💛 Твоя запись подтверждена! Ждём тебя в ANDREEVA HAIR LAB.",
                    "rejected": "К сожалению, мастер не смог подтвердить это время. Пожалуйста, выбери другое.",
                    "cancelled": "Твоя запись отменена.",
                }
                try:
                    await bot.send_message(row[0], messages[request.status])
                except Exception:
                    pass
        return result
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception:
        raise HTTPException(status_code=500, detail="Не удалось изменить статус записи")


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
    await message.answer("Панель управления ANDREEVA HAIR LAB 💛", reply_markup=keyboard)


@app.get("/admin")
def admin_page():
    return FileResponse(os.path.join(ROOT, "static", "admin.html"))
