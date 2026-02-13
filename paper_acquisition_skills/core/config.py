"""Paper Acquisition Skills - Core Configuration."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_name: str = "Paper Acquisition Skills"
    app_version: str = "0.1.0"
    debug: bool = Field(default=False, alias="DEBUG")

    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://pas:pas_secret@localhost:5432/pas_db",
        alias="DATABASE_URL",
    )
    database_echo: bool = False

    # Meilisearch
    meilisearch_url: str = Field(
        default="http://localhost:7700",
        alias="MEILISEARCH_URL",
    )
    meilisearch_api_key: str = Field(
        default="pas_meili_master_key",
        alias="MEILISEARCH_API_KEY",
    )

    # Redis
    redis_url: str = Field(
        default="redis://localhost:6379",
        alias="REDIS_URL",
    )

    # File Storage
    upload_dir: Path = Field(default=Path("./uploads"))
    max_upload_size: int = 100 * 1024 * 1024  # 100MB

    # External APIs
    openalex_api_key: str | None = Field(default=None, alias="OPENALEX_API_KEY")
    semantic_scholar_api_key: str | None = Field(
        default=None,
        alias="SEMANTIC_SCHOLAR_API_KEY",
    )

    # Security
    secret_key: str = Field(default="your-secret-key-here", alias="SECRET_KEY")
    access_token_expire_minutes: int = 60 * 24 * 7  # 7 days

    @property
    def async_database_url(self) -> str:
        """Get async database URL."""
        return self.database_url


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
