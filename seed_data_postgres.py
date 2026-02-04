"""Скрипт для добавления тестовых данных в PostgreSQL."""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import selectinload
from models.base import Base
from models.product import Product, PriceHistory
from models.warehouse_models import WarehouseItem, InventoryLog, InventoryOperationType
from models.delivery_models import Delivery, DeliveryStatus, DeliveryMethod
from core.config import settings
import random
from datetime import datetime, timedelta

async def create_test_data():
    """Создает тестовые данные для демонстрации."""
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # Создаем тестовые товары
        products = []
        for i in range(1, 11):
            product = Product(
                name=f"Мебель JYSK {i}",
                description=f"Описание мебели JYSK номер {i}",
                price=random.uniform(100, 5000),
                currency="TJS"
            )
            products.append(product)
            session.add(product)
        
        await session.commit()
        
        # Создаем записи на складе
        for product in products:
            warehouse_item = WarehouseItem(
                product_id=product.id,
                quantity=random.randint(10, 100),
                location=f"Склад А-0{random.randint(1, 9)}"
            )
            session.add(warehouse_item)
        
        await session.commit()
        
        # Создаем историю цен
        for product in products:
            for j in range(3):
                price_history = PriceHistory(
                    product_id=product.id,
                    old_price=product.price * (1 + random.uniform(-0.2, 0.2)),
                    new_price=product.price,
                    change_reason=f"Корректировка цены #{j+1}"
                )
                session.add(price_history)
        
        await session.commit()
        
        # Создаем тестовые доставки
        for i in range(1, 6):
            delivery = Delivery(
                order_id=i,
                method=random.choice(list(DeliveryMethod)),
                address=f"г. Душанбе, ул. Рудаки, {i}",
                status=random.choice(list(DeliveryStatus)),
                tracking_number=f"TN{random.randint(100000, 999999)}"
            )
            session.add(delivery)
        
        await session.commit()
        
        # Создаем логи инвентаризации
        for product in products[:5]:
            log = InventoryLog(
                product_id=product.id,
                quantity_change=random.randint(-5, 10),
                operation_type=random.choice([
                    InventoryOperationType.RECEIPT,
                    InventoryOperationType.WRITE_OFF,
                    InventoryOperationType.ADJUSTMENT
                ]),
                reference_id=f"DOC{random.randint(1000, 9999)}"
            )
            session.add(log)
        
        await session.commit()
        print("Тестовые данные успешно добавлены!")
        
        # Показываем статистику
        product_count = len(products)
        warehouse_count = product_count
        price_history_count = product_count * 3
        delivery_count = 5
        log_count = 5
        
        print(f"Создано:")
        print(f"  - Товаров: {product_count}")
        print(f"  - Записей на складе: {warehouse_count}")
        print(f"  - Записей истории цен: {price_history_count}")
        print(f"  - Доставок: {delivery_count}")
        print(f"  - Логов инвентаризации: {log_count}")
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(create_test_data())
