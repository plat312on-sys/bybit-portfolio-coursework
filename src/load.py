"""Загрузка учебных CSV и очистка пустых и повторяющихся строк."""

import csv
import json
from datetime import datetime
from decimal import Decimal, InvalidOperation

from src.models import Balance, History, Operation, Quote
from src.portfolio import valid_decimal


def number(text):
    try:
        value = Decimal(str(text).strip())
    except InvalidOperation as error:
        raise ValueError('Неверное число в CSV') from error
    valid_decimal(value, 'Число CSV')
    return value


def utc_time(text):
    value = datetime.fromisoformat(text.strip().replace('Z', '+00:00'))
    if value.utcoffset() is None or value.utcoffset().total_seconds() != 0:
        raise ValueError('Время должно быть в UTC')
    return value


def read_rows(path, columns):
    with open(path, encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if not set(columns).issubset(reader.fieldnames or []):
            raise ValueError(f'{path.name}: отсутствуют обязательные столбцы')
        for line, row in enumerate(reader, 2):
            if None in row:
                raise ValueError(f'{path.name}:{line}: лишние поля')
            if not any((value or '').strip() for value in row.values()):
                continue
            if any(row[key] is None for key in columns):
                raise ValueError(f'{path.name}:{line}: строка неполная')
            yield row


def load_dataset(directory):
    """Вернуть остатки, цены, историю и сообщения очистки."""
    metadata = json.loads((directory / 'metadata.json').read_text('utf-8'))
    timestamp = utc_time(metadata['snapshot_at'])
    messages = []
    balances = {}
    for row in read_rows(directory / 'balances.csv', ['coin', 'total', 'available']):
        coin = row['coin'].strip().upper()
        if not coin:
            raise ValueError('Не указан актив')
        total = number(row['total'])
        available = number(row['available']) if row['available'].strip() else None
        if available is not None and available > total:
            raise ValueError('Доступный остаток больше общего')
        balance = Balance(coin, total, available)
        if coin in balances:
            if balances[coin] != balance:
                raise ValueError(f'Противоречащие остатки: {coin}')
            messages.append(f'Удалён повтор остатка {coin}')
        balances[coin] = balance
    quotes = {}
    for row in read_rows(directory / 'quotes.csv', ['coin', 'price_usdt']):
        coin = row['coin'].strip().upper()
        price = number(row['price_usdt']) if row['price_usdt'].strip() else None
        if not coin or coin in quotes:
            raise ValueError('Пустой или повторяющийся тикер котировки')
        quotes[coin] = Quote(coin, price, timestamp)
    operations = {}
    columns = ['id', 'time', 'coin', 'kind', 'quantity', 'price_usdt',
               'fee', 'fee_coin']
    for row in read_rows(directory / 'operations.csv', columns):
        operation = Operation(
            row['id'].strip(), utc_time(row['time']), row['coin'].strip().upper(),
            row['kind'].strip().lower(), number(row['quantity']),
            number(row['price_usdt']) if row['price_usdt'].strip() else None,
            number(row['fee']), row['fee_coin'].strip().upper(),
        )
        if not operation.id or not operation.coin:
            raise ValueError('Не указан id или актив операции')
        if operation.id in operations:
            if operations[operation.id] != operation:
                raise ValueError('Противоречащие операции с одинаковым id')
            messages.append(f'Удалён повтор операции {operation.id}')
        operations[operation.id] = operation
    history = History(tuple(operations.values()),
                      metadata.get('history_complete') is True,
                      metadata.get('initial_cost_known') is True)
    return list(balances.values()), quotes, history, messages, timestamp
