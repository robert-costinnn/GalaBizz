"""Punct de intrare API (owner: Membrul 2).

Acesta este doar un schelet functional ca echipa sa poata rula proiectul.
Membrul 2 inlocuieste `/health` cu routerele reale din `app/routes/`.
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.utils.logging import setup_logging

setup_logging(settings.log_level)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="API pentru analiza firmelor din Galati (GalaBizz).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    """Health check pentru Docker / CI / Render."""
    return {"status": "ok", "env": settings.app_env}
