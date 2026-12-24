"""Сохранение исходного набора в SQLite без дублирования операций."""

import json
import sqlite3
from contextlib import contextmanager
from dataclasses import asdict
from decimal import Decimal
from datetime import datetime

from src.models import History, Operation


class StorageError(Exception):
    pass


def encode(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    raise TypeError(type(value).__name__)


class Storage:
    def __init__(self, path):
        self.path = path

    @contextmanager
    def _connect(self):
        connection = sqlite3.connect(self.path)
        connection.execute('CREATE TABLE IF NOT EXISTS snapshot '
                           '(id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT)')
        connection.execute('CREATE TABLE IF NOT EXISTS operations '
                           '(id TEXT PRIMARY KEY, payload TEXT NOT NULL)')
        connection.execute('CREATE TABLE IF NOT EXISTS metadata '
                           '(id INTEGER PRIMARY KEY CHECK(id=1), '
                           'complete INTEGER, initial_known INTEGER)')
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def save_snapshot(self, snapshot):
        try:
            with self._connect() as connection:
                connection.execute('INSERT OR REPLACE INTO snapshot VALUES (1, ?)',
                                   (json.dumps(snapshot, default=encode),))
        except sqlite3.Error as error:
            raise StorageError('Ошибка сохранения снимка') from error

    def load_snapshot(self):
        with self._connect() as connection:
            row = connection.execute(
                'SELECT payload FROM snapshot WHERE id=1'
            ).fetchone()
            return json.loads(row[0]) if row else None

    def save_operations(self, history):
        """Для одного локального аккаунта: id уникален во всём CSV."""
        try:
            with self._connect() as connection:
                added = 0
                for operation in history.operations:
                    payload = json.dumps(asdict(operation), default=encode)
                    old = connection.execute(
                        'SELECT payload FROM operations WHERE id=?',
                        (operation.id,),
                    ).fetchone()
                    if old and old[0] != payload:
                        raise StorageError('Конфликт данных операции')
                    if old is None:
                        connection.execute('INSERT INTO operations VALUES (?, ?)',
                                           (operation.id, payload))
                        added += 1
                connection.execute(
                    'INSERT OR REPLACE INTO metadata VALUES (1, ?, ?)',
                    (int(history.complete), int(history.initial_cost_known)),
                )
            return added
        except sqlite3.Error as error:
            raise StorageError('Ошибка сохранения истории') from error

    def load_operations(self, coin):
        with self._connect() as connection:
            rows = connection.execute('SELECT payload FROM operations').fetchall()
            meta = connection.execute('SELECT complete, initial_known FROM metadata '
                                      'WHERE id=1').fetchone()
        operations = []
        for row in rows:
            value = json.loads(row[0])
            if value['coin'] != coin:
                continue
            value['time'] = datetime.fromisoformat(value['time'])
            for key in ('quantity', 'price_usdt', 'fee'):
                if value[key] is not None:
                    value[key] = Decimal(value[key])
            operations.append(Operation(**value))
        return History(tuple(operations), bool(meta and meta[0]),
                       bool(meta and meta[1]))
