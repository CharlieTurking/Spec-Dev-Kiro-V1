"""FastAPI application entry point.

Run with: uvicorn app.main:app --host 127.0.0.1 --port 8000
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import get_connection, init_db
from app.routers import links, redirect, stats


@asynccontextmanager
async def lifespan(app: FastAPI):
    # get_connection() uses config.DB_PATH.
    conn = get_connection()
    try:
        init_db(conn)
    finally:
        conn.close()
    yield


app = FastAPI(title="URL Shortener", lifespan=lifespan)


@app.get("/health")
def health() -> dict[str, str]:
    """Return a static liveness status."""
    return {"status": "ok"}


# health, links and stats must be registered before redirect so that /health,
# /api/... and /stats are not captured by /{short_code}.
app.include_router(links.router)
app.include_router(stats.router)
app.include_router(redirect.router)
