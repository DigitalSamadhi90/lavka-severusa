# app/models/device.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, Index
from sqlalchemy.orm import relationship
from app.core.database import Base


class DeviceFingerprint(Base):
    __tablename__ = "device_fingerprints"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Компоненты отпечатка устройства
    user_agent = Column(String(500), nullable=True)
    accept_language = Column(String(100), nullable=True)
    screen_resolution = Column(String(50), nullable=True)
    canvas_hash = Column(String(64), nullable=False, index=True)  # SHA-256 хэш canvas-отпечатка
    webgl_vendor = Column(String(255), nullable=True)
    webgl_renderer = Column(String(255), nullable=True)
    
    # Метаданные сессии
    ip_address = Column(String(45), nullable=True)  # Поддержка IPv4 и IPv6
    is_trusted = Column(Boolean, default=True, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_used_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Отношение к модели User
    user = relationship("User", backref="devices")

    # Составной индекс для быстрой проверки связки пользователя и отпечатка
    __table_args__ = (
        Index("idx_user_canvas", "user_id", "canvas_hash"),
    )

    def __repr__(self):
        return f"<DeviceFingerprint(id={self.id}, user_id={self.user_id}, canvas_hash='{self.canvas_hash[:10]}...')>"