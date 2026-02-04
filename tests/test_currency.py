"""Тесты для модуля работы с валютой."""
import pytest
from core.currency import Currency, format_currency


def test_currency_formatting():
    """Тест форматирования валюты."""
    # Test TJS formatting
    assert str(Currency(100.5, "TJS")) == "100.50 сомони"
    assert str(Currency(50.1234, "TJS")) == "50.12 сомони"
    
    # Test other currencies
    assert str(Currency(100, "USD")) == "100.00 USD"
    assert str(Currency(100, "EUR")) == "100.00 EUR"


def test_currency_to_dict():
    """Тест конвертации валюты в словарь."""
    curr = Currency(150.75, "TJS")
    assert curr.to_dict() == {
        "amount": 150.75,
        "currency": "TJS",
        "formatted": "150.75 сомони"
    }


def test_format_currency_function():
    """Тест функции форматирования валюты."""
    assert format_currency(100, "TJS") == "100.00 сомони"
    assert format_currency(50.5, "USD") == "50.50 USD"


if __name__ == "__main__":
    pytest.main([__file__])
