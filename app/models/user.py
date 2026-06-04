import enum
from datetime import datetime
from sqlalchemy import BigInteger, Boolean, Column, DateTime, Enum, Integer, Numeric, String
from app.core.database import Base

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    OPERATOR = "operator"
    BAKER = "baker"
    COURIER = "courier"
    CUSTOMER = "customer"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.CUSTOMER, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    personal_discount_percent = Column(Integer, default=0, nullable=False)
    total_spent = Column(Numeric(10, 2), default=0.00, nullable=False)
    telegram_id = Column(BigInteger, unique=True, nullable=True, index=True)
    is_ai = Column(Boolean, default=False, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"