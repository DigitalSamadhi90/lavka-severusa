from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.device import DeviceFingerprint
from app.core.database import AsyncSessionLocal

router = APIRouter(prefix="/admin", tags=["Administrator"])

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

@router.get("/pending-devices")
async def get_pending_devices(db: AsyncSession = Depends(get_db)):
    # Получаем устройства, ожидающие подтверждения
    result = await db.execute(
        select(DeviceFingerprint).filter(DeviceFingerprint.is_trusted == False)
    )
    return result.scalars().all()

@router.patch("/confirm-device/{device_id}")
async def confirm_device(device_id: int, db: AsyncSession = Depends(get_db)):
    # Ищем устройство
    result = await db.execute(
        select(DeviceFingerprint).filter(DeviceFingerprint.id == device_id)
    )
    device = result.scalar_one_or_none()
    
    if not device:
        raise HTTPException(status_code=404, detail="Устройство не найдено")
    
    # Подтверждаем
    device.is_trusted = True
    await db.commit()
    return {"status": "success", "message": f"Устройство {device_id} подтверждено"}