"""Статистика стоимости позиций в одной валюте USDT."""

from decimal import Decimal


def basic_stats(values):
    values = tuple(value for value in values if value is not None)
    if not values:
        return {'mean': None, 'min': None, 'max': None, 'count': 0}
    return {'mean': sum(values, Decimal(0)) / len(values),
            'min': min(values), 'max': max(values), 'count': len(values)}
