from __future__ import annotations

import time
from collections import defaultdict
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.db.seed import seed_database
from app.db.sqlite_store import SQLiteStorage
from app.routers import complaints, investigations, merchants, moderator, reviews

storage = SQLiteStorage(settings.db_path)

app = FastAPI(
    title="TrustBridge AI",
    description="Evidence-based AI dispute resolution & merchant trust platform (BuildSprint 2026)",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple in-memory per-IP rate limiter
_rate_buckets: dict[str, list[float]] = defaultdict(list)


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    if request.url.path.startswith("/api/"):
        ip = request.client.host if request.client else "unknown"
        now = time.time()
        bucket = [t for t in _rate_buckets[ip] if now - t < 60.0]
        if len(bucket) >= settings.rate_limit_requests_per_minute:
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Please wait a moment and try again."},
            )
        bucket.append(now)
        _rate_buckets[ip] = bucket
    return await call_next(request)


@app.on_event("startup")
def on_startup() -> None:
    storage.init_schema()
    seed_database(storage)


app.include_router(merchants.router)
app.include_router(reviews.router)
app.include_router(complaints.router)
app.include_router(investigations.router)
app.include_router(moderator.router)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "app": settings.app_name,
        "environment": settings.environment,
        "gemini_model": settings.gemini_model,
        "gemini_provider": "Gemini Developer API (Google AI Studio)",
        "gemini_api_configured": bool(settings.gemini_api_key and settings.gemini_api_key.strip()),
        "storage_mode": "SQLite (Session-Scoped Demo Mode — synthetic mock data only)",
    }


@app.get("/api/users")
def list_demo_users():
    return {"users": storage.list_users()}


@app.post("/api/demo/reset")
def reset_demo_data():
    storage.reset_all()
    seed_database(storage)
    return {"status": "reset", "message": "Demo dataset reset to clean synthetic initial state."}


# Serve compiled React SPA in production / single-container deployment
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
if STATIC_DIR.exists():
    assets_dir = STATIC_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            return JSONResponse(status_code=404, content={"detail": "Not found"})
        candidate = STATIC_DIR / full_path
        if full_path and candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(STATIC_DIR / "index.html"))
