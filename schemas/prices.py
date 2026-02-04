"""Схемы данных для работы с ценами и отчетами."""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from enum import Enum


class PriceSource(str, Enum):
    """Источники цен."""
    MANUAL = "ручной_ввод"
    PARSER = "парсинг"
    API = "api"
    IMPORT = "импорт"


class CompetitorPrice(BaseModel):
    """Цены конкурентов для товара."""
    competitor_name: str = Field(..., description="Название конкурента")
    price: float = Field(..., gt=0, description="Цена у конкурента")
    url: str = Field(..., description="URL товара у конкурента")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Время получения цены")


class PriceHistory(BaseModel):
    """История изменения цены товара."""
    price: float = Field(..., gt=0, description="Цена")
    source: PriceSource = Field(..., description="Источник цены")
    timestamp: datetime = Field(..., description="Время установки цены")
    user_id: Optional[int] = Field(None, description="ID пользователя, изменившего цену")


class PriceReportCreate(BaseModel):
    """Схема для создания отчета по ценам."""
    product_ids: List[int] = Field(..., description="Список ID товаров для анализа")
    competitor_urls: List[str] = Field(..., description="Ссылки на товары конкурентов")
    include_history: bool = Field(False, description="Включить историю изменения цен")


class PriceReportResponse(BaseModel):
    """Схема для ответа с отчетом по ценам."""
    id: str
    status: str = Field(..., description="Статус отчета")
    product_count: int = Field(..., description="Количество товаров в отчете")
    competitor_count: int = Field(..., description="Количество конкурентов в отчете")
    download_url: Optional[str] = Field(None, description="Ссылка для скачивания отчета")


class PriceUpdateRequest(BaseModel):
    """Схема для обновления цены товара."""
    new_price: float = Field(..., gt=0, description="Новая цена")
    reason: str = Field(..., min_length=5, max_length=500, description="Причина изменения цены")
    source: PriceSource = Field(PriceSource.MANUAL, description="Источник новой цены")


class PriceComparisonItem(BaseModel):
    """Элемент сравнения цен."""
    product_id: int = Field(..., description="ID товара")
    our_price: float = Field(..., description="Наша цена")
    avg_competitor_price: float = Field(..., description="Средняя цена у конкурентов")
    min_competitor_price: float = Field(..., description="Минимальная цена у конкурентов")
    max_competitor_price: float = Field(..., description="Максимальная цена у конкурентов")
    competitor_count: int = Field(..., description="Количество конкурентов в выборке")


class PriceComparisonResponse(BaseModel):
    """Результат сравнения цен с конкурентами."""
    items: List[PriceComparisonItem] = Field(..., description="Список товаров с ценами")
    generated_at: datetime = Field(..., description="Время формирования отчета")
    total_products: int = Field(..., description="Общее количество товаров")
    products_with_lower_price: int = Field(..., description="Товары с ценой ниже средней")
    products_with_higher_price: int = Field(..., description="Товары с ценой выше средней")
    price_difference_percent: float = Field(..., description="Средний процент отклонения от цен конкурентов")
