"""Модели для доставки."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, DateTime, Enum
from sqlalchemy.orm import relationship
from .base import Base
import enum

class DeliveryMethod(str, enum.Enum):
    """Способы доставки."""
    COURIER = "курьер"
    PICKUP = "самовывоз"
    POST = "почта"
    EXPRESS = "экспресс-доставка"

class DeliveryStatus(str, enum.Enum):
    """Статусы доставки."""
    PENDING = "в обработке"
    PROCESSING = "в пути"
    DELIVERED = "доставлено"
    CANCELLED = "отменено"
    RETURNED = "возврат"

class Delivery(Base):
    """Доставка."""
    __tablename__ = "deliveries"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, nullable=False)
    method = Column(Enum(DeliveryMethod), nullable=False)
    address = Column(String(255))
    status = Column(Enum(DeliveryStatus), nullable=False)
    tracking_number = Column(String(100))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
