import sys
import os
import base64
import hashlib
import asyncio
from sqlalchemy import text

# Добавляем путь, чтобы импортировать из app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.core.database import AsyncSessionLocal
from app.core.config import settings
from cryptography.fernet import Fernet

async def update_key():
    username = "ivan"
    
    # 1. Берем хэш из БД через ваш рабочий конфиг
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            text("SELECT hashed_password FROM users WHERE username = :username"),
            {"username": username}
        )
        hashed_pwd = result.scalar()
    
    if not hashed_pwd:
        print(f"Пользователь {username} не найден!")
        return

    # 2. Шифруем
    key_32 = base64.urlsafe_b64encode(hashlib.sha256(settings.SECRET_KEY.encode()).digest())
    fernet = Fernet(key_32)
    
    with open(f"{username}_operator.key", "wb") as f:
        f.write(fernet.encrypt(hashed_pwd.encode()))
    
    print(f"Ключ для {username} обновлен хэшем из БД.")

if __name__ == "__main__":
    asyncio.run(update_key())