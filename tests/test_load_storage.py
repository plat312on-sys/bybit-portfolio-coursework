import json
import tempfile
from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path
from unittest import TestCase

from src.load import load_dataset, number, utc_time
from src.models import History
from src.storage import Storage, StorageError


DATA = Path(__file__).resolve().parents[1] / 'data'


class TestLoad(TestCase):
    def test_clean_dataset(self):
        balances, quotes, history, messages, stamp = load_dataset(DATA)
        self.assertEqual(len(balances), 4)
        self.assertEqual(len(history.operations), 5)
        self.assertEqual(quotes['SOL'].price_usdt, D(40))
        self.assertIn('Удалён повтор остатка SOL', messages)
        self.assertEqual(stamp.year, 2026)

    def test_bad_number(self):
        for value in ('abc', 'NaN', '-1'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                number(value)

    def test_time_requires_utc(self):
        with self.assertRaises(ValueError):
            utc_time('2026-12-01T12:00:00')

    def test_missing_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / 'metadata.json').write_text(json.dumps({
                'snapshot_at': '2026-12-01T12:00:00Z'
            }), encoding='utf-8')
            (path / 'balances.csv').write_text('coin,wrong\nSOL,1\n', 'utf-8')
            with self.assertRaises(ValueError):
                load_dataset(path)


class TestStorage(TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'portfolio.db'
        self.storage = Storage(self.path)
        self.history = load_dataset(DATA)[2]

    def test_idempotent_import(self):
        self.assertEqual(self.storage.save_operations(self.history), 5)
        self.assertEqual(self.storage.save_operations(self.history), 0)

    def test_history_survives_restart(self):
        self.storage.save_operations(self.history)
        restored = Storage(self.path).load_operations('SOL')
        self.assertEqual(len(restored.operations), 3)
        self.assertEqual(restored.operations[0].quantity, D(10))
        self.assertTrue(restored.complete)

    def test_snapshot_survives_restart(self):
        self.storage.save_snapshot({'coin': 'SOL', 'quantity': D('0.01')})
        self.assertEqual(Storage(self.path).load_snapshot()['quantity'], '0.01')

    def test_conflict_rolls_back(self):
        self.storage.save_operations(self.history)
        first = self.history.operations[0]
        new = replace(first, id='new-operation')
        conflicting = replace(first, quantity=D(999))
        with self.assertRaises(StorageError):
            self.storage.save_operations(History((new, conflicting), True, True))
        self.assertEqual(len(self.storage.load_operations('SOL').operations), 3)

    def test_empty_storage(self):
        self.assertIsNone(self.storage.load_snapshot())
        self.assertFalse(self.storage.load_operations('SOL').complete)
