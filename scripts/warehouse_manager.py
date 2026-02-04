"""
Консольная программа для управления остатками товаров на складе (Кейс 2).
Функционал: поиск по названию, изменение количества, сохранение в CSV.
"""
import csv
import os
from datetime import datetime
from typing import List, Dict, Optional
import argparse

class WarehouseItem:
    """Класс для представления товара на складе."""
    
    def __init__(self, id: int, name: str, quantity: int, location: str, price: float = 0.0):
        self.id = id
        self.name = name
        self.quantity = quantity
        self.location = location
        self.price = price
        self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict:
        """Конвертация в словарь для сохранения в CSV."""
        return {
            'id': self.id,
            'name': self.name,
            'quantity': self.quantity,
            'location': self.location,
            'price': self.price,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'WarehouseItem':
        """Создание объекта из словаря."""
        item = cls(
            id=data['id'],
            name=data['name'],
            quantity=data['quantity'],
            location=data['location'],
            price=data['price']
        )
        if 'updated_at' in data:
            item.updated_at = datetime.strptime(data['updated_at'], '%Y-%m-%d %H:%M:%S')
        return item
    
    def __str__(self) -> str:
        return f"[{self.id}] {self.name} - {self.quantity} шт. ({self.location}) - {self.price:.2f} сомони"

class WarehouseManager:
    """Менеджер склада."""
    
    def __init__(self, csv_file: str = "warehouse_data.csv"):
        self.csv_file = csv_file
        self.items: List[WarehouseItem] = []
        self.next_id = 1
        self.load_data()
    
    def load_data(self):
        """Загрузка данных из CSV файла."""
        if os.path.exists(self.csv_file):
            try:
                with open(self.csv_file, 'r', encoding='utf-8') as file:
                    reader = csv.DictReader(file)
                    self.items = []
                    for row in reader:
                        item = WarehouseItem.from_dict(row)
                        self.items.append(item)
                        if item.id >= self.next_id:
                            self.next_id = item.id + 1
                print(f"Загружено {len(self.items)} товаров из файла {self.csv_file}")
            except Exception as e:
                print(f"Ошибка при загрузке данных: {e}")
                self.items = []
        else:
            print(f"Файл {self.csv_file} не найден. Создан новый склад.")
            self.create_sample_data()
    
    def save_data(self):
        """Сохранение данных в CSV файл."""
        try:
            with open(self.csv_file, 'w', newline='', encoding='utf-8') as file:
                fieldnames = ['id', 'name', 'quantity', 'location', 'price', 'updated_at']
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                
                for item in self.items:
                    writer.writerow(item.to_dict())
            print(f"Данные успешно сохранены в {self.csv_file}")
        except Exception as e:
            print(f"Ошибка при сохранении данных: {e}")
    
    def create_sample_data(self):
        """Создание примера данных для демонстрации."""
        sample_items = [
            WarehouseItem(self.next_id, "Диван JYSK Stockholm", 5, "Склад А-01", 2500.0),
            WarehouseItem(self.next_id + 1, "Кровать JYSK Hopen", 8, "Склад А-02", 1800.0),
            WarehouseItem(self.next_id + 2, "Стол обеденный JYSK NORNÄS", 12, "Склад Б-01", 950.0),
            WarehouseItem(self.next_id + 3, "Стул JYSK NORRÅKER", 25, "Склад Б-02", 450.0),
            WarehouseItem(self.next_id + 4, "Шкаф JYSK BRIMNES", 3, "Склад В-01", 3200.0),
        ]
        
        self.items.extend(sample_items)
        self.next_id += len(sample_items)
        self.save_data()
    
    def add_item(self, name: str, quantity: int, location: str, price: float = 0.0) -> bool:
        """Добавление нового товара."""
        if quantity < 0:
            print("Ошибка: количество не может быть отрицательным")
            return False
        
        item = WarehouseItem(self.next_id, name, quantity, location, price)
        self.items.append(item)
        self.next_id += 1
        print(f"Добавлен товар: {item}")
        return True
    
    def search_items(self, query: str) -> List[WarehouseItem]:
        """Поиск товаров по названию."""
        query_lower = query.lower()
        results = []
        
        for item in self.items:
            if query_lower in item.name.lower():
                results.append(item)
        
        return results
    
    def update_quantity(self, item_id: int, new_quantity: int) -> bool:
        """Обновление количества товара."""
        if new_quantity < 0:
            print("Ошибка: количество не может быть отрицательным")
            return False
        
        for item in self.items:
            if item.id == item_id:
                old_quantity = item.quantity
                item.quantity = new_quantity
                item.updated_at = datetime.now()
                print(f"Обновлено количество товара {item.name}: {old_quantity} -> {new_quantity}")
                return True
        
        print(f"Товар с ID {item_id} не найден")
        return False
    
    def get_item_by_id(self, item_id: int) -> Optional[WarehouseItem]:
        """Получение товара по ID."""
        for item in self.items:
            if item.id == item_id:
                return item
        return None
    
    def list_all_items(self) -> List[WarehouseItem]:
        """Получение списка всех товаров."""
        return sorted(self.items, key=lambda x: x.name)
    
    def get_low_stock_items(self, threshold: int = 5) -> List[WarehouseItem]:
        """Получение товаров с низким остатком."""
        return [item for item in self.items if item.quantity <= threshold]
    
    def get_total_value(self) -> float:
        """Расчет общей стоимости товаров на складе."""
        return sum(item.quantity * item.price for item in self.items)
    
    def generate_report(self) -> str:
        """Генерация текстового отчета."""
        report = []
        report.append("=" * 60)
        report.append("ОТЧЕТ ПО СОСТОЯНИЮ СКЛАДА")
        report.append(f"Дата: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 60)
        report.append(f"Всего товаров: {len(self.items)}")
        report.append(f"Общая стоимость: {self.get_total_value():.2f} сомони")
        report.append("")
        
        # Товары с низким остатком
        low_stock = self.get_low_stock_items()
        if low_stock:
            report.append("ТОВАРЫ С НИЗКИМ ОСТАТКОМ (<=5 шт.):")
            for item in low_stock:
                report.append(f"  - {item}")
            report.append("")
        
        report.append("ПОЛНЫЙ СПИСОК ТОВАРОВ:")
        for item in sorted(self.items, key=lambda x: x.name):
            report.append(f"  {item}")
        
        report.append("=" * 60)
        
        return "\n".join(report)

class WarehouseCLI:
    """Интерфейс командной строки для управления складом."""
    
    def __init__(self):
        self.manager = WarehouseManager()
    
    def display_menu(self):
        """Отображение меню."""
        print("\n" + "=" * 50)
        print("СИСТЕМА УПРАВЛЕНИЯ СКЛАДОМ JYSK")
        print("=" * 50)
        print("1. Показать все товары")
        print("2. Поиск товара")
        print("3. Добавить новый товар")
        print("4. Изменить количество товара")
        print("5. Показать товары с низким остатком")
        print("6. Генерировать отчет")
        print("7. Показать общую стоимость")
        print("8. Сохранить изменения")
        print("0. Выход")
        print("=" * 50)
    
    def show_all_items(self):
        """Показать все товары."""
        items = self.manager.list_all_items()
        if not items:
            print("Склад пуст")
            return
        
        print(f"\nВСЕ ТОВАРЫ НА СКЛАДЕ ({len(items)} шт.):")
        print("-" * 80)
        for item in items:
            print(item)
    
    def search_items(self):
        """Поиск товаров."""
        query = input("Введите название товара для поиска: ").strip()
        if not query:
            print("Ошибка: пустой поисковый запрос")
            return
        
        results = self.manager.search_items(query)
        if not results:
            print(f"Товары по запросу '{query}' не найдены")
            return
        
        print(f"\nНАЙДЕНО ТОВАРОВ ({len(results)} шт.):")
        print("-" * 80)
        for item in results:
            print(item)
    
    def add_item(self):
        """Добавление нового товара."""
        print("\nДОБАВЛЕНИЕ НОВОГО ТОВАРА:")
        name = input("Название товара: ").strip()
        if not name:
            print("Ошибка: название не может быть пустым")
            return
        
        try:
            quantity = int(input("Количество: "))
            if quantity < 0:
                print("Ошибка: количество не может быть отрицательным")
                return
        except ValueError:
            print("Ошибка: введите целое число для количества")
            return
        
        location = input("Местоположение: ").strip()
        if not location:
            print("Ошибка: местоположение не может быть пустым")
            return
        
        try:
            price = float(input("Цена (сомони): "))
            if price < 0:
                print("Ошибка: цена не может быть отрицательной")
                return
        except ValueError:
            print("Ошибка: введите число для цены")
            return
        
        if self.manager.add_item(name, quantity, location, price):
            print("Товар успешно добавлен!")
    
    def update_quantity(self):
        """Изменение количества товара."""
        self.show_all_items()
        
        try:
            item_id = int(input("\nВведите ID товара для изменения количества: "))
        except ValueError:
            print("Ошибка: введите целое число для ID")
            return
        
        item = self.manager.get_item_by_id(item_id)
        if not item:
            print(f"Товар с ID {item_id} не найден")
            return
        
        print(f"\nТекущее количество товара '{item.name}': {item.quantity}")
        
        try:
            new_quantity = int(input("Введите новое количество: "))
        except ValueError:
            print("Ошибка: введите целое число для количества")
            return
        
        if self.manager.update_quantity(item_id, new_quantity):
            print("Количество успешно обновлено!")
    
    def show_low_stock(self):
        """Показать товары с низким остатком."""
        low_stock = self.manager.get_low_stock_items()
        
        if not low_stock:
            print("\nВсе товары в достаточном количестве")
            return
        
        print(f"\nТОВАРЫ С НИЗКИМ ОСТАТКОМ ({len(low_stock)} шт.):")
        print("-" * 80)
        for item in low_stock:
            print(item)
    
    def generate_report(self):
        """Генерация отчета."""
        report = self.manager.generate_report()
        print("\n" + report)
        
        # Сохранение отчета в файл
        filename = f"warehouse_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\nОтчет сохранен в файл: {filename}")
    
    def show_total_value(self):
        """Показать общую стоимость."""
        total_value = self.manager.get_total_value()
        print(f"\nОбщая стоимость всех товаров на складе: {total_value:.2f} сомони")
    
    def save_changes(self):
        """Сохранение изменений."""
        self.manager.save_data()
    
    def run(self):
        """Запуск CLI интерфейса."""
        print("Добро пожаловать в систему управления складом JYSK!")
        
        while True:
            try:
                self.display_menu()
                choice = input("Выберите пункт меню: ").strip()
                
                if choice == "1":
                    self.show_all_items()
                elif choice == "2":
                    self.search_items()
                elif choice == "3":
                    self.add_item()
                elif choice == "4":
                    self.update_quantity()
                elif choice == "5":
                    self.show_low_stock()
                elif choice == "6":
                    self.generate_report()
                elif choice == "7":
                    self.show_total_value()
                elif choice == "8":
                    self.save_changes()
                elif choice == "0":
                    print("Сохранение изменений...")
                    self.save_changes()
                    print("До свидания!")
                    break
                else:
                    print("Ошибка: неверный выбор. Попробуйте снова.")
                
                input("\nНажмите Enter для продолжения...")
                
            except KeyboardInterrupt:
                print("\n\nПрерывание работы. Сохранение изменений...")
                self.save_changes()
                print("До свидания!")
                break
            except Exception as e:
                print(f"\nПроизошла ошибка: {e}")
                input("Нажмите Enter для продолжения...")

def main():
    """Главная функция."""
    parser = argparse.ArgumentParser(description='Система управления складом JYSK')
    parser.add_argument('--csv', default='warehouse_data.csv', help='CSV файл для хранения данных')
    parser.add_argument('--search', help='Поиск товаров по названию')
    parser.add_argument('--report', action='store_true', help='Генерировать отчет')
    
    args = parser.parse_args()
    
    if args.search:
        # Режим поиска из командной строки
        manager = WarehouseManager(args.csv)
        results = manager.search_items(args.search)
        if results:
            print(f"Найдено товаров: {len(results)}")
            for item in results:
                print(item)
        else:
            print(f"Товары по запросу '{args.search}' не найдены")
    elif args.report:
        # Режим генерации отчета
        manager = WarehouseManager(args.csv)
        print(manager.generate_report())
    else:
        # Интерактивный режим
        cli = WarehouseCLI()
        cli.run()

if __name__ == "__main__":
    main()
