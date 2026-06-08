from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@db:5432/forecast"

    # Redis
    redis_url: str = "redis://redis:6379/0"

    # JWT
    secret_key: str = "change-me-to-32-bytes-random-string-here"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 30

    # Tournament
    tournament_name: str = "ЧМ-2026"
    superadmin_nickname: str = "superadmin"

    # OAuth — VK
    vk_client_id: str = ""
    vk_client_secret: str = ""
    vk_redirect_uri: str = ""

    # OAuth — Yandex
    yandex_client_id: str = ""
    yandex_client_secret: str = ""
    yandex_redirect_uri: str = ""

    # OAuth — Telegram
    telegram_bot_token: str = ""
    telegram_bot_username: str = ""

    # API-Football
    api_football_key: str = ""
    api_football_base_url: str = "https://v3.football.api-sports.io"

    # Encryption
    fernet_key: str = ""

    # CORS
    cors_origins: str = "http://localhost:5173"

    # Environment
    environment: str = "development"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]

    @property
    def is_development(self) -> bool:
        return self.environment == "development"


settings = Settings()
