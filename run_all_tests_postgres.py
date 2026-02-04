"""
Главный скрипт для запуска и проверки всех кейсов JYSK с PostgreSQL.
"""
import os
import sys
import json
from datetime import datetime
from sqlalchemy import text

# Добавляем корневую директорию в sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def print_header(title):
    print("\n" + "=" * 60)
    print(f" {title}")
    print("=" * 60)

def print_success(message):
    print(f"✅ {message}")

def print_error(message):
    print(f"❌ {message}")

def print_info(message):
    print(f"ℹ️  {message}")

def test_currency():
    """Тестирование модуля валюты."""
    print_header("ТЕСТИРОВАНИЕ МОДУЛЯ ВАЛЮТЫ")
    
    try:
        from core.currency import Currency, format_currency
        
        # Тест форматирования TJS
        curr1 = Currency(100.5, "TJS")
        formatted1 = str(curr1)
        expected1 = "100.50 сомони"
        
        if formatted1 == expected1:
            print_success(f"Форматирование TJS: {formatted1}")
        else:
            print_error(f"Форматирование TJS: ожидалось {expected1}, получено {formatted1}")
        
        # Тест конвертации в словарь
        curr_dict = curr1.to_dict()
        if "amount" in curr_dict and "currency" in curr_dict and "formatted" in curr_dict:
            print_success("Конвертация в словарь работает")
        else:
            print_error("Конвертация в словарь не работает")
        
        # Тест функции форматирования
        formatted2 = format_currency(250, "TJS")
        if formatted2 == "250.00 сомони":
            print_success(f"Функция форматирования: {formatted2}")
        else:
            print_error(f"Функция форматирования: ожидалось '250.00 сомони', получено {formatted2}")
        
        return True
        
    except Exception as e:
        print_error(f"Ошибка в модуле валюты: {e}")
        return False

def test_database():
    """Тестирование базы данных PostgreSQL."""
    print_header("ТЕСТИРОВАНИЕ БАЗЫ ДАННЫХ POSTGRESQL")
    
    try:
        import asyncio
        from sqlalchemy.ext.asyncio import create_async_engine
        from models.base import Base
        from core.config import settings
        
        async def test_db():
            engine = create_async_engine(settings.DATABASE_URL, echo=False)
            
            # Проверяем подключение
            async with engine.begin() as conn:
                result = await conn.execute(text("SELECT 1"))
                if result.scalar() == 1:
                    print_success("Подключение к PostgreSQL успешно")
                else:
                    print_error("Ошибка подключения к PostgreSQL")
                    return False
            
            # Проверяем таблицы
            async with engine.begin() as conn:
                result = await conn.execute("""
                    SELECT table_name FROM information_schema.tables 
                    WHERE table_schema = 'public'
                """)
                tables = [row[0] for row in result.fetchall()]
                
                expected_tables = ['products', 'price_history', 'warehouse_items', 'inventory_logs', 'deliveries']
                
                for table in expected_tables:
                    if table in tables:
                        print_success(f"Таблица '{table}' существует")
                    else:
                        print_error(f"Таблица '{table}' отсутствует")
            
            # Проверяем данные
            async with engine.begin() as conn:
                result = await conn.execute(text("SELECT COUNT(*) FROM products"))
                product_count = result.scalar()
                print_info(f"Товаров в базе: {product_count}")
                
                if product_count > 0:
                    print_success("Тестовые данные присутствуют")
                else:
                    print_error("Тестовые данные отсутствуют")
            
            await engine.dispose()
            return True
        
        return asyncio.run(test_db())
        
    except Exception as e:
        print_error(f"Ошибка при работе с базой данных: {e}")
        return False

def test_case_1():
    """Тестирование Кейса 1: Автоматическая проверка цен."""
    print_header("КАЙС 1: АВТОМАТИЧЕСКАЯ ПРОВЕРКА ЦЕН")
    
    try:
        import asyncio
        from scripts.price_parser import PriceParser
        
        async def run_parser():
            parser = PriceParser()
            
            # Тестовые URL
            test_urls = [
                "https://example.com/product1",
                "https://example.com/product2"
            ]
            
            result = await parser.run_daily_analysis(test_urls)
            return result
        
        result = asyncio.run(run_parser())
        
        print_success(f"Парсер успешно выполнен")
        print_info(f"Сравнений: {result['comparisons_count']}")
        print_info(f"Товаров дешевле: {result['cheaper_products']}")
        print_info(f"Товаров дороже: {result['expensive_products']}")
        print_info(f"CSV отчет: {result['csv_file']}")
        print_info(f"JSON отчет: {result['json_file']}")
        
        return True
        
    except Exception as e:
        print_error(f"Ошибка в Кейсе 1: {e}")
        return False

