"""Стоимость и структура спотового портфеля; интерфейсы КТ3, п. 4.3."""

from decimal import Decimal

from src.models import Position, Summary


def valid_decimal(value, name):
    """Проверить конечное неотрицательное число без преобразования float."""
    if not isinstance(value, Decimal):
        raise TypeError(f'{name}: требуется Decimal')
    if not value.is_finite() or value < 0:
        raise ValueError(f'{name}: требуется конечное число >= 0')


def value_positions(balances, quotes):
    """Вернуть позиции; при отсутствии цены стоимость равна None."""
    positions = []
    seen = set()
    for balance in balances:
        if not balance.coin or balance.coin in seen:
            raise ValueError('Пустой или повторяющийся тикер')
        seen.add(balance.coin)
        valid_decimal(balance.total, 'Количество')
        quote = quotes.get(balance.coin)
        if quote is not None and quote.coin != balance.coin:
            raise ValueError('Тикер котировки не совпадает с ключом')
        price = Decimal('1') if balance.coin == 'USDT' else (
            quote.price_usdt if quote is not None else None
        )
        if price is not None:
            valid_decimal(price, 'Цена')
        value = balance.total * price if price is not None else None
        positions.append(Position(balance.coin, balance.total, price, value))
    return positions


def build_summary(positions):
    """При неполных ценах общая стоимость и все доли неизвестны."""
    positions = tuple(positions)
    seen = set()
    for position in positions:
        if not position.coin or position.coin in seen:
            raise ValueError('Пустой или повторяющийся тикер')
        seen.add(position.coin)
        valid_decimal(position.quantity, 'Количество')
        if position.value is not None:
            valid_decimal(position.value, 'Стоимость')
    known = sum((p.value for p in positions if p.value is not None), Decimal(0))
    complete = all(p.value is not None for p in positions)
    total = known if complete else None
    shares = {
        p.coin: p.value / known * 100 if complete and known > 0 else None
        for p in positions
    }
    return Summary(positions, known, total, shares, complete)
