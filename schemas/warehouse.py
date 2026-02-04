"""Схемы данных для работы со складом."""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from enum import Enum


class OperationType(str, Enum):
    """Типы операций с товаром на складе."""
    STOCK_IN = "поступление"
    STOCK_OUT = "списание"
    ADJUSTMENT = "корректировка"
    TRANSFER = "перемещение"
    STOCK_TAKE = "инвентаризация"
    DAMAGED = "брак"
    RETURNED = "возврат"


class WarehouseItemBase(BaseModel):
    """Базовая схема для товара на складе."""
    product_id: int = Field(..., description="ID товара")
    quantity: int = Field(..., ge=0, description="Количество товара")
    location: Optional[str] = Field(None, max_length=100, description="Местоположение на складе")


class WarehouseItemCreate(WarehouseItemBase):
    """Схема для создания записи о товаре на складе."""
    pass


class WarehouseItemUpdate(BaseModel):
    """Схема для обновления записи о товаре на складе."""
    quantity: Optional[int] = Field(None, ge=0, description="Новое количество товара")
    location: Optional[str] = Field(None, max_length=100, description="Новое местоположение")


class WarehouseItemResponse(WarehouseItemBase):
    """Схема для ответа с информацией о товаре на складе."""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class InventoryLogBase(BaseModel):
    """Базовая схема для лога инвентаризации."""
    product_id: int = Field(..., description="ID товара")
    warehouse_item_id: Optional[int] = Field(None, description="ID записи на складе")
    quantity_change: int = Field(..., description="Изменение количества (положительное или отрицательное)")
    operation_type: OperationType = Field(..., description="Тип операции")
    reference_id: Optional[str] = Field(None, max_length=100, description="Номер документа-основания")
    notes: Optional[str] = Field(None, description="Примечания к операции")


class InventoryLogCreate(InventoryLogBase):
    """Схема для создания записи в логе инвентаризации."""
    pass


class InventoryLogResponse(InventoryLogBase):
    """Схема для ответа с записью из лога инвентаризации."""
    id: int
    created_at: datetime
    user_id: Optional[int] = Field(None, description="ID пользователя, выполнившего операцию")

    class Config:
        from_attributes = True