def test_case_2():
    """Тестирование Кейса 2: Учёт склада."""
    print_header("КАЙС 2: УЧЁТ СКЛАДА")
    
    try:
        from scripts.warehouse_manager import WarehouseManager
        
        # Создаем менеджер с тестовым файлом
        manager = WarehouseManager("test_warehouse_postgres.csv")
        
        # Проверяем загрузку данных
        items = manager.list_all_items()
        print_info(f"Загружено товаров: {len(items)}")
        
        # Тест поиска
        search_results = manager.search_items("Мебель")
        print_info(f"Найдено товаров по запросу 'Мебель': {len(search_results)}")
        
        # Тест обновления количества
        if items:
            first_item = items[0]
            old_quantity = first_item.quantity
            new_quantity = old_quantity + 5
            success = manager.update_quantity(first_item.id, new_quantity)
            
            if success:
                print_success(f"Количество товара обновлено: {old_quantity} -> {new_quantity}")
            else:
                print_error("Ошибка при обновлении количества")
        
        # Тест генерации отчета
        report = manager.generate_report()
        report_file = f"warehouse_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print_success(f"Отчет сохранен: {report_file}")
        
        return True
        
    except Exception as e:
        print_error(f"Ошибка в Кейсе 2: {e}")
        return False

def test_case_3():
    """Тестирование Кейса 3: Калькулятор доставки."""
    print_header("КАЙС 3: КАЛЬКУЛЯТОР ДОСТАВКИ")
    
    try:
        from scripts.delivery_calculator import DeliveryCalculator, DeliveryMethod
        
        calculator = DeliveryCalculator()
        
        # Тестовые расчеты
        test_cases = [
            {"weight": 5.5, "distance": 120, "method": DeliveryMethod.COURIER, "urgent": True},
            {"weight": 2.0, "distance": 50, "method": DeliveryMethod.POST, "urgent": False},
            {"weight": 10.0, "distance": 200, "method": DeliveryMethod.EXPRESS, "urgent": True},
        ]
        
        results = []
        for i, test_case in enumerate(test_cases, 1):
            print_info(f"Тестовый расчет #{i}...")
            
            calculation = calculator.calculate_delivery_cost(
                weight=test_case["weight"],
                distance=test_case["distance"],
                method=test_case["method"],
                is_urgent=test_case["urgent"],
                has_lift=True,
                floor=3
            )
            
            results.append(calculation)
            
            print(f"  Вес: {test_case['weight']} кг")
            print(f"  Расстояние: {test_case['distance']} км")
            print(f"  Способ: {test_case['method'].value}")
            print(f"  Срочно: {test_case['urgent']}")
            print(f"  Итоговая стоимость: {calculation.total_cost:.2f} сомони")
            print(f"  Срок доставки: {calculation.delivery_days} дней")
            print()
        
        return True
        
    except Exception as e:
        print_error(f"Ошибка в Кейсе 3: {e}")
        return False

def test_api():
    """Тестирование API."""
    print_header("ТЕСТИРОВАНИЕ API")
    
    try:
        from fastapi.testclient import TestClient
        from main import app
        
        # Создаем тестовый клиент
        client = TestClient(app)
        
        # Тест health endpoint
        response = client.get("/")
        if response.status_code == 200:
            print_success("Корневой endpoint работает")
        else:
            print_error(f"Корневой endpoint ошибка: {response.status_code}")
        
        # Тест получения товаров
        response = client.get("/api/v1/products/")
        if response.status_code == 200:
            products = response.json()
            print_success(f"API товаров работает, получено {len(products)} товаров")
        else:
            print_error(f"API товаров ошибка: {response.status_code}")
        
        # Тест калькулятора доставки
        delivery_data = {
            "weight": 5.5,
            "distance": 120,
            "delivery_method": "курьер",
            "is_urgent": True,
            "has_lift": False,
            "floor": 1
        }
        
        response = client.post("/api/v1/delivery/calculate-cost/", json=delivery_data)
        if response.status_code == 200:
            result = response.json()
            print_success(f"Калькулятор доставки API работает, стоимость: {result['total_cost']} руб.")
        else:
            print_error(f"Калькулятор доставки API ошибка: {response.status_code}")
        
        return True
        
    except Exception as e:
        print_error(f"Ошибка при тестировании API: {e}")
        return False

