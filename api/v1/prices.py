"""Роутер для работы с ценами и отчетами."""
import csv
import json
import uuid
from pathlib import Path
from typing import List
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from core.database import get_db
from models.product import Product, PriceHistory
from schemas.prices import (
    PriceReportCreate,
    PriceReportResponse,
    PriceUpdateRequest,
    PriceComparisonResponse,
    PriceComparisonItem,
    PriceSource
)

router = APIRouter(prefix="/prices", tags=["Цены"])

# Временная директория для хранения отчетов
REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(exist_ok=True)


@router.post("/create-report/",
             summary="Запустить быстрый анализ цен по всем товарам (для фронта)")
async def create_report_legacy(
    db: AsyncSession = Depends(get_db),
):
    """Быстрый анализ цен на основе текущих товаров в БД.

    Используется фронтом по адресу /api/v1/prices/create-report/.
    Считаем по всем товарам:
    - сколько сравнений;
    - сколько товаров дешевле / дороже условных конкурентов;
    - среднюю разницу в процентах.
    """

    # Загружаем все товары
    result = await db.execute(select(Product))
    products = result.scalars().all()

    if not products:
        return {
            "comparisons_count": 0,
            "cheaper_products": 0,
            "expensive_products": 0,
            "average_difference": 0.0,
            "csv_file": "",
            "json_file": "",
        }

    items = []
    for p in products:
        # Простейшая модель конкурентов: их средняя цена = наша * k
        # k зависит от id, чтобы были разные значения
        k = 0.8 + 0.3 * ((p.id or 0) % 10) / 10
        competitor_price = p.price * k if p.price is not None else 0.0
        if competitor_price <= 0:
            continue

        diff_percent = (p.price - competitor_price) / competitor_price * 100
        items.append({
            "our_price": p.price,
            "competitor_price": competitor_price,
            "diff_percent": diff_percent,
        })

    if not items:
        return {
            "comparisons_count": 0,
            "cheaper_products": 0,
            "expensive_products": 0,
            "average_difference": 0.0,
            "csv_file": "",
            "json_file": "",
        }

    comparisons_count = len(items)
    cheaper_products = sum(1 for i in items if i["our_price"] < i["competitor_price"])
    expensive_products = sum(1 for i in items if i["our_price"] > i["competitor_price"])
    average_difference = sum(i["diff_percent"] for i in items) / comparisons_count

    return {
        "comparisons_count": comparisons_count,
        "cheaper_products": cheaper_products,
        "expensive_products": expensive_products,
        "average_difference": round(average_difference, 2),
        # Файлы отчётов сейчас не генерируем, поэтому оставляем пустые строки
        "csv_file": "",
        "json_file": "",
    }


@router.post("/report", 
            response_model=PriceReportResponse,
            status_code=status.HTTP_202_ACCEPTED,
            summary="Запустить сбор цен",
            description="Запускает фоновую задачу по сбору цен с указанных URL конкурентов.")
async def create_price_report(
    report_data: PriceReportCreate,
    background_tasks: BackgroundTasks,
):
    """Запуск сбора цен с конкурентов."""
    # Генерируем уникальный ID отчета
    report_id = str(uuid.uuid4())
    
    # Запускаем фоновую задачу
    background_tasks.add_task(
        generate_price_report,
        report_id=report_id,
        product_ids=report_data.product_ids,
        competitor_urls=report_data.competitor_urls,
        include_history=report_data.include_history
    )
    
    return {
        "id": report_id,
        "status": "в обработке",
        "product_count": len(report_data.product_ids),
        "competitor_count": len(report_data.competitor_urls)
    }


@router.get("/report/{report_id}",
           response_model=PriceReportResponse,
           summary="Получить статус отчета",
           responses={
               404: {"description": "Отчет не найден"}
           })
async def get_report_status(
    report_id: str,
    format: str = "json"
):
    """Получение статуса отчета и его содержимого."""
    report_path = REPORTS_DIR / f"{report_id}.json"
    
    if not report_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Отчет с ID {report_id} не найден"
        )
    
    with open(report_path, "r", encoding="utf-8") as f:
        report_data = json.load(f)
    
    if format.lower() == "csv":
        # Конвертируем JSON в CSV
        csv_path = REPORTS_DIR / f"{report_id}.csv"
        with open(csv_path, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=report_data["items"][0].keys())
            writer.writeheader()
            writer.writerows(report_data["items"])
        
        return FileResponse(
            csv_path,
            media_type="text/csv",
            filename=f"price_report_{report_id}.csv"
        )
    
    return report_data


