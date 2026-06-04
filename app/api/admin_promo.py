from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import SessionLocal
from app.models.promo import PromoCode
from app.schemas.promo import PromoCodeCreate, PromoCodeResponse
from app.api.deps import get_current_admin

router = APIRouter(prefix="/admin/promo", tags=["Admin Promo"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=PromoCodeResponse)
def create_promo(promo_in: PromoCodeCreate, db: Session = Depends(get_db)):
    if db.query(PromoCode).filter(PromoCode.code == promo_in.code).first():
        raise HTTPException(status_code=400, detail="Promo code already exists")
    new_promo = PromoCode(**promo_in.model_dump())
    db.add(new_promo)
    db.commit()
    db.refresh(new_promo)
    return new_promo

@router.get("/", response_model=List[PromoCodeResponse])
def get_promos(db: Session = Depends(get_db)):
    return db.query(PromoCode).all()

@router.delete("/{promo_id}")
def delete_promo(promo_id: int, db: Session = Depends(get_db)):
    promo = db.query(PromoCode).filter(PromoCode.id == promo_id).first()
    if not promo:
        raise HTTPException(status_code=404, detail="Promo code not found")
    db.delete(promo)
    db.commit()
    return {"detail": "Promo code deleted"}