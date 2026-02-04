# api/v1/__init__.py
from fastapi import APIRouter
from . import warehouse, delivery, prices, products

api_router = APIRouter(prefix="/api/v1", tags=["api"])

# Подключаем все роутеры
api_router.include_router(warehouse.router)
api_router.include_router(delivery.router)
api_router.include_router(prices.router)
api_router.include_router(products.router)