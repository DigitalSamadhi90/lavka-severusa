from datetime import datetime
from sqlalchemy import Column, Integer, Numeric, String, DateTime, ForeignKey
from app.core.database import Base

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    wallet_id = Column(Integer, ForeignKey("wallets.id", ondelete="CASCADE"), nullable=False)
    amount = Column(Numeric(precision=12, scale=2), nullable=False)
    type = Column(String(20), nullable=False)  # 'deposit', 'withdrawal', 'purchase'
    status = Column(String(20), default="pending")  # 'pending', 'completed', 'cancelled'
    created_at = Column(DateTime, default=datetime.utcnow)