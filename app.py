"""Запуск учебного CSV-анализатора спотового портфеля."""

import argparse
import sys
import webbrowser
from dataclasses import asdict
from pathlib import Path

from src.load import load_dataset
from src.performance import calculate_result
from src.portfolio import build_summary, value_positions
from src.report import write_report
from src.storage import Storage, StorageError


def run(data, output):
    balances, quotes, history, messages, timestamp = load_dataset(data)
    summary = build_summary(value_positions(balances, quotes))
    output.mkdir(parents=True, exist_ok=True)
    storage = Storage(output / 'portfolio.db')
    added = storage.save_operations(history)
    storage.save_snapshot({'balances': [asdict(b) for b in balances],
                           'quotes': {k: asdict(q) for k, q in quotes.items()},
                           'snapshot_at': timestamp})
    results = {
        balance.coin: calculate_result(storage.load_operations(balance.coin),
                                       balance.total, quotes.get(balance.coin))
        for balance in balances if balance.coin != 'USDT'
    }
    text = write_report(summary, results, history, messages, timestamp, output)
    return text, added


def main():
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description='Учебный портфель Bybit из CSV')
    parser.add_argument('--data', type=Path, default=root / 'data')
    parser.add_argument('--output', type=Path, default=root / 'output')
    parser.add_argument('--open', action='store_true', dest='open_browser')
    args = parser.parse_args()
    try:
        text, added = run(args.data, args.output)
    except (OSError, ValueError, TypeError, KeyError, StorageError) as error:
        print(f'Ошибка: {error}', file=sys.stderr)
        return 1
    print(text)
    print(f'Новых операций в SQLite: {added}')
    print(f'Результат: {(args.output / "dashboard.html").resolve()}')
    if args.open_browser:
        webbrowser.open((args.output / 'dashboard.html').resolve().as_uri())
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
