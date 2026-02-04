"""
Калькулятор стоимости доставки (Кейс 3).
Расчитывает стоимость доставки по весу и расстоянию с учетом различных факторов.
"""
import argparse
from enum import Enum
from typing import Dict, Optional
from dataclasses import dataclass
import json

class DeliveryMethod(Enum):
    """Способы доставки."""
    COURIER = "курьер"
    PICKUP = "самовывоз"
    POST = "почта"
    EXPRESS = "экспресс-доставка"

class DeliveryStatus(Enum):
    """Статусы доставки."""
    PENDING = "в обработке"
    PROCESSING = "в пути"
    DELIVERED = "доставлено"
    CANCELLED = "отменено"
    RETURNED = "возврат"

@dataclass
class DeliveryCalculation:
    """Результат расчета стоимости доставки."""
    base_cost: float
    weight_cost: float
    distance_cost: float
    urgent_cost: float
    floor_cost: float
    total_cost: float
    currency: str
    delivery_days: int
    formula: str

class DeliveryCalculator:
    """Калькулятор стоимости доставки."""
    
    def __init__(self):
        # Базовые тарифы (в сомони)
        self.base_costs = {
            DeliveryMethod.COURIER: 300.0,
            DeliveryMethod.PICKUP: 50.0,
            DeliveryMethod.POST: 150.0,
            DeliveryMethod.EXPRESS: 500.0
        }
        
        # Стоимость за кг веса
        self.weight_rate = 50.0  # сомони за кг
        
        # Стоимость за км расстояния
        self.distance_rate = 20.0  # сомони за км
        
        # Надбавка за срочность
        self.urgent_surcharge_rate = 0.5  # 50% от базовой стоимости
        
        # Стоимость за подъем на этаж
        self.floor_rate = 100.0  # сомони за этаж (начиная со 2-го)
    
    def calculate_delivery_cost(
        self,
        weight: float,
        distance: float,
        method: DeliveryMethod = DeliveryMethod.COURIER,
        is_urgent: bool = False,
        has_lift: bool = False,
        floor: int = 1
    ) -> DeliveryCalculation:
        """Расчет стоимости доставки."""
        
        # Базовая стоимость в зависимости от способа доставки
        base_cost = self.base_costs[method]
        
        # Надбавка за вес
        weight_cost = weight * self.weight_rate
        
        # Надбавка за расстояние
        distance_cost = distance * self.distance_rate
        
        # Надбавка за срочность
        urgent_cost = base_cost * self.urgent_surcharge_rate if is_urgent else 0
        
        # Надбавка за подъем на этаж
        floor_cost = max(0, (floor - 1)) * self.floor_rate if has_lift and floor > 1 else 0
        
        # Итоговая стоимость
        total_cost = base_cost + weight_cost + distance_cost + urgent_cost + floor_cost
        
        # Округляем до 2 знаков после запятой
        total_cost = round(total_cost, 2)
        
        # Расчет примерного количества дней доставки
        delivery_days = self.calculate_delivery_days(distance, method, is_urgent)
        
        # Формула расчета
        formula_parts = [
            f"Базовая стоимость ({base_cost} сомони)",
            f"Вес ({weight} кг × {self.weight_rate})",
            f"Расстояние ({distance} км × {self.distance_rate})"
        ]
        
        if urgent_cost > 0:
            formula_parts.append(f"Срочная доставка ({urgent_cost} сомони)")
        
        if floor_cost > 0:
            formula_parts.append(f"Подъем на этаж ({floor_cost} сомони)")
        
        formula = " + ".join(formula_parts)
        
        return DeliveryCalculation(
            base_cost=base_cost,
            weight_cost=weight_cost,
            distance_cost=distance_cost,
            urgent_cost=urgent_cost,
            floor_cost=floor_cost,
            total_cost=total_cost,
            currency="TJS",
            delivery_days=delivery_days,
            formula=formula
        )
    
    def calculate_delivery_days(
        self,
        distance: float,
        method: DeliveryMethod,
        is_urgent: bool
    ) -> int:
        """Расчет примерного количества дней доставки."""
        
        if method == DeliveryMethod.PICKUP:
            return 1
        
        base_days = 1
        if distance <= 20:
            base_days = 1
        elif distance <= 100:
            base_days = 2
        elif distance <= 500:
            base_days = 3
        else:
            base_days = 4 + (distance // 500)
        
        if method == DeliveryMethod.EXPRESS:
            base_days = max(1, base_days - 2)
        elif method == DeliveryMethod.POST:
            base_days += 2
        
        if is_urgent:
            base_days = max(1, base_days - 1)
        
        return base_days
    
    def get_delivery_info(self, calculation: DeliveryCalculation) -> str:
        """Форматирование информации о доставке."""
        info = []
        info.append("=" * 50)
        info.append("РАСЧЕТ СТОИМОСТИ ДОСТАВКИ")
        info.append("=" * 50)
        info.append(f"Базовая стоимость: {calculation.base_cost:.2f} сомони")
        info.append(f"Надбавка за вес: {calculation.weight_cost:.2f} сомони")
        info.append(f"Надбавка за расстояние: {calculation.distance_cost:.2f} сомони")
        
        if calculation.urgent_cost > 0:
            info.append(f"Надбавка за срочность: {calculation.urgent_cost:.2f} сомони")
        
        if calculation.floor_cost > 0:
            info.append(f"Надбавка за подъем на этаж: {calculation.floor_cost:.2f} сомони")
        
        info.append("-" * 50)
        info.append(f"ИТОГО: {calculation.total_cost:.2f} сомони")
        info.append(f"Срок доставки: {calculation.delivery_days} дней")
        info.append(f"Валюта: {calculation.currency}")
        info.append("=" * 50)
        
        return "\n".join(info)

class DeliveryCLI:
    """Интерфейс командной строки для калькулятора доставки."""
    
    def __init__(self):
        self.calculator = DeliveryCalculator()
        self.history = []
    
    def get_float_input(self, prompt: str, min_value: float = 0.0) -> float:
        """Получение вещественного числа от пользователя."""
        while True:
            try:
                value = float(input(prompt))
                if value >= min_value:
                    return value
                else:
                    print(f"Значение должно быть не менее {min_value}")
            except ValueError:
                print("Ошибка: введите число")
    
    def get_int_input(self, prompt: str, min_value: int = 1) -> int:
        """Получение целого числа от пользователя."""
        while True:
            try:
                value = int(input(prompt))
                if value >= min_value:
                    return value
                else:
                    print(f"Значение должно быть не менее {min_value}")
            except ValueError:
                print("Ошибка: введите целое число")
    
    def get_delivery_method(self) -> DeliveryMethod:
        """Выбор способа доставки."""
        print("\nСпособы доставки:")
        for i, method in enumerate(DeliveryMethod, 1):
            print(f"{i}. {method.value}")
        
        while True:
            try:
                choice = int(input("Выберите способ доставки (1-4): "))
                if 1 <= choice <= 4:
                    return list(DeliveryMethod)[choice - 1]
                else:
                    print("Ошибка: выберите число от 1 до 4")
            except ValueError:
                print("Ошибка: введите число от 1 до 4")
    
    def interactive_calculation(self):
        """Интерактивный расчет стоимости доставки."""
        print("\n" + "=" * 50)
        print("КАЛЬКУЛЯТОР СТОИМОСТИ ДОСТАВКИ")
        print("=" * 50)
        
        # Ввод параметров
        weight = self.get_float_input("Введите вес заказа (кг): ", 0.1)
        distance = self.get_float_input("Введите расстояние доставки (км): ", 0.1)
        method = self.get_delivery_method()
        
        is_urgent = input("Срочная доставка? (д/н): ").lower().startswith('д')
        has_lift = input("Нужен подъем на этаж? (д/н): ").lower().startswith('д')
        
        floor = 1
        if has_lift:
            floor = self.get_int_input("Введите номер этажа: ", 1)
        
        # Расчет
        calculation = self.calculator.calculate_delivery_cost(
            weight, distance, method, is_urgent, has_lift, floor
        )
        
        # Вывод результата
        print("\n" + self.calculator.get_delivery_info(calculation))
        
        # Сохранение в историю
        self.history.append({
            'timestamp': str(datetime.now()),
            'calculation': calculation
        })
        
        # Сохранение в JSON
        self.save_calculation_to_json(calculation)
        
        return calculation
    
    def save_calculation_to_json(self, calculation: DeliveryCalculation):
        """Сохранение расчета в JSON файл."""
        filename = f"delivery_calculation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        data = {
            'timestamp': datetime.now().isoformat(),
            'base_cost': calculation.base_cost,
            'weight_cost': calculation.weight_cost,
            'distance_cost': calculation.distance_cost,
            'urgent_cost': calculation.urgent_cost,
            'floor_cost': calculation.floor_cost,
            'total_cost': calculation.total_cost,
            'currency': calculation.currency,
            'delivery_days': calculation.delivery_days,
            'formula': calculation.formula
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"\nРасчет сохранен в файл: {filename}")
    
    def batch_calculation(self, weights: list, distances: list, method: DeliveryMethod):
        """Пакетный расчет для нескольких параметров."""
        print("\nПАКЕТНЫЙ РАСЧЕТ")
        print("-" * 30)
        
        results = []
        for i, (weight, distance) in enumerate(zip(weights, distances)):
            calculation = self.calculator.calculate_delivery_cost(weight, distance, method)
            results.append(calculation)
            print(f"{i+1}. Вес: {weight}кг, Расстояние: {distance}км -> {calculation.total_cost:.2f} сомони")
        
        return results
    
    def show_tariffs(self):
        """Показать текущие тарифы."""
        print("\nТЕКУЩИЕ ТАРИФЫ")
        print("=" * 30)
        print(f"Стоимость за кг веса: {self.calculator.weight_rate} сомони")
        print(f"Стоимость за км расстояния: {self.calculator.distance_rate} сомони")
        print(f"Надбавка за срочность: {self.calculator.urgent_surcharge_rate * 100}% от базовой стоимости")
        print(f"Стоимость за подъем на этаж: {self.calculator.floor_rate} сомони (со 2-го этажа)")
        print("\nБазовая стоимость по способам доставки:")
        for method, cost in self.calculator.base_costs.items():
            print(f"  {method.value}: {cost} сомони")
    
    def run(self):
        """Запуск CLI интерфейса."""
        print("Добро пожаловать в калькулятор стоимости доставки JYSK!")
        
        while True:
            print("\n" + "=" * 40)
            print("МЕНЮ КАЛЬКУЛЯТОРА ДОСТАВКИ")
            print("=" * 40)
            print("1. Рассчитать стоимость доставки")
            print("2. Показать текущие тарифы")
            print("3. Тестовый расчет")
            print("0. Выход")
            print("=" * 40)
            
            choice = input("Выберите пункт меню: ").strip()
            
            if choice == "1":
                self.interactive_calculation()
            elif choice == "2":
                self.show_tariffs()
            elif choice == "3":
                # Тестовый расчет с примерными данными
                print("\nТЕСТОВЫЙ РАСЧЕТ")
                test_calc = self.calculator.calculate_delivery_cost(
                    weight=5.5,
                    distance=120,
                    method=DeliveryMethod.COURIER,
                    is_urgent=True,
                    has_lift=True,
                    floor=5
                )
                print(self.calculator.get_delivery_info(test_calc))
            elif choice == "0":
                print("До свидания!")
                break
            else:
                print("Ошибка: неверный выбор. Попробуйте снова.")
            
            input("\nНажмите Enter для продолжения...")

