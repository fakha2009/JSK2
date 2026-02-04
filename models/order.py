"""Модели заказов и корзин."""
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Optional, TYPE_CHECKING

from sqlalchemy import (
    Column, Integer, String, Numeric, ForeignKey, DateTime, 
    Enum as SQLEnum, Text, CheckConstraint, Index
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func

from core.database import Base

if TYPE_CHECKING:
    from .user import User
    from .product import Product
    from .delivery import Delivery


class OrderStatus(str, Enum):
    """Статусы заказов."""
    CART = 'cart'                   # Корзина (еще не оформлен)
    PENDING = 'pending'             # Ожидает подтверждения
    PROCESSING = 'processing'       # В обработке
    CONFIRMED = 'confirmed'         # Подтвержден
    PAID = 'paid'                   # Оплачен
    SHIPPED = 'shipped'             # Отправлен
    DELIVERED = 'delivered'         # Доставлен
    CANCELLED = 'cancelled'         # Отменен
    REFUNDED = 'refunded'           # Возвращен
    FAILED = 'failed'               # Не удался


class PaymentMethod(str, Enum):
    """Способы оплаты."""
    CASH = 'cash'                   # Наличные
    CARD = 'card'                   # Банковская карта
    ONLINE = 'online'               # Онлайн-оплата
    BANK_TRANSFER = 'bank_transfer' # Банковский перевод
    INSTALLMENT = 'installment'     # Рассрочка


class Order(Base):
    """Модель заказа."""
    __tablename__ = "orders"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, 
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Информация о заказе
    order_number: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False
    )
    status: Mapped[OrderStatus] = mapped_column(
        SQLEnum(OrderStatus),
        default=OrderStatus.CART,
        nullable=False,
        index=True
    )
    
    # Информация о доставке
    shipping_address: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )
    shipping_method: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True
    )
    shipping_cost: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        default=0,
        server_default='0',
        nullable=False
    )
    
    # Информация об оплате
    payment_method: Mapped[Optional[PaymentMethod]] = mapped_column(
        SQLEnum(PaymentMethod),
        nullable=True
    )
    payment_status: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
        default='pending'
    )
    payment_id: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )
    
    # Цены
    subtotal: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        default=0,
        server_default='0',
        nullable=False
    )
    tax_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        default=0,
        server_default='0',
        nullable=False
    )
    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        default=0,
        server_default='0',
        nullable=False
    )
    total: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        default=0,
        server_default='0',
        nullable=False
    )
    
    # Дополнительная информация
    notes: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )
    
    # Даты
    ordered_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    paid_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=func.now(),
        server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=func.now(),
        onupdate=func.now(),
        server_default=func.now()
    )
    
    # Связи
    user: Mapped["User"] = relationship("User", back_populates="orders")
    items: Mapped[List["OrderItem"]] = relationship(
        "OrderItem", 
        back_populates="order",
        cascade="all, delete-orphan"
    )
    delivery: Mapped[Optional["Delivery"]] = relationship(
        "Delivery", 
        back_populates="order",
        uselist=False,
        cascade="all, delete-orphan"
    )
    
    __table_args__ = (
        Index('idx_order_user_status', 'user_id', 'status'),
        Index('idx_order_number', 'order_number', unique=True),
        {
            'comment': 'Заказы пользователей',
            'sqlite_autoincrement': True,
        }
    )
    
    def calculate_totals(self) -> None:
        """Пересчитывает итоговые суммы заказа."""
        self.subtotal = sum(
            item.price * item.quantity 
            for item in self.items
        )
        self.total = (
            self.subtotal 
            + self.shipping_cost 
            + self.tax_amount 
            - self.discount_amount
        )
    
    def add_item(self, product: 'Product', quantity: int = 1) -> 'OrderItem':
        """Добавляет товар в заказ."""
        from .order_item import OrderItem
        
        # Проверяем, есть ли уже такой товар в заказе
        for item in self.items:
            if item.product_id == product.id:
                item.quantity += quantity
                return item
        
        # Если товара еще нет в заказе, создаем новую позицию
        order_item = OrderItem(
            order=self,
            product=product,
            product_name=product.name,
            price=product.price,
            quantity=quantity,
        )
        self.items.append(order_item)
        return order_item
    
    def __repr__(self) -> str:
        return f"<Order(id={self.id}, order_number='{self.order_number}', status='{self.status}')>"


class OrderItem(Base):
    """Позиции в заказе."""
    __tablename__ = "order_items"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    order_id: Mapped[int] = mapped_column(
        Integer, 
        ForeignKey('orders.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    product_id: Mapped[Optional[int]] = mapped_column(
        Integer, 
        ForeignKey('products.id', ondelete='SET NULL'),
        nullable=True,
        index=True
    )
    
    # Информация о товаре (дублируется на случай изменения товара)
    product_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    product_sku: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True
    )
    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )
    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1
    )
    
    # Скидка на позицию
    discount_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        default=0,
        server_default='0',
        nullable=False
    )
    
    # Дополнительная информация
    notes: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )
    
    # Связи
    order: Mapped["Order"] = relationship("Order", back_populates="items")
    product: Mapped[Optional["Product"]] = relationship("Product")
    
    __table_args__ = (
        Index('idx_order_item_product', 'order_id', 'product_id'),
        CheckConstraint('quantity > 0', name='check_quantity_positive'),
        {
            'comment': 'Позиции в заказах',
            'sqlite_autoincrement': True,
        }
    )
    
    @property
    def total_price(self) -> Decimal:
        """Общая стоимость позиции."""
        return (self.price * self.quantity) - self.discount_amount
    
    def __repr__(self) -> str:
        return f"<OrderItem(id={self.id}, product='{self.product_name}', quantity={self.quantity})>"
