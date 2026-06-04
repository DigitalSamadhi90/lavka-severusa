from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Form, Request, Body
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.device_service import DeviceService
from app.schemas.device import DeviceFingerprintCreate
from app.models.user import User  # Предполагаю, что User здесь нужен

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/key-login")
async def key_login(
    request: Request,
    password: str = Form(...), 
    file: UploadFile = File(...), 
    device_data: DeviceFingerprintCreate = Body(...),
    db: AsyncSession = Depends(get_db)
):
    # --- Твой код расшифровки файла и поиска пользователя ---
    # Предположим, что после расшифровки у тебя есть объект user:
    # user = ... 
    
    # ЛОГИКА ПРОВЕРКИ УСТРОЙСТВА
    client_ip = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent", "unknown")
    accept_lang = request.headers.get("accept-language", "unknown")
    
    # Используем DeviceService
    device = DeviceService.register_or_update_device(
        db, user_id=user.id, device_data=device_data, 
        user_agent=user_agent, accept_language=accept_lang, ip=client_ip
    )
    
    if not device.is_trusted:
        raise HTTPException(status_code=403, detail="Устройство требует одобрения администратора")
    
    return {"message": "Успешный вход"}