"""Роутер для работы со складом."""
from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from core.database import get_db
from models.product import Product
from models.warehouse import WarehouseItem, InventoryLog
from schemas.warehouse import (
    WarehouseItemCreate, 
    WarehouseItemResponse,
    WarehouseItemUpdate,
    InventoryLogCreate,
    InventoryLogResponse,
    OperationType
)

router = APIRouter(prefix="/warehouse", tags=["Склад"])


@router.get("/search",
           response_model=List[dict])
async def search_warehouse_items(
    query: str = "",
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    """Поиск товаров на складе по имени товара (совместимость со script.js)."""
    stmt = (
        select(WarehouseItem, Product)
        .join(Product, WarehouseItem.product_id == Product.id)
    )
    if query:
        stmt = stmt.filter(Product.name.ilike(f"%{query}%"))
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    rows = result.all()

    # Возвращаем данные в формате, который ожидает фронт
    return [
        {
            "id": wi.id,
            "name": product.name,
            "quantity": wi.quantity,
            "location": wi.location,
            "price": product.price,
        }
        for wi, product in rows
    ]


@router.post("/", 
            response_model=WarehouseItemResponse, 
            status_code=status.HTTP_201_CREATED)
async def create_warehouse_item_root(
    payload: dict = Body(...),
    db: AsyncSession = Depends(get_db)
):
    """Добавление товара на склад (совместимость со старым фронтом)."""

    name = payload.get("name") or "Товар без названия"
    location = payload.get("location") or ""

    # Количество и цена могут прийти строками, приводим безопасно
    raw_quantity = payload.get("quantity", 0)
    raw_price = payload.get("price", 0)
    try:
        quantity = int(raw_quantity)
    except (TypeError, ValueError):
        quantity = 0
    try:
        price = float(raw_price)
    except (TypeError, ValueError):
        price = 0.0

    # Ищем или создаем товар по имени
    result = await db.execute(select(Product).where(Product.name == name))
    product = result.scalars().first()
    if product is None:
        product = Product(
            name=name,
            description=None,
            price=price,
            currency="TJS",
        )
        db.add(product)
        await db.commit()
        await db.refresh(product)

    # Создаем запись на складе
    db_item = WarehouseItem(
        product_id=product.id,
        quantity=quantity,
        location=location,
    )
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)

    return db_item


@router.get("/", 
           response_model=List[WarehouseItemResponse])
async def list_warehouse_items_root(
    skip: int = 0, 
    limit: int = 100,
    search: str = None,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(WarehouseItem)
    if search:
        stmt = stmt.filter(WarehouseItem.product.has(name_ilike=f"%{search}%"))
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("/items/", 
            response_model=WarehouseItemResponse, 
            status_code=status.HTTP_201_CREATED,
            summary="Добавить товар на склад",
            description="Добавляет новый товар на склад с указанным количеством.")
async def create_warehouse_item(
    item: WarehouseItemCreate,
    db: AsyncSession = Depends(get_db)
):
    """Добавление товара на склад."""
    db_item = WarehouseItem(**item.dict())
    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    return db_item


@router.put("/{item_id}",
           response_model=WarehouseItemResponse)
async def update_warehouse_item_root(
    item_id: int,
    item_update: WarehouseItemUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Алиас для обновления количества через /warehouse/{id} (совместимость со script.js)."""
    db_item = await db.get(WarehouseItem, item_id)
    if db_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар с указанным ID не найден",
        )

    update_data = item_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)

    db.add(db_item)
    await db.commit()
    await db.refresh(db_item)
    return db_item


@router.get("/items/", 
           response_model=List[WarehouseItemResponse],
           summary="Получить список товаров на складе",
           description="Возвращает список всех товаров на складе с возможностью поиска.")
async def list_warehouse_items(
    skip: int = 0, 
    limit: int = 100,
    search: str = None,
    db: AsyncSession = Depends(get_db)
):
    """Получение списка товаров на складе."""
    stmt = select(WarehouseItem)
    if search:
        stmt = stmt.filter(WarehouseItem.product.has(name_ilike=f"%{search}%"))
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.get("/items/{item_id}", 
           response_model=WarehouseItemResponse,
           summary="Получить информацию о товаре",
           responses={
               404: {"description": "Товар не найден"}
           })
async def get_warehouse_item(
    item_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Получение информации о конкретном товаре на складе."""
    db_item = await db.get(WarehouseItem, item_id)
    if db_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар с указанным ID не найден"
        )
    return db_item


@router.put("/items/{item_id}",
           response_model=WarehouseItemResponse,
           summary="Обновить информацию о товаре",
           responses={
               404: {"description": "Товар не найден"}
           })
async def update_warehouse_item(
    item_id: int,
    item_update: WarehouseItemUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Обновление информации о товаре на складе."""
    db_item = await db.get(WarehouseItem, item_id)
    if db_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Товар с указанным ID не найден"
        )
    
    update_data = item_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)
    
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@router.post("/inventory/log/",
            response_model=InventoryLogResponse,
            status_code=status.HTTP_201_CREATED,
            summary="Добавить запись в журнал инвентаризации",
            description="Добавляет запись о движении товара на складе.")
async def create_inventory_log(
    log: InventoryLogCreate,
    db: AsyncSession = Depends(get_db)
):
    """Добавление записи в журнал инвентаризации."""
    # Проверяем существование товара
    product = await db.get(Product, log.product_id)
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Указанный товар не найден"
        )
    
    # Создаем запись в логе
    db_log = InventoryLog(**log.dict())
    db.add(db_log)
    
    # Обновляем количество на складе
    result = await db.execute(
        select(WarehouseItem).where(WarehouseItem.product_id == log.product_id)
    )
    warehouse_item = result.scalars().first()
    if warehouse_item:
        new_quantity = warehouse_item.quantity + log.quantity_change
        if new_quantity < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Недостаточное количество товара на складе"
            )
        warehouse_item.quantity = new_quantity
        db.add(warehouse_item)
    
    await db.commit()
    await db.refresh(db_log)
    return db_log


@router.get("/inventory/log/",
           response_model=List[InventoryLogResponse],
           summary="Получить журнал инвентаризации",
           description="Возвращает записи о движении товаров на складе.")
async def list_inventory_logs(
    product_id: int = None,
    operation_type: OperationType = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Получение журнала инвентаризации с возможностью фильтрации."""
    stmt = select(InventoryLog)
    
    if product_id:
        stmt = stmt.filter(InventoryLog.product_id == product_id)
    if operation_type:
        stmt = stmt.filter(InventoryLog.operation_type == operation_type)

    stmt = stmt.order_by(InventoryLog.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(stmt)
    return result.scalars().all()
