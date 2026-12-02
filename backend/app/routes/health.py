"""Rute de verificare a starii aplicatiei (owner: Membrul 2)."""

from __future__ import annotations

from fastapi import APIRouter

from app.config import settings

router = APIRouter(tags=["meta"])


@router.get("/health")
def health() -> dict[str, str]:
    """Health check pentru Docker / CI / Render."""
    return {"status": "ok", "env": settings.app_env}
