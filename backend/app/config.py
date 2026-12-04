"""Environment-based configuration. No secrets are hard-coded here."""
from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    gemini_api_key: str = ""
    # Default model; override with GEMINI_MODEL in .env if needed.
    gemini_model: str = "gemini-3.5-flash-lite"
    allowed_origins: str = "http://localhost:3000"
    max_upload_size_mb: int = 5
    gemini_timeout_seconds: int = 60

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    # lru_cache keeps one instance per process; tests can override via env.
    return Settings()
