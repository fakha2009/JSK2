"""
Модели базы данных для приложения.

Этот пакет содержит все модели SQLAlchemy, используемые в приложении.
"""
from .base import Base
from .product import Product, PriceHistory
from .warehouse_models import WarehouseItem, InventoryLog, InventoryOperationType
from .delivery_models import Delivery, DeliveryStatus, DeliveryMethod

# Регистрируем все модели для корректной работы миграций
__all__ = [
    # Базовые классы
    'Base',
    
    # Товары
    'Product',
    'PriceHistory',
    
    # Склад
    'WarehouseItem',
    'InventoryLog',
    'InventoryOperationType',
    
    # Доставка
    'Delivery',
    'DeliveryStatus',
    'DeliveryMethod',
]
