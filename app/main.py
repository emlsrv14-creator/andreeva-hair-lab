import os
import asyncio
from pathlib import Path
from contextlib import asynccontextmanager

import psycopg
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message, CallbackQuery,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse

ROOT = Path(__file__).resolve().parent.parent

DATABASE_URL = os.getenv("DATABASE_URL")
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID", "@andreevahairlab")
APP_URL = "https://andreeva-hair-lab-production.up.railway.app/"

bot = Bot(token=BOT_TOKEN) if BOT_TOKEN else None
dp = Dispatcher()
router = Router()
dp.include_router(router)


def subscription_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="Подписаться на канал",
            url="https://t.me/andreevahairlab"
        )],
        [InlineKeyboardButton(
            text="Я подписалась",
            callback_data="check_subscription"
        )]
    ])


@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! 💛 Добро пожаловать в ANDREEVA HAIR LAB!\n\n"
        "Чтобы получить возможность покрутить колесо удачи, "
        "подпишись на наш Telegram-канал:",
        reply_markup=subscription_keyboard()
    )


@router.callback_query(F.data == "check_subscription")
async def check_subscription(callback: CallbackQuery):
    try:
        member = await bot.get_chat_member(
            chat_id=CHANNEL_ID,
            user_id=callback.from_user.id
        )

        subscribed = (
            member.status in ("creator", "administrator", "member")
            or (
                member.status == "restricted"
                and getattr(member, "is_member", False)
            )
        )

        if subscribed:
            await callback.answer("Подписка подтверждена! 💛")
            await callback.message.answer(
                "Ура! Ты подписана на наш канал! ✨\n\n"
                "Колесо удачи ждёт тебя:",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(
                        text="Открыть колесо удачи",
                        url=APP_URL
                    )]
                ])
            )
        else:
            await callback.answer(
                "Пока не вижу подписку. Подпишись и попробуй ещё раз.",
                show_alert=True
            )

    except Exception:
        await callback.answer(
            "Не удалось проверить подписку. Попробуй немного позже.",
            show_alert=True
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    if DATABASE_URL:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute("""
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
                conn.commit()

    task = None
    if bot:
        task = asyncio.create_task(dp.start_polling(bot))

    try:
        yield
    finally:
        if task:
            await dp.stop_polling()
            await task
        if bot:
            await bot.session.close()


app = FastAPI(
    title="ANDREEVA HAIR LAB Prize Wheel",
    lifespan=lifespan
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/db-health")
def db_health():
    if not DATABASE_URL:
        return JSONResponse(
            status_code=503,
            content={"status": "database_url_missing"}
        )

    try:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        return {"status": "database_connected"}
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "database_connection_error"}
        )


@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")
