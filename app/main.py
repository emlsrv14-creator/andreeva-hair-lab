from fastapi import FastAPI
from fastapi.responses import FileResponse
from pathlib import Path

app = FastAPI(title="ANDREEVA HAIR LAB Prize Wheel")
ROOT = Path(__file__).resolve().parent.parent

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")
