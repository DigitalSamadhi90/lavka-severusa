from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from app.core.database import Base

class SecurityAlert(Base):
    __tablename__ = "security_alerts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True)
    ip_address = Column(String(45), nullable=True)
    event_type = Column(String(50), nullable=False) # 'untrusted_device_login', 'failed_decrypt'
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)