def main():
    """Главная функция."""
    from datetime import datetime
    
    parser = argparse.ArgumentParser(description='Калькулятор стоимости доставки')
    parser.add_argument('--weight', type=float, help='Вес заказа в кг')
    parser.add_argument('--distance', type=float, help='Расстояние доставки в км')
    parser.add_argument('--method', choices=['курьер', 'самовывоз', 'почта', 'экспресс-доставка'], 
                       default='курьер', help='Способ доставки')
    parser.add_argument('--urgent', action='store_true', help='Срочная доставка')
    parser.add_argument('--lift', action='store_true', help='Подъем на этаж')
    parser.add_argument('--floor', type=int, default=1, help='Номер этажа')
    parser.add_argument('--batch', help='JSON файл с пакетными данными')
    
    args = parser.parse_args()
    
    calculator = DeliveryCalculator()
    
    if args.weight and args.distance:
        # Режим расчета из командной строки
        method = DeliveryMethod(args.method)
        calculation = calculator.calculate_delivery_cost(
            args.weight, args.distance, method, args.urgent, args.lift, args.floor
        )
        print(calculator.get_delivery_info(calculation))
    elif args.batch:
        # Пакетный режим
        try:
            with open(args.batch, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            weights = data['weights']
            distances = data['distances']
            method = DeliveryMethod(data.get('method', 'курьер'))
            
            cli = DeliveryCLI()
            cli.batch_calculation(weights, distances, method)
        except Exception as e:
            print(f"Ошибка при обработке пакетного файла: {e}")
    else:
        # Интерактивный режим
        cli = DeliveryCLI()
        cli.run()

if __name__ == "__main__":
    main()
