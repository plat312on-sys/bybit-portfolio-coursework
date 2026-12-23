"""Средняя себестоимость и нереализованный результат из КТ3, п. 4.4."""

from decimal import Decimal

from src.models import Result
from src.portfolio import valid_decimal


def insufficient(reason):
    return Result(None, None, None, None, 'insufficient_data', reason)


def calculate_result(history, quantity, quote):
    """Рассчитать оставшуюся позицию при подтверждённой полной истории."""
    valid_decimal(quantity, 'Текущий остаток')
    if not history.complete or not history.initial_cost_known:
        return insufficient('История или начальная себестоимость не подтверждены')
    if quote is None or quote.price_usdt is None:
        return insufficient('Нет котировки')
    valid_decimal(quote.price_usdt, 'Цена')
    held, cost = Decimal(0), Decimal(0)
    seen = set()
    for operation in sorted(history.operations, key=lambda x: (x.time, x.id)):
        if operation.coin != quote.coin:
            return insufficient('В истории несколько активов')
        if operation.id in seen:
            return insufficient('Повторяющийся идентификатор операции')
        seen.add(operation.id)
        valid_decimal(operation.quantity, 'Количество операции')
        valid_decimal(operation.fee, 'Комиссия')
        if operation.fee and operation.fee_coin not in ('USDT', quote.coin):
            return insufficient('Неизвестна оценка комиссии в другой валюте')
        if operation.kind == 'buy':
            if operation.price_usdt is None:
                return insufficient('Неизвестна цена покупки')
            valid_decimal(operation.price_usdt, 'Цена покупки')
            fee_base = operation.fee if operation.fee_coin == quote.coin else 0
            received = operation.quantity - fee_base
            if received <= 0:
                return insufficient('Покупка не увеличивает остаток')
            held += received
            cost += operation.quantity * operation.price_usdt
            if operation.fee_coin == 'USDT':
                cost += operation.fee
        elif operation.kind in ('sell', 'transfer_out'):
            fee_base = operation.fee if operation.fee_coin == quote.coin else 0
            outgoing = operation.quantity + fee_base
            if outgoing <= 0 or outgoing > held:
                return insufficient('Выбытие превышает остаток или равно нулю')
            cost *= (held - outgoing) / held
            held -= outgoing
        elif operation.kind == 'transfer_in':
            return insufficient('Неизвестна себестоимость входящего перевода')
        else:
            return insufficient('Неподдерживаемая операция')
    if held != quantity:
        return insufficient('Остаток по истории не совпадает с текущим')
    value = quantity * quote.price_usdt
    pnl = value - cost
    percent = pnl / cost * 100 if cost > 0 else None
    return Result(cost, value, pnl, percent, 'ok')
