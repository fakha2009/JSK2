"""Схемы для работы с товарами."""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, HttpUrl, validator
from enum import Enum


class ProductStatus(str, Enum):
    ACTIVE = "active"
    DRAFT = "draft"
    ARCHIVED = "archived"
    OUT_OF_STOCK = "out_of_stock"


class ProductBase(BaseModel):
    """Базовая схема товара."""
    name: str = Field(..., max_length=255, description="Название товара")
    description: Optional[str] = Field(None, description="Описание товара")
    price: float = Field(..., gt=0, description="Цена товара")
    sku: str = Field(..., max_length=100, description="Артикул товара")
    category_id: Optional[int] = Field(None, description="ID категории")
    image_url: Optional[HttpUrl] = Field(None, description="Ссылка на изображение")
    status: ProductStatus = Field(default=ProductStatus.DRAFT, description="Статус товара")
    is_featured: bool = Field(default=False, description="Рекомендуемый товар")
    weight: Optional[float] = Field(None, gt=0, description="Вес в кг")
    dimensions: Optional[str] = Field(None, description="Размеры (ДxШxВ) в см")
    
    @validator('price')
    def validate_price(cls, v):
        if v <= 0:
            raise ValueError('Цена должна быть больше 0')
        return round(v, 2)


class ProductCreate(ProductBase):
    """Схема для создания товара."""
    pass


class ProductUpdate(BaseModel):
    """Схема для обновления товара."""
    name: Optional[str] = Field(None, max_length=255, description="Название товара")
    description: Optional[str] = Field(None, description="Описание товара")
    price: Optional[float] = Field(None, gt=0, description="Цена товара")
    sku: Optional[str] = Field(None, max_length=100, description="Артикул товара")
    category_id: Optional[int] = Field(None, description="ID категории")
    image_url: Optional[HttpUrl] = Field(None, description="Ссылка на изображение")
    status: Optional[ProductStatus] = Field(None, description="Статус товара")
    is_featured: Optional[bool] = Field(None, description="Рекомендуемый товар")
    weight: Optional[float] = Field(None, gt=0, description="Вес в кг")
    dimensions: Optional[str] = Field(None, description="Размеры (ДxШxВ) в см")


class ProductInDBBase(ProductBase):
    """Базовая схема товара в БД."""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True


class Product(ProductInDBBase):
    """Схема для отображения товара."""
    pass


class ProductInDB(ProductInDBBase):
    """Схема товара в БД."""
    pass


class ProductList(BaseModel):
    """Схема для списка товаров с пагинацией."""
    items: List[Product]
    total: int
    page: int
    size: int
    pages: int


class ProductFilter(BaseModel):
    """Схема для фильтрации товаров."""
    name: Optional[str] = None
    category_id: Optional[int] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    status: Optional[ProductStatus] = None
    is_featured: Optional[bool] = None
    
    class Config:
        orm_mode = True


class ProductBulkCreate(BaseModel):
    """Схема для массового создания товаров."""
    items: List[ProductCreate]


class ProductBulkUpdate(BaseModel):
    """Схема для массового обновления товаров."""
    ids: List[int]
    data: ProductUpdate
