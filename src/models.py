"""Общие типы из КТ3. None означает неизвестное значение."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True)
class Balance:
    coin: str
    total: Decimal
    available: Decimal | None = None


@dataclass(frozen=True)
class Quote:
    coin: str
    price_usdt: Decimal | None
    received_at: datetime


@dataclass(frozen=True)
class Position:
    coin: str
    quantity: Decimal
    price_usdt: Decimal | None
    value: Decimal | None


@dataclass(frozen=True)
class Summary:
    positions: tuple[Position, ...]
    known_value: Decimal
    total_value: Decimal | None
    shares: dict[str, Decimal | None]
    complete: bool


@dataclass(frozen=True)
class Operation:
    id: str
    time: datetime
    coin: str
    kind: str
    quantity: Decimal
    price_usdt: Decimal | None
    fee: Decimal
    fee_coin: str


@dataclass(frozen=True)
class History:
    operations: tuple[Operation, ...]
    complete: bool = False
    initial_cost_known: bool = False


@dataclass(frozen=True)
class Result:
    remaining_cost: Decimal | None
    current_value: Decimal | None
    pnl: Decimal | None
    pnl_percent: Decimal | None
    status: str
    reason: str = ''