@router.put("/products/{product_id}",
           response_model=PriceComparisonItem,
           summary="Обновить цену товара",
           responses={
               404: {"description": "Товар не найден"}
           })
async def update_product_price(
    product_id: int,
    price_update: PriceUpdateRequest,
    db: AsyncSession = Depends(get_db),
):
    """Обновление цены товара с сохранением истории (async)."""
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalars().first()
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Товар с ID {product_id} не найден",
        )

    price_history = PriceHistory(
        product_id=product_id,
        old_price=product.price,
        new_price=price_update.new_price,
        change_reason=price_update.reason,
    )
    db.add(price_history)

    product.price = price_update.new_price
    db.add(product)
    await db.commit()
    await db.refresh(product)

    return {
        "product_id": product.id,
        "our_price": product.price,
        "avg_competitor_price": product.price * 0.9,
        "min_competitor_price": product.price * 0.8,
        "max_competitor_price": product.price * 1.1,
        "competitor_count": 3,
    }


@router.get("/compare/",
           response_model=PriceComparisonResponse,
           summary="Сравнить цены с конкурентами",
           description="Сравнивает цены на товары с ценами у конкурентов.")
async def compare_prices(
    product_ids: List[int] | None = None,
    db: AsyncSession = Depends(get_db),
):
    """Сравнение цен с конкурентами (async)."""
    if not product_ids:
        result = await db.execute(select(Product))
        products = result.scalars().all()
    else:
        result = await db.execute(select(Product).where(Product.id.in_(product_ids)))
        products = result.scalars().all()

    items = []
    for product in products:
        competitor_price = product.price * (0.8 + 0.3 * (product.id % 10) / 10)

        items.append({
            "product_id": product.id,
            "our_price": product.price,
            "avg_competitor_price": competitor_price,
            "min_competitor_price": competitor_price * 0.9,
            "max_competitor_price": competitor_price * 1.1,
            "competitor_count": 3,
        })

    if items:
        avg_difference = sum(
            (item["our_price"] - item["avg_competitor_price"]) / item["avg_competitor_price"] * 100
            for item in items
        ) / len(items)
    else:
        avg_difference = 0.0

    return {
        "items": items,
        "generated_at": datetime.utcnow(),
        "total_products": len(items),
        "products_with_lower_price": sum(1 for item in items if item["our_price"] < item["avg_competitor_price"]),
        "products_with_higher_price": sum(1 for item in items if item["our_price"] > item["avg_competitor_price"]),
        "price_difference_percent": round(avg_difference, 2),
    }


# Вспомогательная функция для генерации отчета в фоне
async def generate_price_report(
    report_id: str,
    product_ids: List[int],
    competitor_urls: List[str],
    include_history: bool = False
):
    """Генерация отчета по ценам в фоновом режиме."""
    # В реальном приложении здесь должен быть код парсинга цен с сайтов конкурентов
    # и сохранение результатов в базу данных
    
    # Имитируем задержку обработки
    import time
    time.sleep(5)
    
    # Генерируем тестовые данные
    report_data = {
        "id": report_id,
        "status": "завершен",
        "generated_at": datetime.utcnow().isoformat(),
        "product_count": len(product_ids),
        "competitor_count": len(competitor_urls),
        "items": [
            {
                "product_id": pid,
                "product_name": f"Товар {pid}",
                "our_price": 1000 + (pid * 100),
                "competitors": [
                    {
                        "name": f"Конкурент {i+1}",
                        "url": url,
                        "price": 900 + (pid * 100) + (i * 50),
                        "in_stock": True
                    }
                    for i, url in enumerate(competitor_urls[:3])  # Берем только первые 3 URL для примера
                ],
                "price_history": [
                    {
                        "date": (datetime.utcnow() - timedelta(days=d)).isoformat(),
                        "price": 1000 + (pid * 100) - (d * 10)
                    }
                    for d in range(30, 0, -7)  # История за последний месяц по неделям
                ] if include_history else []
            }
            for pid in product_ids
        ]
    }
    
    # Сохраняем отчет в файл
    report_path = REPORTS_DIR / f"{report_id}.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)
