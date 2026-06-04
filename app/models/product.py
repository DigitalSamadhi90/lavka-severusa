# Было: from app.database import Base
# Стало:
from app.core.database import Base

from sqlalchemy import Column, Integer, String, Float, Boolean, Text

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    description = Column(Text, nullable=True)
    photo_url = Column(String, nullable=True)
    stock = Column(Integer, default=0)
    is_visible = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)

    def __repr__(self):
        return f"<Product(name='{self.name}', price={self.price})>"