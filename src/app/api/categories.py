from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..models.category import Category
from ..schemas.category import CategoryCreate, CategoryRead
from typing import List
from ..db.database import get_session
from ..services.security import is_admin

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.post("/create", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
async def create_category(
        category: CategoryCreate,
        db: AsyncSession = Depends(get_session),
        _: None = Depends(is_admin)
):
    existing = await db.execute(select(Category).where(Category.name == category.name))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Категория с таким названием уже существует")

    new_category = Category(name=category.name)
    try:
        db.add(new_category)
        await db.commit()
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Не удалось создать категорию")

    await db.refresh(new_category)

    return new_category


@router.get("/", response_model=List[CategoryRead])
async def get_categories(db: AsyncSession = Depends(get_session)):
    result = await db.execute(select(Category))
    categories = result.scalars().all()
    return categories
