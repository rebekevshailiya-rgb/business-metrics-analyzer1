from datetime import date
from decimal import Decimal, ROUND_HALF_UP
import re
from src.domain.exceptions import ValidationError

CENT = Decimal('0.01')
FORMULAS = {
    'revenue': 'SUM(revenue)',
    'cost': 'SUM(cost)',
    'avg_check': 'SUM(revenue)/SUM(orders_count); empty=0',
    'profitability': '(SUM(revenue)-SUM(cost))/SUM(revenue)*100; empty=0',
}


def validate_month(month: str) -> str:
    if not isinstance(month, str) or not re.fullmatch(r'[0-9]{4}-(0[1-9]|1[0-2])', month):
        raise ValidationError('Период должен иметь формат YYYY-MM', 'month')
    year = int(month[:4])
    if not 1 <= year <= 9998:
        raise ValidationError('Год должен быть от 0001 до 9998', 'month')
    return month


def month_bounds(month: str):
    validate_month(month)
    year, number = map(int, month.split('-'))
    return date(year, number, 1), date(year + (number == 12), number % 12 + 1, 1)


def validate_sale(revenue: Decimal, cost: Decimal, orders: int) -> None:
    if not revenue.is_finite() or revenue <= 0:
        raise ValidationError('Выручка должна быть положительной', 'revenue')
    if not cost.is_finite() or cost < 0:
        raise ValidationError('Затраты не могут быть отрицательными', 'cost')
    if orders < 1:
        raise ValidationError('Нужен хотя бы один заказ', 'orders_count')
    if cost > revenue * 2:
        raise ValidationError('Затраты не должны превышать двойную выручку', 'cost')


def calculate_metrics(revenue: Decimal, cost: Decimal, orders: int):
    # Пустой период по BR-05/06 даёт нули. Убыточная продажа допустима.
    avg = revenue / orders if orders else Decimal('0')
    profitability = (revenue - cost) / revenue * 100 if revenue else Decimal('0')
    return {key: value.quantize(CENT, rounding=ROUND_HALF_UP) for key, value in {
        'revenue': revenue, 'cost': cost, 'avg_check': avg,
        'profitability': profitability,
    }.items()}
