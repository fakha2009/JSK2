"""Схемы данных для работы с доставкой."""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from enum import Enum


class DeliveryMethod(str, Enum):
    """Доступные способы доставки."""
    COURIER = "курьер"
    PICKUP = "самовывоз"
    POST = "почта"
    EXPRESS = "экспресс-доставка"


class DeliveryStatus(str, Enum):
    """Статусы доставки."""
    PENDING = "в обработке"
    PROCESSING = "в пути"
    DELIVERED = "доставлено"
    CANCELLED = "отменено"
    RETURNED = "возврат"


class DeliveryBase(BaseModel):
    """Базовая схема для доставки."""
    order_id: int = Field(..., description="ID заказа")
    method: DeliveryMethod = Field(..., description="Способ доставки")
    address: Optional[str] = Field(None, description="Адрес доставки")
    status: DeliveryStatus = Field(default=DeliveryStatus.PENDING, description="Статус доставки")
    tracking_number: Optional[str] = Field(None, description="Трек-номер для отслеживания")
    notes: Optional[str] = Field(None, description="Примечания к доставке")


class DeliveryCreate(DeliveryBase):
    """Схема для создания новой доставки."""
    pass


class DeliveryUpdate(BaseModel):
    """Схема для обновления данных доставки."""
    status: Optional[DeliveryStatus] = Field(None, description="Новый статус доставки")
    tracking_number: Optional[str] = Field(None, max_length=100, description="Трек-номер")
    notes: Optional[str] = Field(None, description="Дополнительные примечания")


class DeliveryResponse(DeliveryBase):
    """Схема для ответа с информацией о доставке."""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DeliveryCostRequest(BaseModel):
    """Схема для запроса расчета стоимости доставки."""
    weight: float = Field(..., gt=0, description="Вес заказа в кг")
    distance: float = Field(..., gt=0, description="Расстояние в км")
    delivery_method: DeliveryMethod = Field(..., description="Способ доставки")
    is_urgent: bool = Field(False, description="Срочная доставка")
    has_lift: bool = Field(False, description="Необходим подъем на этаж")
    floor: int = Field(1, ge=1, le=30, description="Этаж доставки")


class DeliveryCostResponse(BaseModel):
    """Схема для ответа с расчетом стоимости доставки."""
    base_cost: float = Field(..., description="Базовая стоимость доставки")
    weight_cost: float = Field(..., description="Надбавка за вес")
    distance_cost: float = Field(..., description="Надбавка за расстояние")
    urgent_cost: float = Field(0.0, description="Надбавка за срочность")
    floor_cost: float = Field(0.0, description="Надбавка за подъем на этаж")
    total_cost: float = Field(..., description="Итоговая стоимость доставки")
    currency: str = Field("RUB", description="Валюта")
    delivery_days: int = Field(..., description="Примерное количество дней доставки")
    formula: str = Field(..., description="Формула расчета стоимости")
