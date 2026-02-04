"""Схемы для работы с категориями товаров."""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, HttpUrl
from enum import Enum


class CategoryStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    HIDDEN = "hidden"


class CategoryBase(BaseModel):
    """Базовая схема категории."""
    name: str = Field(..., max_length=100, description="Название категории")
    slug: str = Field(..., max_length=100, description="URL-идентификатор категории")
    description: Optional[str] = Field(None, description="Описание категории")
    parent_id: Optional[int] = Field(None, description="ID родительской категории")
    image_url: Optional[HttpUrl] = Field(None, description="Ссылка на изображение категории")
    status: CategoryStatus = Field(default=CategoryStatus.ACTIVE, description="Статус категории")
    display_order: int = Field(default=0, description="Порядок отображения")
    meta_title: Optional[str] = Field(None, max_length=100, description="Мета-заголовок для SEO")
    meta_description: Optional[str] = Field(None, max_length=255, description="Мета-описание для SEO")


class CategoryCreate(CategoryBase):
    """Схема для создания категории."""
    pass


class CategoryUpdate(BaseModel):
    """Схема для обновления категории."""
    name: Optional[str] = Field(None, max_length=100, description="Название категории")
    slug: Optional[str] = Field(None, max_length=100, description="URL-идентификатор категории")
    description: Optional[str] = Field(None, description="Описание категории")
    parent_id: Optional[int] = Field(None, description="ID родительской категории")
    image_url: Optional[HttpUrl] = Field(None, description="Ссылка на изображение категории")
    status: Optional[CategoryStatus] = Field(None, description="Статус категории")
    display_order: Optional[int] = Field(None, description="Порядок отображения")
    meta_title: Optional[str] = Field(None, max_length=100, description="Мета-заголовок для SEO")
    meta_description: Optional[str] = Field(None, max_length=255, description="Мета-описание для SEO")


class CategoryInDBBase(CategoryBase):
    """Базовая схема категории в БД."""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True


class Category(CategoryInDBBase):
    """Схема для отображения категории."""
    pass


class CategoryWithChildren(Category):
    """Схема категории с вложенными подкатегориями."""
    children: List["CategoryWithChildren"] = []


class CategoryList(BaseModel):
    """Схема для списка категорий."""
    items: List[Category]
    total: int


class CategoryTreeItem(BaseModel):
    """Элемент дерева категорий."""
    id: int
    name: str
    slug: str
    level: int
    children: List["CategoryTreeItem"] = []
    
    class Config:
        orm_mode = True


class CategoryAttributeBase(BaseModel):
    """Базовая схема атрибута категории."""
    name: str = Field(..., max_length=100, description="Название атрибута")
    attribute_type: str = Field(..., description="Тип атрибута (text, number, select, etc.)")
    is_required: bool = Field(False, description="Обязательный атрибут")
    is_filterable: bool = Field(True, description="Использовать в фильтрах")
    display_order: int = Field(0, description="Порядок отображения")


class CategoryAttributeCreate(CategoryAttributeBase):
    """Схема для создания атрибута категории."""
    pass


class CategoryAttributeUpdate(BaseModel):
    """Схема для обновления атрибута категории."""
    name: Optional[str] = Field(None, max_length=100, description="Название атрибута")
    attribute_type: Optional[str] = Field(None, description="Тип атрибута")
    is_required: Optional[bool] = Field(None, description="Обязательный атрибут")
    is_filterable: Optional[bool] = Field(None, description="Использовать в фильтрах")
    display_order: Optional[int] = Field(None, description="Порядок отображения")


class CategoryAttributeInDBBase(CategoryAttributeBase):
    """Базовая схема атрибута категории в БД."""
    id: int
    category_id: int
    
    class Config:
        orm_mode = True


class CategoryAttribute(CategoryAttributeInDBBase):
    """Схема для отображения атрибута категории."""
    values: List["CategoryAttributeValue"] = []


class CategoryAttributeValueBase(BaseModel):
    """Базовая схема значения атрибута категории."""
    value: str = Field(..., max_length=255, description="Значение атрибута")
    display_order: int = Field(0, description="Порядок отображения")


class CategoryAttributeValueCreate(CategoryAttributeValueBase):
    """Схема для создания значения атрибута категории."""
    pass


class CategoryAttributeValueUpdate(BaseModel):
    """Схема для обновления значения атрибута категории."""
    value: Optional[str] = Field(None, max_length=255, description="Значение атрибута")
    display_order: Optional[int] = Field(None, description="Порядок отображения")


class CategoryAttributeValueInDBBase(CategoryAttributeValueBase):
    """Базовая схема значения атрибута категории в БД."""
    id: int
    attribute_id: int
    
    class Config:
        orm_mode = True


class CategoryAttributeValue(CategoryAttributeValueInDBBase):
    """Схема для отображения значения атрибута категории."""
    pass


# Обновляем ссылки для рекурсивных типов
CategoryWithChildren.update_forward_refs()
CategoryTreeItem.update_forward_refs()
