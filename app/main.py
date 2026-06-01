"""
BugLens — AI Runtime Debugging Platform
FastAPI application entrypoint.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.sessions import router as sessions_router
from app.api.reports import router as reports_router
from app.core.config import settings
from app.core.logging import get_logger
from app.db.store import init_db

log = get_logger("buglens")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    log.info("BugLens API starting up…")
    log.info(f"Workspace: {settings.workspace_dir.resolve()}")
    log.info(f"Model: {settings.ollama_model} via {settings.ollama_host}")
    yield
    log.info("BugLens API shutting down.")


app = FastAPI(
    title="BugLens API",
    description="AI Runtime Debugging Platform — see bugs before your users do.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sessions_router)
app.include_router(reports_router)


@app.get("/", tags=["health"])
async def root():
    return {
        "service": "BugLens API",
        "version": "0.1.0",
        "status": "ok",
        "docs": "/docs",
        "viewer": "/reports/{id}/view",
    }


@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok"}