# app/schemas/device.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class DeviceFingerprintCreate(BaseModel):
    """
    Схема для валидации входящего отпечатка при авторизации/запросах.
    """
    screen_resolution: Optional[str] = Field(None, example="1920x1080", max_length=50)
    canvas_hash: str = Field(..., description="SHA-256 хэш Canvas отпечатка", min_length=64, max_length=64)
    webgl_vendor: Optional[str] = Field(None, example="Intel Inc.", max_length=255)
    webgl_renderer: Optional[str] = Field(None, example="Intel(R) Iris(R) Xe Graphics", max_length=255)


class DeviceFingerprintResponse(DeviceFingerprintCreate):
    id: int
    user_id: int
    user_agent: Optional[str]
    accept_language: Optional[str]
    ip_address: Optional[str]
    is_trusted: bool
    created_at: datetime
    last_used_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """
    Схема ответа при успешной аутентификации.
    """
    access_token: str
    refresh_token: str
    token_type: str = "bearer"