"""Роутер для работы с доставкой."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from core.database import get_db
from models.delivery_models import Delivery
from schemas.delivery import (
    DeliveryCreate,
    DeliveryResponse,
    DeliveryUpdate,
    DeliveryCostRequest,
    DeliveryCostResponse,
    DeliveryStatus
)

router = APIRouter(prefix="/delivery", tags=["Доставка"])


@router.post("/", 
            response_model=DeliveryResponse,
            status_code=status.HTTP_201_CREATED,
            summary="Создать заявку на доставку",
            description="Создает новую заявку на доставку заказа.")
async def create_delivery(
    delivery: DeliveryCreate,
    db: Session = Depends(get_db)
):
    """Создание новой заявки на доставку."""
    db_delivery = Delivery(**delivery.dict())
    db.add(db_delivery)
    db.commit()
    db.refresh(db_delivery)
    return db_delivery


@router.get("/{delivery_id}",
           response_model=DeliveryResponse,
           summary="Получить информацию о доставке",
           responses={
               404: {"description": "Доставка не найдена"}
           })
async def get_delivery(
    delivery_id: int,
    db: Session = Depends(get_db)
):
    """Получение информации о конкретной доставке."""
    db_delivery = db.get(Delivery, delivery_id)
    if db_delivery is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Доставка с указанным ID не найдена"
        )
    return db_delivery


@router.put("/{delivery_id}",
           response_model=DeliveryResponse,
           summary="Обновить информацию о доставке",
           responses={
               404: {"description": "Доставка не найдена"}
           })
async def update_delivery(
    delivery_id: int,
    delivery_update: DeliveryUpdate,
    db: Session = Depends(get_db)
):
    """Обновление информации о доставке."""
    db_delivery = db.get(Delivery, delivery_id)
    if db_delivery is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Доставка с указанным ID не найдена"
        )
    
    update_data = delivery_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_delivery, field, value)
    
    db.add(db_delivery)
    db.commit()
    db.refresh(db_delivery)
    return db_delivery


@router.post("/calculate-cost/",
            response_model=DeliveryCostResponse,
            summary="Рассчитать стоимость доставки",
            description="Рассчитывает стоимость доставки на основе параметров заказа.")
async def calculate_delivery_cost(
    request: DeliveryCostRequest,
    db: Session = Depends(get_db)
):
    """Расчет стоимости доставки."""
    # Базовая стоимость доставки
    base_cost = 300.0
    
    # Надбавка за вес (50 руб/кг)
    weight_cost = request.weight * 50
    
    # Надбавка за расстояние (20 руб/км)
    distance_cost = request.distance * 20
    
    # Надбавка за срочность (50% от базовой стоимости)
    urgent_cost = base_cost * 0.5 if request.is_urgent else 0
    
    # Надбавка за подъем на этаж (100 руб/этаж, начиная со 2-го)
    floor_cost = max(0, (request.floor - 1)) * 100 if request.has_lift else 0
    
    # Итоговая стоимость
    total_cost = base_cost + weight_cost + distance_cost + urgent_cost + floor_cost
    
    # Округляем до 2 знаков после запятой
    total_cost = round(total_cost, 2)
    
    # Примерное количество дней доставки
    if request.distance <= 20:
        delivery_days = 1
    elif request.distance <= 100:
        delivery_days = 2
    else:
        delivery_days = 3 + (request.distance // 200)
    
    if request.is_urgent:
        delivery_days = max(1, delivery_days - 1)
    
    return {
        "base_cost": base_cost,
        "weight_cost": weight_cost,
        "distance_cost": distance_cost,
        "urgent_cost": urgent_cost,
        "floor_cost": floor_cost,
        "total_cost": total_cost,
        "currency": "RUB",
        "delivery_days": delivery_days,
        "formula": f"Базовая стоимость ({base_cost} руб.) + Вес ({request.weight} кг × 50) + Расстояние ({request.distance} км × 20)" + 
                  (f" + Срочная доставка ({urgent_cost} руб.)" if urgent_cost else "") +
                  (f" + Подъем на этаж ({floor_cost} руб.)" if floor_cost else "")
    }


@router.get("/order/{order_id}",
           response_model=List[DeliveryResponse],
           summary="Получить доставки по номеру заказа",
           description="Возвращает список всех доставок для указанного заказа.")
async def get_deliveries_by_order(
    order_id: int,
    db: Session = Depends(get_db)
):
    """Получение списка доставок по номеру заказа."""
    return db.query(Delivery).filter(Delivery.order_id == order_id).all()


@router.patch("/{delivery_id}/status/{status}",
             response_model=DeliveryResponse,
             summary="Изменить статус доставки",
             responses={
                 404: {"description": "Доставка не найдена"},
                 400: {"description": "Некорректный статус"}
             })
async def update_delivery_status(
    delivery_id: int,
    status: DeliveryStatus,
    db: Session = Depends(get_db)
):
    """Изменение статуса доставки."""
    db_delivery = db.get(Delivery, delivery_id)
    if db_delivery is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Доставка с указанным ID не найдена"
        )
    
    # Здесь можно добавить дополнительную логику валидации смены статусов
    db_delivery.status = status
    db.add(db_delivery)
    db.commit()
    db.refresh(db_delivery)
    return db_delivery