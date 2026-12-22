"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "UroVivia — Prostate & Urinary Health Support & Awareness"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-4-hydrogen"
    gemini_tts_model: str = "gemini-3.8-flash-lite-tts"
    gemini_tts_voice: str = "Kore"
    enable_google_search: bool = False
    session_ttl_minutes: int = 45
    database_url: str = ""
    vault_sqlite_path: str = "urovivia_vault.db"
    auth_secret_key: str = ""
    host: str = "0.0.0.0"
    port: int = 8000

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def is_demo_mode(self) -> bool:
        return not bool(self.gemini_api_key.strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()
