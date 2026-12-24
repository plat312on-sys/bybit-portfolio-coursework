# КТ4. Модуль расчёта портфеля

Пустовалов Платон, 2ИИ1. Процессы разработки ПО, ОП.09.
Проект: отслеживание спотового криптопортфеля на Bybit.

Реализованы `value_positions(balances, quotes)` и
`build_summary(positions)` из КТ3, пункт 4.3.
Суммы считаются через Decimal; неизвестная цена не заменяется нулём.

Python 3.12 или новее. Из корня проекта:

```sh
python -m pip install -r requirements.txt
python app.py
python -m flake8 src tests app.py
python -m pytest -q
```

Контрольный пример: позиции 60 и 40 USDT, сумма 100 USDT,
доли 60% и 40%. Модуль содержит 15 тестовых методов.
Тесты написаны как unittest.TestCase: pytest выполняет их без изменений.
Дополнительный локальный запуск: `python -m unittest discover -v`.

CI: `.github/workflows/ci.yml`, линтер flake8 и тесты pytest.
Порядок публикации и чек-лист ревью: `docs/kt4.md`.
