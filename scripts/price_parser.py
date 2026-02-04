"""
Скрипт для автоматического парсинга цен конкурентов (Кейс 1).
Ежедневно проверяет сайты конкурентов, сравнивает цены и формирует отчеты.
"""
import asyncio
import aiohttp
import json
import csv
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from dataclasses import dataclass
import sqlite3
import logging

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('price_parser.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class CompetitorPrice:
    """Данные о цене конкурента."""
    competitor_name: str
    product_name: str
    price: float
    currency: str
    url: str
    in_stock: bool
    timestamp: datetime

class PriceParser:
    """Парсер цен с сайтов конкурентов."""
    
    def __init__(self, db_path: str = "jysk.db"):
        self.db_path = db_path
        self.session = None
        self.competitors = {
            "mebel.tj": {
                "name": "Мебель Таджикистан",
                "price_selector": ".price",
                "name_selector": ".product-title",
                "stock_selector": ".stock-status"
            },
            "kukmi.tj": {
                "name": "Кукми",
                "price_selector": ".price-current",
                "name_selector": ".product-name",
                "stock_selector": ".availability"
            },
            "mebel-city.tj": {
                "name": "Мебель-Сити",
                "price_selector": ".product-price",
                "name_selector": ".product-title",
                "stock_selector": ".in-stock"
            }
        }
    
    async def init_session(self):
        """Инициализация HTTP сессии."""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.session = aiohttp.ClientSession(headers=headers, timeout=aiohttp.ClientTimeout(total=30))
    
    async def close_session(self):
        """Закрытие HTTP сессии."""
        if self.session:
            await self.session.close()
    
    async def parse_product_page(self, url: str, competitor_config: Dict) -> Optional[CompetitorPrice]:
        """Парсинг страницы товара."""
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Извлечение названия товара
                    name_elem = soup.select_one(competitor_config["name_selector"])
                    product_name = name_elem.text.strip() if name_elem else "Неизвестный товар"
                    
                    # Извлечение цены
                    price_elem = soup.select_one(competitor_config["price_selector"])
                    if price_elem:
                        price_text = price_elem.text.strip()
                        # Очистка цены от лишних символов
                        price = float(''.join(filter(lambda x: x.isdigit() or x == '.', price_text)))
                    else:
                        logger.warning(f"Цена не найдена на странице: {url}")
                        return None
                    
                    # Проверка наличия
                    stock_elem = soup.select_one(competitor_config["stock_selector"])
                    in_stock = True
                    if stock_elem:
                        stock_text = stock_elem.text.strip().lower()
                        in_stock = "в наличии" in stock_text or "available" in stock_text
                    
                    return CompetitorPrice(
                        competitor_name=competitor_config["name"],
                        product_name=product_name,
                        price=price,
                        currency="TJS",
                        url=url,
                        in_stock=in_stock,
                        timestamp=datetime.now()
                    )
                else:
                    logger.warning(f"Ошибка HTTP {response.status} для URL: {url}")
                    return None
                    
        except Exception as e:
            logger.error(f"Ошибка при парсинге {url}: {str(e)}")
            return None
    
    async def parse_competitor_urls(self, urls: List[str]) -> List[CompetitorPrice]:
        """Парсинг списка URL конкурентов."""
        if not self.session:
            await self.init_session()
        
        tasks = []
        for url in urls:
            # Определяем конкурента по URL
            competitor_key = None
            for key in self.competitors.keys():
                if key in url:
                    competitor_key = key
                    break
            
            if competitor_key:
                task = self.parse_product_page(url, self.competitors[competitor_key])
                tasks.append(task)
            else:
                logger.warning(f"Неизвестный конкурент для URL: {url}")
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Фильтруем успешные результаты
        prices = []
        for result in results:
            if isinstance(result, CompetitorPrice):
                prices.append(result)
            elif isinstance(result, Exception):
                logger.error(f"Ошибка в задаче: {str(result)}")
        
        return prices
    
    def get_our_products(self) -> List[Dict]:
        """Получение наших товаров из базы данных."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, name, price, currency 
                FROM products 
                ORDER BY name
            """)
            products = []
            for row in cursor.fetchall():
                products.append({
                    'id': row[0],
                    'name': row[1],
                    'price': row[2],
                    'currency': row[3]
                })
            conn.close()
            return products
        except Exception as e:
            logger.error(f"Ошибка при получении товаров: {str(e)}")
            return []
    
    def save_price_comparison(self, comparison_data: List[Dict]):
        """Сохранение сравнения цен в базу данных."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Создаем таблицу для сравнения цен, если не существует
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS price_comparisons (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER,
                    competitor_name TEXT,
                    competitor_price REAL,
                    our_price REAL,
                    price_difference REAL,
                    price_difference_percent REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Сохраняем данные
            for item in comparison_data:
                cursor.execute("""
                    INSERT INTO price_comparisons 
                    (product_id, competitor_name, competitor_price, our_price, 
                     price_difference, price_difference_percent)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    item['product_id'],
                    item['competitor_name'],
                    item['competitor_price'],
                    item['our_price'],
                    item['price_difference'],
                    item['price_difference_percent']
                ))
            
            conn.commit()
            conn.close()
            logger.info(f"Сохранено {len(comparison_data)} записей сравнения цен")
            
        except Exception as e:
            logger.error(f"Ошибка при сохранении сравнения цен: {str(e)}")
    
    def generate_csv_report(self, comparison_data: List[Dict], filename: str = None) -> str:
        """Генерация CSV отчета."""
        if not filename:
            filename = f"price_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        fieldnames = [
            'product_name', 'our_price', 'competitor_name', 'competitor_price',
            'price_difference', 'price_difference_percent', 'cheaper_than_competitor',
            'in_stock'
        ]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for item in comparison_data:
                writer.writerow({
                    'product_name': item['product_name'],
                    'our_price': item['our_price'],
                    'competitor_name': item['competitor_name'],
                    'competitor_price': item['competitor_price'],
                    'price_difference': item['price_difference'],
                    'price_difference_percent': item['price_difference_percent'],
                    'cheaper_than_competitor': 'Да' if item['price_difference'] < 0 else 'Нет',
                    'in_stock': item['in_stock']
                })
        
        logger.info(f"CSV отчет сохранен: {filename}")
        return filename
    
    def generate_json_report(self, comparison_data: List[Dict], filename: str = None) -> str:
        """Генерация JSON отчета."""
        if not filename:
            filename = f"price_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'total_comparisons': len(comparison_data),
            'summary': {
                'products_cheaper': len([x for x in comparison_data if x['price_difference'] < 0]),
                'products_expensive': len([x for x in comparison_data if x['price_difference'] > 0]),
                'average_price_difference': sum(x['price_difference_percent'] for x in comparison_data) / len(comparison_data) if comparison_data else 0
            },
            'items': comparison_data
        }
        
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(report, jsonfile, ensure_ascii=False, indent=2)
        
        logger.info(f"JSON отчет сохранен: {filename}")
        return filename
    
    def compare_prices(self, our_products: List[Dict], competitor_prices: List[CompetitorPrice]) -> List[Dict]:
        """Сравнение наших цен с ценами конкурентов."""
        comparison_data = []
        
        for our_product in our_products:
            for comp_price in competitor_prices:
                # Простое сравнение по названию (в реальном приложении нужен более сложный алгоритм)
                similarity = self.calculate_name_similarity(our_product['name'], comp_price.product_name)
                
                if similarity > 0.5:  # Порог сходства названий
                    price_difference = our_product['price'] - comp_price.price
                    price_difference_percent = (price_difference / comp_price.price) * 100 if comp_price.price > 0 else 0
                    
                    comparison_data.append({
                        'product_id': our_product['id'],
                        'product_name': our_product['name'],
                        'our_price': our_product['price'],
                        'competitor_name': comp_price.competitor_name,
                        'competitor_price': comp_price.price,
                        'price_difference': price_difference,
                        'price_difference_percent': price_difference_percent,
                        'in_stock': comp_price.in_stock,
                        'similarity': similarity
                    })
        
        return comparison_data
    
    def calculate_name_similarity(self, name1: str, name2: str) -> float:
        """Простой расчет сходства названий."""
        name1_words = set(name1.lower().split())
        name2_words = set(name2.lower().split())
        
        intersection = name1_words.intersection(name2_words)
        union = name1_words.union(name2_words)
        
        return len(intersection) / len(union) if union else 0
    
    async def run_daily_analysis(self, competitor_urls: List[str] = None):
        """Запуск ежедневного анализа цен."""
        logger.info("Начало ежедневного анализа цен")
        
        # Получаем наши товары
        our_products = self.get_our_products()
        logger.info(f"Загружено {len(our_products)} наших товаров")
        
        # Если URL не предоставлены, используем тестовые
        if not competitor_urls:
            competitor_urls = [
                "https://mebel.tj/product1",
                "https://kukmi.tj/product2",
                "https://mebel-city.tj/product3"
            ]
        
        # Парсим цены конкурентов
        competitor_prices = await self.parse_competitor_urls(competitor_urls)
        logger.info(f"Получено {len(competitor_prices)} цен конкурентов")
        
        # Сравниваем цены
        comparison_data = self.compare_prices(our_products, competitor_prices)
        logger.info(f"Сгенерировано {len(comparison_data)} сравнений")
        
        # Сохраняем в базу
        self.save_price_comparison(comparison_data)
        
        # Генерируем отчеты
        csv_file = self.generate_csv_report(comparison_data)
        json_file = self.generate_json_report(comparison_data)
        
        logger.info(f"Анализ завершен. Отчеты сохранены: {csv_file}, {json_file}")
        
        return {
            'csv_file': csv_file,
            'json_file': json_file,
            'comparisons_count': len(comparison_data),
            'cheaper_products': len([x for x in comparison_data if x['price_difference'] < 0]),
            'expensive_products': len([x for x in comparison_data if x['price_difference'] > 0])
        }

async def main():
    """Главная функция для запуска парсера."""
    parser = PriceParser()
    
    try:
        # Тестовые URL конкурентов
        test_urls = [
            "https://mebel.tj/product1",
            "https://kukmi.tj/product2",
            "https://mebel-city.tj/product3"
        ]
        
        result = await parser.run_daily_analysis(test_urls)
        
        print("\n=== РЕЗУЛЬТАТЫ АНАЛИЗА ЦЕН ===")
        print(f"Всего сравнений: {result['comparisons_count']}")
        print(f"Товаров дешевле конкурентов: {result['cheaper_products']}")
        print(f"Товаров дороже конкурентов: {result['expensive_products']}")
        print(f"CSV отчет: {result['csv_file']}")
        print(f"JSON отчет: {result['json_file']}")
        
    except Exception as e:
        logger.error(f"Ошибка в главной функции: {str(e)}")
    finally:
        await parser.close_session()

if __name__ == "__main__":
    asyncio.run(main())
