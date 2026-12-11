"""Centralized application configuration for Occasio."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Occasio"
    app_env: str = "development"

    api_v1_prefix: str = "/api/v1"

    host: str = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)

    cors_origins: str = (
        "http://localhost:5173,"
        "http://127.0.0.1:5173"
    )

    products_data_path: str = "app/data/products.json"

    recommendation_limit: int = Field(
        default=10,
        ge=1,
        le=50,
    )

    min_relevance_score: float = Field(
        default=0.05,
        ge=0.0,
        le=1.0,
    )

    @property
    def cors_origins_list(self) -> list[str]:
        """Return configured CORS origins as a clean list."""

        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]

    @property
    def products_file_path(self) -> Path:
        """Resolve the product dataset path relative to backend."""

        path = Path(self.products_data_path)

        if not path.is_absolute():
            path = BACKEND_ROOT / path

        return path.resolve()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached application settings instance."""

    return Settings()
