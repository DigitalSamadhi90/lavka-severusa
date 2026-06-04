import os
from pathlib import Path
from typing import Optional
from pydantic import Field, PostgresDsn, ValidationInfo, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Находим корень проекта (на 2 уровня выше, чем app/core/config.py)
BASE_DIR = Path(__file__).resolve().parent.parent.parent
ENV_FILE_PATH = BASE_DIR / ".env"

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE_PATH,
        env_ignore_empty=True,
        extra="ignore"
    )

    # Application Settings
    PROJECT_NAME: str = "Snape's Pantry"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days

    # PostgreSQL Database Settings
    POSTGRES_SERVER: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    POSTGRES_PORT: int = 5432
    DATABASE_URI: Optional[str] = None

    @field_validator("DATABASE_URI", mode="before")
    @classmethod
    def assemble_db_connection(cls, v: Optional[str], info: ValidationInfo) -> str:
        if isinstance(v, str) and v:
            return v
        
        # Проверяем наличие обязательных полей перед сборкой
        user = info.data.get("POSTGRES_USER")
        password = info.data.get("POSTGRES_PASSWORD")
        server = info.data.get("POSTGRES_SERVER")
        db = info.data.get("POSTGRES_DB")
        port = info.data.get("POSTGRES_PORT")

        if not all([user, password, server, db]):
            # Если данные еще не подгрузились, возвращаем заглушку, 
            # чтобы Pydantic вывел нормальную ошибку по отсутствующим полям, а не падал тут
            return ""

        return str(
            PostgresDsn.build(
                scheme="postgresql+asyncpg",
                username=user,
                password=password,
                host=server,
                port=port,
                path=f"{db}",
            )
        )

    # Redis Settings
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: Optional[str] = None

    # Telegram Bot API (Hidden Coordinator)
    TELEGRAM_BOT_TOKEN: str
    BOT_API_KEY: str


# Инициализируем объект настроек
settings = Settings()