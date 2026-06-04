from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.device import DeviceFingerprint
from app.models.security_alert import SecurityAlert
from app.schemas.device import DeviceFingerprintCreate

class DeviceService:
    @staticmethod
    def register_or_update_device(db: Session, user_id: int, device_data: DeviceFingerprintCreate, user_agent: str, accept_language: str, ip: str) -> DeviceFingerprint:
        device = db.query(DeviceFingerprint).filter(
            DeviceFingerprint.user_id == user_id,
            DeviceFingerprint.canvas_hash == device_data.canvas_hash
        ).first()

        if device:
            device.last_used_at = func.now()
            db.commit()
            db.refresh(device)
            return device
        
        # Если устройство новое — создаем запись и алерт
        new_device = DeviceFingerprint(
            user_id=user_id, 
            user_agent=user_agent, 
            accept_language=accept_language,
            ip_address=ip, 
            canvas_hash=device_data.canvas_hash,
            screen_resolution=device_data.screen_resolution,
            webgl_vendor=device_data.webgl_vendor, 
            webgl_renderer=device_data.webgl_renderer,
            is_trusted=False
        )
        db.add(new_device)
        db.commit()
        db.refresh(new_device)

        # Запись алерта для админа
        alert = SecurityAlert(
            user_id=user_id, 
            ip_address=ip, 
            event_type="untrusted_device_login",
            details=f"Новое устройство: {device_data.canvas_hash} с IP {ip}"
        )
        db.add(alert)
        db.commit()
        
        return new_device