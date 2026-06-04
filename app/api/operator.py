from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.transaction import Transaction
from app.models.wallet import Wallet
from app.core.database import AsyncSessionLocal

router = APIRouter(prefix="/operator", tags=["Operator"])

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

@router.get("/deposit-requests")
async def get_deposit_requests(db: AsyncSession = Depends(get_db)):
    # Получаем все транзакции типа 'deposit' со статусом 'pending'
    result = await db.execute(
        select(Transaction).filter(Transaction.type == "deposit", Transaction.status == "pending")
    )
    return result.scalars().all()

@router.patch("/approve/{transaction_id}")
async def approve_deposit(transaction_id: int, db: AsyncSession = Depends(get_db)):
    # Ищем транзакцию
    result = await db.execute(select(Transaction).filter(Transaction.id == transaction_id))
    transaction = result.scalar_one_or_none()
    
    if not transaction or transaction.status != "pending":
        raise HTTPException(status_code=404, detail="Заявка не найдена или уже обработана")
    
    # Ищем кошелек
    wallet = await db.get(Wallet, transaction.wallet_id)
    
    # Обновляем статус и баланс
    transaction.status = "completed"
    wallet.balance += transaction.amount
    
    await db.commit()
    return {"status": "success", "message": "Депозит подтвержден"}