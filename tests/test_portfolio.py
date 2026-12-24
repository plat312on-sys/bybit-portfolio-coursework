"""Корректные, ошибочные и граничные случаи модуля КТ4."""

from datetime import datetime, timezone
from decimal import Decimal as D
from unittest import TestCase

from src.models import Balance, Position, Quote
from src.portfolio import build_summary, value_positions


NOW = datetime(2026, 12, 23, tzinfo=timezone.utc)


class TestPortfolio(TestCase):
    def test_position_value(self):
        result = value_positions([Balance('SOL', D('2'))], {
            'SOL': Quote('SOL', D('30'), NOW)
        })
        self.assertEqual(result[0].value, D('60'))

    def test_summary_60_40(self):
        result = build_summary([
            Position('SOL', D('2'), D('30'), D('60')),
            Position('USDT', D('40'), D('1'), D('40')),
        ])
        self.assertEqual(result.total_value, D('100'))
        self.assertEqual(result.shares, {'SOL': D('60'), 'USDT': D('40')})
        self.assertTrue(result.complete)

    def test_missing_quote(self):
        result = value_positions([Balance('SOL', D('2'))], {})
        self.assertIsNone(result[0].price_usdt)
        self.assertIsNone(result[0].value)

    def test_explicit_missing_quote(self):
        result = value_positions([Balance('SOL', D('2'))], {
            'SOL': Quote('SOL', None, NOW)
        })
        self.assertIsNone(result[0].value)

    def test_incomplete_summary(self):
        result = build_summary([
            Position('SOL', D('2'), None, None),
            Position('USDT', D('40'), D('1'), D('40')),
        ])
        self.assertEqual(result.known_value, D('40'))
        self.assertIsNone(result.total_value)
        self.assertEqual(result.shares, {'SOL': None, 'USDT': None})
        self.assertFalse(result.complete)

    def test_usdt_price_is_one(self):
        result = value_positions([Balance('USDT', D('10'))], {})
        self.assertEqual(result[0].value, D('10'))

    def test_empty_portfolio(self):
        result = build_summary(value_positions([], {}))
        self.assertEqual(result.total_value, D('0'))
        self.assertEqual(result.shares, {})

    def test_zero_total(self):
        result = build_summary([Position('SOL', D('0'), D('30'), D('0'))])
        self.assertIsNone(result.shares['SOL'])

    def test_decimal_precision(self):
        result = value_positions([Balance('X', D('0.1'))], {
            'X': Quote('X', D('0.2'), NOW)
        })
        self.assertEqual(result[0].value, D('0.02'))

    def test_negative_quantity(self):
        with self.assertRaises(ValueError):
            value_positions([Balance('SOL', D('-1'))], {})

    def test_nonfinite_price(self):
        for price in ('NaN', 'Infinity', '-1'):
            with self.subTest(price=price), self.assertRaises(ValueError):
                value_positions([Balance('SOL', D('1'))], {
                    'SOL': Quote('SOL', D(price), NOW)
                })

    def test_float_is_rejected(self):
        with self.assertRaises(TypeError):
            value_positions([Balance('SOL', 0.1)], {})

    def test_duplicate_coin(self):
        with self.assertRaises(ValueError):
            value_positions([Balance('SOL', D(1)), Balance('SOL', D(2))], {})

    def test_quote_coin_mismatch(self):
        with self.assertRaises(ValueError):
            value_positions([Balance('SOL', D(1))], {
                'SOL': Quote('BTC', D(30), NOW)
            })

    def test_summary_duplicate_coin(self):
        position = Position('SOL', D(1), D(30), D(30))
        with self.assertRaises(ValueError):
            build_summary([position, position])
