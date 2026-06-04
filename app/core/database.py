import logging
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

# Проверяем, что URI базы данных настроен
if not settings.DATABASE_URI:
    logging.critical("DATABASE_URI не сконфигурирован. Проверьте переменные окружения .env.")
    raise ValueError("DATABASE_URI settings is missing.")

# Создаем асинхронный движок SQLAlchemy
# echo=False отключает логирование всех SQL-запросов в консоль (включайте True только для отладки)
engine = create_async_engine(
    settings.DATABASE_URI,
    echo=False,
    future=True,
    pool_pre_ping=True,  # Автоматическая проверка живого соединения перед запросом
)

# Создаем фабрику асинхронных сессий
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Защита от инвалидации объектов после commit
)

# Базовый класс для всех будущих моделей ORM (User, Item, Order и т.д.)
class Base(DeclarativeBase):
    pass

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency для FastAPI. Обеспечивает генерацию и автоматическое закрытие
    асинхронной сессии базы данных для каждого HTTP-запроса.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            logging.error(f"Ошибка транзакции в рамках сессии БД: {str(e)}")
            await session.rollback()
            raise e
        finally:
            await session.close()