from pydantic import BaseModel

class PromoCodeBase(BaseModel):
    code: str
    discount_percent: float
    is_active: bool = True

class PromoCodeCreate(PromoCodeBase):
    pass

class PromoCodeResponse(PromoCodeBase):
    id: int

    class Config:
        from_attributes = True