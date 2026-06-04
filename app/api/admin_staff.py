from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse
from app.api.deps import get_current_user as get_current_admin # Единое имя
from app.core.security import get_password_hash

router = APIRouter(prefix="/admin/staff", tags=["Admin Staff"])

@router.get("/", response_model=List[UserResponse])
async def get_staff(db: AsyncSession = Depends(get_db), admin: User = Depends(get_current_admin)):
    result = await db.execute(select(User).filter(User.role != "admin"))
    return result.scalars().all()

@router.post("/", response_model=UserResponse)
async def create_staff(user_in: UserCreate, db: AsyncSession = Depends(get_db), admin: User = Depends(get_current_admin)):
    # Проверка на существование
    result = await db.execute(select(User).filter(User.username == user_in.username))
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    hashed_password = get_password_hash(user_in.password)
    new_staff = User(
        username=user_in.username,
        hashed_password=hashed_password,
        role=user_in.role
    )
    db.add(new_staff)
    await db.commit()
    await db.refresh(new_staff)
    return new_staff

@router.delete("/{user_id}")
async def delete_staff(user_id: int, db: AsyncSession = Depends(get_db), admin: User = Depends(get_current_admin)):
    result = await db.execute(select(User).filter(User.id == user_id, User.role != "admin"))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="Staff member not found")
    
    await db.delete(user)
    await db.commit()
    return {"detail": "Staff member deleted"}