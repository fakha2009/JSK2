"""Модели категорий товаров."""
from datetime import datetime
from typing import List, Optional, TYPE_CHECKING

from sqlalchemy import (
    Column, Integer, String, Text, ForeignKey, 
    Boolean, DateTime, Index
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func

from core.database import Base

if TYPE_CHECKING:
    from .product import Product


class Category(Base):
    """Модель категории товаров."""
    __tablename__ = "categories"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    parent_id: Mapped[Optional[int]] = mapped_column(
        Integer, 
        ForeignKey('categories.id', ondelete='SET NULL'),
        nullable=True,
        index=True
    )
    
    # Основная информация
    name: Mapped[str] = mapped_column(
        String(100), 
        nullable=False,
        index=True
    )
    slug: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False
    )
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True
    )
    
    # Изображение
    image_url: Mapped[Optional[str]] = mapped_column(
        String(512),
        nullable=True
    )
    
    # Настройки отображения
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        server_default='1',
        index=True
    )
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        server_default='0',
        index=True
    )
    
    # Мета-данные
    meta_title: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True
    )
    meta_description: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True
    )
    meta_keywords: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True
    )
    
    # Даты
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
    parent: Mapped[Optional["Category"]] = relationship(
        "Category", 
        remote_side=[id],
        back_populates="children",
        uselist=False
    )
    children: Mapped[List["Category"]] = relationship(
        "Category",
        back_populates="parent",
        cascade="all, delete-orphan"
    )
    products: Mapped[List["Product"]] = relationship(
        "Product", 
        back_populates="category"
    )
    
    __table_args__ = (
        Index('idx_category_parent_active', 'parent_id', 'is_active'),
        {
            'comment': 'Категории товаров',
            'sqlite_autoincrement': True,
        }
    )
    
    @property
    def full_path(self) -> str:
        """Возвращает полный путь к категории."""
        if self.parent:
            return f"{self.parent.full_path} / {self.name}"
        return self.name
    
    def get_breadcrumbs(self) -> List[dict]:
        """Возвращает хлебные крошки для навигации."""
        breadcrumbs = []
        category = self
        
        while category:
            breadcrumbs.append({
                'id': category.id,
                'name': category.name,
                'slug': category.slug
            })
            category = category.parent
        
        return list(reversed(breadcrumbs))
    
    def __repr__(self) -> str:
        return f"<Category(id={self.id}, name='{self.name}')>"


class CategoryAttribute(Base):
    """Атрибуты категорий для фильтрации товаров."""
    __tablename__ = "category_attributes"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    category_id: Mapped[int] = mapped_column(
        Integer, 
        ForeignKey('categories.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Название атрибута
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )
    
    # Тип атрибута (текст, число, список и т.д.)
    attribute_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default='text',
        server_default='text'
    )
    
    # Дополнительные настройки
    is_required: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        server_default='0'
    )
    is_filterable: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        server_default='1',
        index=True
    )
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        server_default='0'
    )
    
    # Связи
    category: Mapped["Category"] = relationship("Category", back_populates="attributes")
    values: Mapped[List["CategoryAttributeValue"]] = relationship(
        "CategoryAttributeValue",
        back_populates="attribute",
        cascade="all, delete-orphan"
    )
    
    __table_args__ = (
        Index('idx_category_attribute_name', 'category_id', 'name', unique=True),
        {
            'comment': 'Атрибуты категорий для фильтрации',
            'sqlite_autoincrement': True,
        }
    )
    
    def __repr__(self) -> str:
        return f"<CategoryAttribute(id={self.id}, name='{self.name}')>"


class CategoryAttributeValue(Base):
    """Значения атрибутов категорий."""
    __tablename__ = "category_attribute_values"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    attribute_id: Mapped[int] = mapped_column(
        Integer, 
        ForeignKey('category_attributes.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    # Значение атрибута
    value: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )
    
    # Дополнительные настройки
    display_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        server_default='0'
    )
    
    # Связи
    attribute: Mapped["CategoryAttribute"] = relationship("CategoryAttribute", back_populates="values")
    
    __table_args__ = (
        Index('idx_attribute_value', 'attribute_id', 'value', unique=True),
        {
            'comment': 'Значения атрибутов категорий',
            'sqlite_autoincrement': True,
        }
    )
    
    def __repr__(self) -> str:
        return f"<CategoryAttributeValue(id={self.id}, value='{self.value}')>"


# Добавляем связь в модель Category
Category.attributes: Mapped[List["CategoryAttribute"]] = relationship(
    "CategoryAttribute",
    back_populates="category",
    cascade="all, delete-orphan"
)
