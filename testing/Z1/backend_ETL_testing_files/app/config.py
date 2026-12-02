"""Configurare centralizata (Membrul 1).

Se citeste din variabile de mediu / fisier `.env`. Nu se pun niciodata
parole sau chei direct in cod.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

try:  # optional: pydantic-settings ofera validare, dar nu e obligatoriu
    from pydantic_settings import BaseSettings, SettingsConfigDict

    class Settings(BaseSettings):
        model_config = SettingsConfigDict(env_file=".env", extra="ignore")

        app_name: str = "GalaBizz API"
        app_env: str = "local"
        log_level: str = "INFO"
        api_v1_prefix: str = "/api/v1"
        cors_origins: str = "http://localhost:5173"

        database_url: str = (
            "postgresql+psycopg://galabizz:galabizz@localhost:5432/galabizz"
        )

        data_raw_dir: Path = Path("data/raw")
        data_staging_dir: Path = Path("data/staging")
        data_output_dir: Path = Path("data/output")

except ModuleNotFoundError:  # fallback fara dependinte

    @dataclass
    class Settings:  # type: ignore[no-redef]
        app_name: str = field(default_factory=lambda: os.getenv("APP_NAME", "GalaBizz API"))
        app_env: str = field(default_factory=lambda: os.getenv("APP_ENV", "local"))
        log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
        api_v1_prefix: str = field(default_factory=lambda: os.getenv("API_V1_PREFIX", "/api/v1"))
        cors_origins: str = field(
            default_factory=lambda: os.getenv("CORS_ORIGINS", "http://localhost:5173")
        )
        database_url: str = field(
            default_factory=lambda: os.getenv(
                "DATABASE_URL",
                "postgresql+psycopg://galabizz:galabizz@localhost:5432/galabizz",
            )
        )
        data_raw_dir: Path = field(
            default_factory=lambda: Path(os.getenv("DATA_RAW_DIR", "data/raw"))
        )
        data_staging_dir: Path = field(
            default_factory=lambda: Path(os.getenv("DATA_STAGING_DIR", "data/staging"))
        )
        data_output_dir: Path = field(
            default_factory=lambda: Path(os.getenv("DATA_OUTPUT_DIR", "data/output"))
        )


settings = Settings()
