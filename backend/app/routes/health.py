"""Rute de verificare a stării aplicației."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    """Verifică dacă serviciul API răspunde."""
    return {"status": "ok"}
