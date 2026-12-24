"""Контрольный пример модуля КТ4."""

from datetime import datetime, timezone
from decimal import Decimal

from src.models import Balance, Quote
from src.portfolio import build_summary, value_positions


if __name__ == '__main__':
    balances = [Balance('SOL', Decimal('2')), Balance('USDT', Decimal('40'))]
    quotes = {'SOL': Quote('SOL', Decimal('30'), datetime.now(timezone.utc))}
    summary = build_summary(value_positions(balances, quotes))
    for position in summary.positions:
        print(position.coin, position.value, summary.shares[position.coin])
    print('Итого:', summary.total_value, 'USDT')
