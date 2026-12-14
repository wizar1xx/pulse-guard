import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from app.database import get_latest_statuses, get_service_history, init_db
from app.monitor import monitoring_loop

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    task = asyncio.create_task(monitoring_loop())
    yield
    task.cancel()

app = FastAPI(title="PulseGuard API Monitor", lifespan=lifespan)

@app.get("/")
async def serve_dashboard():
    return FileResponse(STATIC_DIR / "index.html")

@app.get("/api/status")
async def api_status():
    return {"services": await get_latest_statuses()}

@app.get("/api/history/{service_name}")
async def api_history(service_name: str):
    history = await get_service_history(service_name)
    if not history:
        raise HTTPException(status_code=404, detail="Not found")
    return {"service": service_name, "history": history}
