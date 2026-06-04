from pydantic import BaseModel
from typing import Optional

class ProductBase(BaseModel):
    name: str
    price: float
    description: Optional[str] = None
    photo_url: Optional[str] = None
    stock: int = 0
    is_visible: bool = True
    sort_order: int = 0

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None
    description: Optional[str] = None
    photo_url: Optional[str] = None
    stock: Optional[int] = None
    is_visible: Optional[bool] = None
    sort_order: Optional[int] = None

class ProductResponse(ProductBase):
    id: int

    class Config:
        from_attributes = True