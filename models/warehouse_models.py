"""Модели для склада."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text, DateTime, Enum
from sqlalchemy.orm import relationship
from .base import Base
import enum

class InventoryOperationType(str, enum.Enum):
    """Типы операций инвентаризации."""
    RECEIPT = "поступление"
    WRITE_OFF = "списание"
    ADJUSTMENT = "корректировка"
    TRANSFER = "перемещение"
    INVENTORY = "инвентаризация"
    DEFECT = "брак"
    RETURN = "возврат"

class WarehouseItem(Base):
    """Товар на складе."""
    __tablename__ = "warehouse_items"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, default=0)
    location = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    product = relationship("Product", back_populates="inventory_items")
    inventory_logs = relationship("InventoryLog", back_populates="warehouse_item")

class InventoryLog(Base):
    """Лог инвентаризации."""
    __tablename__ = "inventory_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    warehouse_item_id = Column(Integer, ForeignKey("warehouse_items.id"), nullable=True)
    quantity_change = Column(Integer, nullable=False)
    operation_type = Column(Enum(InventoryOperationType), nullable=False)
    reference_id = Column(String(100))
    notes = Column(Text)
    user_id = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    product = relationship("Product", back_populates="inventory_logs")
    warehouse_item = relationship("WarehouseItem", back_populates="inventory_logs")
