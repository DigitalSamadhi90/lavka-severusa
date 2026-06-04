from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from typing import List
from pydantic import BaseModel

from app.core.database import get_db  # Импортируем готовый асинхронный get_db
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from app.api.deps import get_current_user as get_current_admin

router = APIRouter(prefix="/admin/product", tags=["Admin Products"])

class BulkVisibilityUpdate(BaseModel):
    product_ids: List[int]
    is_visible: bool

class ProductSortItem(BaseModel):
    product_id: int
    sort_order: int

@router.post("/", response_model=ProductResponse)
async def create_product(product_in: ProductCreate, db: AsyncSession = Depends(get_db)):
    product = Product(**product_in.model_dump())
    db.add(product)
    await db.commit()
    await db.refresh(product)
    return product

@router.get("/", response_model=List[ProductResponse])
async def get_products(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product))
    return result.scalars().all()

@router.get("/preview", response_model=List[ProductResponse])
async def get_product_preview(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Product).filter(Product.is_visible == True).order_by(Product.sort_order.asc())
    )
    return result.scalars().all()

@router.post("/reorder")
async def reorder_products(items: List[ProductSortItem], db: AsyncSession = Depends(get_db)):
    for item in items:
        await db.execute(
            update(Product).where(Product.id == item.product_id).values(sort_order=item.sort_order)
        )
    await db.commit()
    return {"detail": "Products reordered successfully"}

@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(product_id: int, product_in: ProductUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).filter(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = product_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(product, key, value)
    
    await db.commit()
    await db.refresh(product)
    return product

@router.delete("/{product_id}")
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).filter(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    await db.delete(product)
    await db.commit()
    return {"detail": "Product deleted"}

@router.post("/bulk-visibility")
async def set_bulk_visibility(data: BulkVisibilityUpdate, db: AsyncSession = Depends(get_db)):
    await db.execute(
        update(Product).where(Product.id.in_(data.product_ids)).values(is_visible=data.is_visible)
    )
    await db.commit()
    return {"detail": f"Visibility updated for {len(data.product_ids)} products"}

@router.patch("/{product_id}/sort")
async def update_product_sort(product_id: int, sort_order: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).filter(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product.sort_order = sort_order
    await db.commit()
    return {"detail": "Sort order updated"}