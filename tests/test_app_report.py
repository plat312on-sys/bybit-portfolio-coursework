import tempfile
from decimal import Decimal as D
from pathlib import Path
from unittest import TestCase

from app import run
from src.analyze import basic_stats


DATA = Path(__file__).resolve().parents[1] / 'data'


class TestAppReport(TestCase):
    def test_end_to_end_and_reimport(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            text, added = run(DATA, output)
            self.assertEqual(added, 5)
            self.assertIn('Полная стоимость: 1300.00 USDT', text)
            self.assertIn('результат 221.25 USDT (58.42%)', text)
            self.assertTrue((output / 'values.svg').is_file())
            self.assertTrue((output / 'shares.svg').is_file())
            self.assertIn('<html lang="ru">',
                          (output / 'dashboard.html').read_text('utf-8'))
            self.assertEqual(run(DATA, output)[1], 0)

    def test_stats(self):
        result = basic_stats([D(600), D(300), D(300), D(100), None])
        self.assertEqual(result,
                         {'mean': D(325), 'min': D(100), 'max': D(600), 'count': 4})

    def test_empty_stats(self):
        self.assertEqual(basic_stats([]),
                         {'mean': None, 'min': None, 'max': None, 'count': 0})
