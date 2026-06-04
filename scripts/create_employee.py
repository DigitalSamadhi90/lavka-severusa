# scripts/create_employee.py
import argparse
import asyncio
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import AsyncSessionLocal, engine, Base
from app.models.user import User, UserRole
from app.core.security import get_password_hash, generate_key_file

VALID_EMPLOYEE_ROLES = [UserRole.ADMIN, UserRole.OPERATOR, UserRole.BAKER, UserRole.COURIER]

async def create_employee(username: str, role_str: str):
    try:
        role = UserRole(role_str.lower())
    except ValueError:
        print(f"[Ошибка] Недопустимая роль: '{role_str}'. Разрешенные роли: {[r.value for r in VALID_EMPLOYEE_ROLES]}")
        return

    if role == UserRole.CUSTOMER:
        print("[Ошибка] Скрипт предназначен только для создания сотрудников, а не клиентов.")
        return

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    password = username

    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
        result = await session.execute(select(User).where(User.username == username))
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            print(f"[Ошибка] Пользователь с именем '{username}' уже существует в базе данных.")
            return

        hashed_password = get_password_hash(password)

        new_user = User(
            username=username,
            hashed_password=hashed_password,
            role=role,
            is_active=True
        )
        session.add(new_user)
        await session.flush()
        
        user_id = new_user.id

        try:
            key_content = generate_key_file(user_id=user_id, role=role.value, username=username)
        except Exception as e:
            print(f"[Ошибка] Не удалось сгенерировать ключ-файл: {e}")
            await session.rollback()
            return

        filename = f"{username}_{role.value}.key"
        try:
            with open(filename, "wb") as f:
                f.write(key_content)
        except IOError as e:
            print(f"[Ошибка] Не удалось записать файл {filename}: {e}")
            await session.rollback()
            return

        await session.commit()
        
        print(f"[Успех] Сотрудник успешно создан!")
        print(f"ID: {user_id}")
        print(f"Username: {username}")
        print(f"Роль: {role.value}")
        print(f"Ключ-файл сохранен как: {filename}")
        print(f"Важно: Паролем для авторизации по ключу является: {password}")

def main():
    parser = argparse.ArgumentParser(description="Регистрация нового сотрудника и генерация ключа доступа.")
    parser.add_argument("--username", required=True, help="Имя пользователя (используется как логин и пароль к файлу)")
    parser.add_argument("--role", required=True, help="Роль сотрудника (admin, operator, baker, courier)")
    
    args = parser.parse_args()
    asyncio.run(create_employee(username=args.username, role_str=args.role))

if __name__ == "__main__":
    main()