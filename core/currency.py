"""Модуль для работы с валютой и форматирования."""
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional


class Currency:
    """Класс для работы с валютой."""
    
    def __init__(self, amount: float, currency_code: str = "TJS"):
        self.amount = Decimal(str(amount)).quantize(Decimal('0.01'), ROUND_HALF_UP)
        self.currency_code = currency_code.upper()
    
    def __str__(self) -> str:
        if self.currency_code == "TJS":
            return f"{self.amount:.2f} сомони"
        return f"{self.amount:.2f} {self.currency_code}"
    
    def to_dict(self) -> dict:
        return {
            "amount": float(self.amount),
            "currency": self.currency_code,
            "formatted": str(self)
        }


def format_currency(amount: float, currency_code: str = "TJS") -> str:
    """Форматирует сумму в соответствии с валютой."""
    return str(Currency(amount, currency_code))


def convert_to_tjs(amount: float, from_currency: str, exchange_rate: float = 1.0) -> float:
    """Конвертирует сумму в таджикские сомони."""
    if from_currency.upper() == "TJS":
        return amount
    return amount * exchange_rate
