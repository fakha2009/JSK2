"""Роутер для работы с товарами."""
from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from core.database import get_db
from models.product import Product, PriceHistory
from core.currency import Currency


router = APIRouter(prefix="/products", tags=["Товары"])


@router.get("/", response_model=List[dict])
async def list_products(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    """Получить список товаров с ценами в сомони (для вкладки 'Товары')."""
    stmt = select(Product).offset(skip).limit(limit)
    result = await db.execute(stmt)
    products = result.scalars().all()
    return [
        {
            "id": p.id,
            "name": p.name,
            # Для фронта: простое число и строка валюты
            "price": p.price,
            "currency": p.currency,
            "description": p.description,
        }
        for p in products
    ]


@router.post("/{product_id}/update-price", status_code=status.HTTP_200_OK)
async def update_product_price(
    product_id: int,
    payload: dict = Body(...),
    db: AsyncSession = Depends(get_db),
):
    """Обновить цену товара (совместимо с script.js: тело { new_price })."""

    raw_price = payload.get("new_price")
    if raw_price is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Поле new_price обязательно",
        )
    try:
        new_price = float(raw_price)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="new_price должен быть числом",
        )

    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalars().first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар не найден",
        )

    # Сохраняем историю изменения цены
    price_history = PriceHistory(
        product_id=product_id,
        old_price=product.price,
        new_price=new_price,
        change_reason="frontend update",
    )
    db.add(price_history)

    # Обновляем цену
    product.price = new_price
    db.add(product)
    await db.commit()
    await db.refresh(product)

    return {
        "message": "Цена успешно обновлена",
        "new_price": Currency(new_price, product.currency).to_dict(),
    }