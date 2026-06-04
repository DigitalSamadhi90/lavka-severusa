# app/api/deps.py
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import SECRET_KEY, ALGORITHM
from app.models.user import User, UserRole

# Настраиваем схему извлечения токена из заголовка Authorization: Bearer <token>
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/key-login")

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    x_device_canvas: str = Header(..., alias="X-Device-Canvas", description="Текущий Canvas отпечаток устройства"),
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Зависимость для проверки JWT-токена и валидации Device Fingerprint.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не удалось валидировать учетные данные.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # 1. Декодируем JWT
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        token_canvas_hash: str = payload.get("canvas_hash")
        token_type: str = payload.get("type")
        
        if user_id is None or token_canvas_hash is None or token_type != "access":
            raise credentials_exception
            
    except JWTError:
        raise credentials_exception

    # 2. Строгая проверка Device Fingerprint (Защита от перехвата сессии)
    if token_canvas_hash != x_device_canvas:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Доступ заблокирован: отпечаток устройства не совпадает с токеном сессии."
        )

    # 3. Извлекаем пользователя из БД
    result = await db.execute(select(User).where(User.id == int(user_id)))
    user = result.scalar_one_or_none()
    
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователь не найден.")
        
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Учетная запись заблокирована.")
        
    return user


class RoleChecker:
    """
    Фабрика зависимостей для проверки ролей пользователей.
    """
    def __init__(self, allowed_roles: list[UserRole]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Недостаточно прав для выполнения данной операции."
            )
        return current_user