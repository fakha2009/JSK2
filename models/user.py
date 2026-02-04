"""Модели пользователей и аутентификации."""
from datetime import datetime
from typing import List, Optional, TYPE_CHECKING
from enum import Enum

from sqlalchemy import (
    Column, String, Integer, Boolean, DateTime, 
    ForeignKey, Enum as SQLEnum, Text
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func

from core.database import Base

if TYPE_CHECKING:
    from .order import Order
    from .inventory import InventoryLog


class UserRole(str, Enum):
    """Роли пользователей в системе."""
    ADMIN = 'admin'          # Полный доступ
    MANAGER = 'manager'      # Управление заказами, складом
    CUSTOMER = 'customer'    # Обычный покупатель
    GUEST = 'guest'          # Незарегистрированный пользователь
    COURIER = 'courier'      # Курьер
    SUPPORT = 'support'      # Служба поддержки


class UserStatus(str, Enum):
    """Статусы пользовательских аккаунтов."""
    ACTIVE = 'active'        # Активный аккаунт
    INACTIVE = 'inactive'    # Неактивный (заблокирован)
    PENDING = 'pending'      # Ожидает подтверждения email
    SUSPENDED = 'suspended'  # Временно приостановлен


class User(Base):
    """Модель пользователя системы."""
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    
    # Основная информация
    email: Mapped[str] = mapped_column(
        String(255), 
        unique=True, 
        index=True,
        nullable=False
    )
    username: Mapped[Optional[str]] = mapped_column(
        String(50), 
        unique=True, 
        index=True,
        nullable=True
    )
    hashed_password: Mapped[str] = mapped_column(
        String(255), 
        nullable=False
    )
    
    # Персональные данные
    first_name: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True
    )
    last_name: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True
    )
    phone_number: Mapped[Optional[str]] = mapped_column(
        String(20),
        nullable=True,
        index=True
    )
    
    # Настройки и статус
    role: Mapped[UserRole] = mapped_column(
        SQLEnum(UserRole),
        default=UserRole.CUSTOMER,
        nullable=False,
        index=True
    )
    status: Mapped[UserStatus] = mapped_column(
        SQLEnum(UserStatus),
        default=UserStatus.PENDING,
        nullable=False,
        index=True
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )
    
    # Адрес
    address: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )
    
    # Даты
    last_login: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    email_verified_at: Mapped[Optional[datetime]] = mapped_column(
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
    orders: Mapped[List["Order"]] = relationship(
        "Order", 
        back_populates="user"
    )
    inventory_logs: Mapped[List["InventoryLog"]] = relationship(
        "InventoryLog", 
        back_populates="user"
    )
    
    __table_args__ = (
        Index('idx_user_email_verified', 'email', 'is_verified'),
        {
            'comment': 'Пользователи системы',
            'sqlite_autoincrement': True,
        }
    )
    
    @property
    def full_name(self) -> str:
        """Возвращает полное имя пользователя."""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username or self.email.split('@')[0]
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}', role='{self.role}')>"


class UserSession(Base):
    """Сессии пользователей для управления аутентификацией."""
    __tablename__ = "user_sessions"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, 
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    token: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
        unique=True
    )
    user_agent: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )
    ip_address: Mapped[Optional[str]] = mapped_column(
        String(45),
        nullable=True
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=func.now(),
        server_default=func.now()
    )
    
    # Связи
    user: Mapped["User"] = relationship("User")
    
    __table_args__ = (
        Index('idx_session_token_user', 'token', 'user_id'),
        {
            'comment': 'Сессии пользователей для аутентификации',
            'sqlite_autoincrement': True,
        }
    )
    
    def is_expired(self) -> bool:
        """Проверяет, истек ли срок действия сессии."""
        from datetime import datetime, timezone
        return datetime.now(timezone.utc) > self.expires_at
    
    def __repr__(self) -> str:
        return f"<UserSession(id={self.id}, user_id={self.user_id}, expires_at={self.expires_at})>"
