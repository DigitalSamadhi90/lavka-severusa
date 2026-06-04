# alembic/env.py
import asyncio
import logging
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

# 1. Импортируем объект настроек приложения и базовый класс моделей
from app.core.config import settings
from app.core.database import Base

# Явный импорт всех моделей проекта для регистрации их в Base.metadata перед генерацией миграций
from app.models.user import User
from app.models.device import DeviceFingerprint

# Это объект конфигурации Alembic, предоставляющий доступ к значениям в alembic.ini
config = context.config

# Настраиваем логирование, если файл конфигурации указан
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 2. Указываем метаданные моделей для работы автомиграций (alembic revision --autogenerate)
target_metadata = Base.metadata

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    # Подставляем URL из нашего pydantic-config динамически
    url = settings.DATABASE_URI
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    # Получаем конфигурацию alembic.ini в виде словаря
    configuration = config.get_section(config.config_ini_section) or {}
    # Динамически перезаписываем URL базы данных актуальным значением из .env
    configuration["sqlalchemy.url"] = settings.DATABASE_URI

    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())