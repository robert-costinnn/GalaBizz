"""Punctul de intrare al aplicației GalaBizz API."""

import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.health import router as health_router

load_dotenv()

DEFAULT_CORS_ORIGINS = ["http://localhost:3000", "http://localhost:5173"]


def get_cors_origins() -> list[str]:
    """Citește originile permise din CORS_ORIGINS, cu valori implicite locale."""
    raw_origins = os.getenv("CORS_ORIGINS", "")
    origins = [origin.strip() for origin in raw_origins.split(",") if origin.strip()]
    return origins or list(DEFAULT_CORS_ORIGINS)


app = FastAPI(
    title="GalaBizz API",
    description=(
        "API REST pentru platforma GalaBizz – analiza celor mai profitabile "
        "firme din județul Galați."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
