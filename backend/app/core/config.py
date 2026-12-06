from functools import lru_cache
from pathlib import Path
from typing import List
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]
REPO_ROOT = BASE_DIR.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "CareerIQ"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    SECRET_KEY: str = "dev-only-insecure-secret-change-me-before-prod"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    DATABASE_URL: str = f"sqlite:///{(BASE_DIR / 'careeriq.db').as_posix()}"

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    MAX_RESUME_SIZE_MB: int = 5
    UPLOAD_DIR: str = str(BASE_DIR / "uploads")

    RATE_LIMIT_AUTH_PER_MINUTE: int = 20
    RATE_LIMIT_ANALYZE_PER_MINUTE: int = 30

    MATCH_WEIGHT_SKILLS: float = 0.65
    MATCH_WEIGHT_TFIDF: float = 0.35

    # Optional external APIs (disabled unless configured)
    ADZUNA_APP_ID: str | None = None
    ADZUNA_APP_KEY: str | None = None
    BLS_API_KEY: str | None = None

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def max_resume_bytes(self) -> int:
        return self.MAX_RESUME_SIZE_MB * 1024 * 1024

    @property
    def data_dir(self) -> Path:
        return REPO_ROOT / "data"

    @field_validator("MATCH_WEIGHT_SKILLS", "MATCH_WEIGHT_TFIDF")
    @classmethod
    def validate_weight(cls, v: float) -> float:
        if not 0.0 <= v <= 1.0:
            raise ValueError("Match weights must be between 0.0 and 1.0")
        return v


@lru_cache
def get_settings() -> Settings:
    return Settings()
