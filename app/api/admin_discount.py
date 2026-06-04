from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.database import SessionLocal
from app.models.user import User
from app.api.deps import get_current_admin

router = APIRouter(prefix="/admin/discount", tags=["Admin Discount"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class DiscountUpdate(BaseModel):
    user_id: int
    percent: float

@router.post("/set")
def set_user_discount(data: DiscountUpdate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.discount_percent = data.percent
    db.commit()
    return {"detail": f"Discount set to {data.percent}% for {user.username}"}