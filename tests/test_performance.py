from dataclasses import replace
from datetime import datetime, timezone
from decimal import Decimal as D
from unittest import TestCase

from src.models import History, Operation, Quote
from src.performance import calculate_result


NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)
QUOTE = Quote('SOL', D(40), NOW)


def op(key, kind, quantity, price, fee='0', currency='USDT'):
    return Operation(key, NOW, 'SOL', kind, D(quantity),
                     D(price) if price is not None else None, D(fee), currency)


class TestPerformance(TestCase):
    def test_kt3_control_example(self):
        history = History((op('1', 'buy', '10', '30', '3'),
                           op('2', 'buy', '10', '20', '2'),
                           op('3', 'sell', '5', '25')), True, True)
        result = calculate_result(history, D(15), QUOTE)
        self.assertEqual(result.remaining_cost, D('378.75'))
        self.assertEqual(result.current_value, D('600'))
        self.assertEqual(result.pnl, D('221.25'))
        self.assertEqual(result.pnl_percent.quantize(D('0.01')), D('58.42'))

    def test_unknown_initial_cost(self):
        result = calculate_result(History((), True, False), D(1), QUOTE)
        self.assertEqual(result.status, 'insufficient_data')
        self.assertIsNone(result.pnl)

    def test_incomplete_history(self):
        result = calculate_result(History((), False, True), D(1), QUOTE)
        self.assertEqual(result.status, 'insufficient_data')

    def test_missing_price(self):
        result = calculate_result(History((), True, True), D(1), None)
        self.assertEqual(result.status, 'insufficient_data')

    def test_balance_mismatch(self):
        history = History((op('1', 'buy', '1', '30'),), True, True)
        self.assertEqual(calculate_result(history, D(2), QUOTE).status,
                         'insufficient_data')

    def test_base_currency_fee(self):
        history = History((op('1', 'buy', '10', '30', '1', 'SOL'),), True, True)
        result = calculate_result(history, D(9), QUOTE)
        self.assertEqual(result.remaining_cost, D(300))
        self.assertEqual(result.current_value, D(360))

    def test_unknown_fee_currency(self):
        history = History((op('1', 'buy', '1', '30', '1', 'BNB'),), True, True)
        self.assertEqual(calculate_result(history, D(1), QUOTE).status,
                         'insufficient_data')

    def test_transfer_in_unknown_cost(self):
        history = History((op('1', 'transfer_in', '1', None),), True, True)
        self.assertEqual(calculate_result(history, D(1), QUOTE).status,
                         'insufficient_data')

    def test_transfer_out_is_not_profit(self):
        history = History((op('1', 'buy', '2', '30'),
                           op('2', 'transfer_out', '1', None)), True, True)
        self.assertEqual(calculate_result(history, D(1), QUOTE).remaining_cost,
                         D(30))

    def test_oversell(self):
        history = History((op('1', 'sell', '1', '30'),), True, True)
        self.assertEqual(calculate_result(history, D(0), QUOTE).status,
                         'insufficient_data')

    def test_zero_cost_percent(self):
        history = History((op('1', 'buy', '1', '0'),), True, True)
        result = calculate_result(history, D(1), QUOTE)
        self.assertEqual(result.pnl, D(40))
        self.assertIsNone(result.pnl_percent)

    def test_duplicate_operation(self):
        operation = op('1', 'buy', '1', '30')
        history = History((operation, operation), True, True)
        self.assertEqual(calculate_result(history, D(2), QUOTE).status,
                         'insufficient_data')

    def test_wrong_coin(self):
        operation = replace(op('1', 'buy', '1', '30'), coin='BTC')
        history = History((operation,), True, True)
        self.assertEqual(calculate_result(history, D(1), QUOTE).status,
                         'insufficient_data')
