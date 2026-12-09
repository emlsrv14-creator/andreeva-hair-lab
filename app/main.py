
import os
from pathlib import Path
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse

ROOT = Path(__file__).resolve().parent.parent
DATABASE_URL = os.getenv("DATABASE_URL")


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
    yield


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