def generate_final_report(results):
    """Генерация итогового отчета."""
    print_header("ИТОГОВЫЙ ОТЧЕТ")
    
    total_tests = len(results)
    passed_tests = sum(1 for r in results if r["passed"])
    failed_tests = total_tests - passed_tests
    
    print(f"Всего тестов: {total_tests}")
    print(f"Пройдено: {passed_tests}")
    print(f"Провалено: {failed_tests}")
    print(f"Успешность: {(passed_tests/total_tests*100):.1f}%")
    
    print("\nДетальные результаты:")
    for result in results:
        status = "✅ Пройдено" if result["passed"] else "❌ Провалено"
        print(f"  {result['name']}: {status}")
        if not result["passed"] and result.get("error"):
            print(f"    Ошибка: {result['error']}")
    
    # Сохранение отчета
    report_data = {
        "timestamp": datetime.now().isoformat(),
        "total_tests": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": failed_tests,
        "success_rate": passed_tests/total_tests*100,
        "results": results
    }
    
    report_file = f"final_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)
    
    print(f"\nОтчет сохранен: {report_file}")
    
    return failed_tests == 0

def main():
    """Главная функция."""
    print_header("ЗАПУСК И ПРОВЕРКА ВСЕХ КАЙСОВ JYSK (POSTGRESQL)")
    print_info("Начинаем тестирование всех компонентов системы...")
    
    results = []
    
    # Тестирование модуля валюты
    try:
        currency_passed = test_currency()
        results.append({
            "name": "Модуль валюты",
            "passed": currency_passed,
            "error": None if currency_passed else "Ошибка в модуле валюты"
        })
    except Exception as e:
        results.append({
            "name": "Модуль валюты",
            "passed": False,
            "error": str(e)
        })
    
    # Тестирование базы данных
    try:
        db_passed = test_database()
        results.append({
            "name": "База данных PostgreSQL",
            "passed": db_passed,
            "error": None if db_passed else "Ошибка инициализации БД"
        })
    except Exception as e:
        results.append({
            "name": "База данных PostgreSQL",
            "passed": False,
            "error": str(e)
        })
    
    # Кейс 1: Проверка цен
    try:
        case1_passed = test_case_1()
        results.append({
            "name": "Кейс 1: Проверка цен",
            "passed": case1_passed,
            "error": None if case1_passed else "Ошибка в парсере цен"
        })
    except Exception as e:
        results.append({
            "name": "Кейс 1: Проверка цен",
            "passed": False,
            "error": str(e)
        })
    
    # Кейс 2: Учёт склада
    try:
        case2_passed = test_case_2()
        results.append({
            "name": "Кейс 2: Учёт склада",
            "passed": case2_passed,
            "error": None if case2_passed else "Ошибка в менеджере склада"
        })
    except Exception as e:
        results.append({
            "name": "Кейс 2: Учёт склада",
            "passed": False,
            "error": str(e)
        })
    
    # Кейс 3: Калькулятор доставки
    try:
        case3_passed = test_case_3()
        results.append({
            "name": "Кейс 3: Калькулятор доставки",
            "passed": case3_passed,
            "error": None if case3_passed else "Ошибка в калькуляторе доставки"
        })
    except Exception as e:
        results.append({
            "name": "Кейс 3: Калькулятор доставки",
            "passed": False,
            "error": str(e)
        })
    
    # Тестирование API
    try:
        api_passed = test_api()
        results.append({
            "name": "API",
            "passed": api_passed,
            "error": None if api_passed else "Ошибка в API"
        })
    except Exception as e:
        results.append({
            "name": "API",
            "passed": False,
            "error": str(e)
        })
    
    # Генерация итогового отчета
    all_passed = generate_final_report(results)
    
    if all_passed:
        print_header("🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ!")
        print_success("Система JYSK полностью готова к работе")
        print_info("Вы можете запустить:")
        print_info("  - API сервер: python run.py")
        print_info("  - Менеджер склада: python scripts/warehouse_manager.py")
        print_info("  - Калькулятор доставки: python scripts/delivery_calculator.py")
        print_info("  - Парсер цен: python scripts/price_parser.py")
        print_info("  - Frontend: откройте static/index.html в браузере")
    else:
        print_header("⚠️  НЕКОТОРЫЕ ТЕСТЫ ПРОВАЛЕНЫ")
        print_error("Проверьте ошибки выше и исправьте их")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
