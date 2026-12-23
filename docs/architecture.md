# Архитектура

Модульная консольная программа. Один аккаунт, спот, расчётная валюта USDT.

| Модуль | Ответственность |
|---|---|
| app.py | управляет загрузкой, хранением, расчётами и выводом |
| load.py | читает CSV и проверяет поля |
| models.py | общие типы Balance, Quote, Position, Summary, Operation, History, Result |
| portfolio.py | value_positions(balances, quotes), build_summary(positions) из КТ3 |
| performance.py | calculate_result(history, quantity, quote) из КТ3 |
| storage.py | сохраняет снимок и операции в SQLite |
| analyze.py | basic_stats(values) |
| report.py | write_report(...), bar_chart(...) |

```mermaid
flowchart TD
  A[app.py] --> L[load.py]
  A --> S[storage.py]
  A --> P[portfolio.py]
  A --> F[performance.py]
  A --> R[report.py]
  L --> C[CSV]
  S --> D[SQLite]
  R --> M[analyze.py]
```

Расчёты не обращаются к сети или базе. CSV-адаптер заменяет bybit_client,
а report заменяет view для автономной демонстрации.
Storage использует методы с именами save_snapshot, load_snapshot,
save_operations, load_operations. Локальный снимок хранится как JSON
внутри SQLite; load_snapshot возвращает сохранённые поля словарём.
Эта граница уточнена относительно проектного типа Snapshot из КТ3.
Выход: HTML, два SVG, текстовый отчёт и SQLite.
