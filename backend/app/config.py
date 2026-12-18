from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ClipForge AI API"
    environment: str = "development"
    storage_dir: Path = Path("./uploads")
    max_upload_bytes: int = 2 * 1024 * 1024 * 1024
    allowed_origins: str = "http://localhost:3000,http://localhost:3001"
    ffmpeg_path: str = "ffmpeg"
    openai_api_key: SecretStr | None = Field(default=None, validation_alias="OPENAI_API_KEY")

    model_config = SettingsConfigDict(
        env_prefix="CLIPFORGE_",
        env_file=".env",
        extra="ignore",
    )

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
