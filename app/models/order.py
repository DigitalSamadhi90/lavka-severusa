import enum
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from app.core.database import Base

class OrderStatus(str, enum.Enum):
    PENDING = "pending"           # Ожидает подтверждения оператора
    PAID = "paid"                 # Оплачен (списаны средства)
    IN_PRODUCTION = "in_production" # В пекарне
    READY = "ready"               # Готов к выдаче
    DELIVERING = "delivering"     # У курьера
    COMPLETED = "completed"       # Завершен
    CANCELLED = "cancelled"       # Отменен

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # JSON поле для хранения списка товаров: [{"product_id": 1, "quantity": 2, "price": 100}, ...]
    items = Column(JSON, nullable=False)
    
    total_price = Column(Float, nullable=False)
    promo_code = Column(String, nullable=True)
    status = Column(String, default=OrderStatus.PENDING.value)
    
    address = Column(String, nullable=False)
    comment = Column(String, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())