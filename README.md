# Трекер спотового портфеля Bybit

Пустовалов Платон, 2ИИ1. Процессы разработки ПО, ОП.09.
Учебная версия по проекту КТ2–КТ3. Расчёты и SQLite работают локально.
Внешний источник в MVP заменён на CSV. Сетевой клиент Bybit отложен.
В папке data лежат синтетические данные, а не реальные остатки и котировки.

## Запуск

Требуется Python 3.12 или новее. Для самого приложения зависимости не нужны.
Откройте терминал в папке проекта:

```sh
python app.py --open
```

Программа очистит CSV, сохранит историю в SQLite и создаст папку output:
dashboard.html, report.txt, values.svg, shares.svg, portfolio.db.
dashboard.html можно открыть двойным щелчком.

Свой набор данных:

```sh
python app.py --data data --output output
```

Один каталог output относится к одному источнику и аккаунту.
Для другого независимого набора задайте новую папку --output.
CSV принимаются в формате примера, автоматического импорта экспортов Bybit нет.

## Проверки

```sh
python -m pip install -r requirements.txt
python -m flake8 src tests app.py
python -m pytest -q
```

Те же тесты без установки пакетов: `python -m unittest discover -v`.
CI настроен на push и pull_request: сначала flake8, затем pytest.
Результат удалённого CI подтверждается только запуском GitHub Actions.

## Контрольные значения

Полная стоимость: 1300.00 USDT. Стоимости SOL/BTC/ETH/USDT:
600.00 / 300.00 / 300.00 / 100.00 USDT.
Среднее 325.00, минимум 100.00, максимум 600.00, количество 4.
SOL: остаток 15, себестоимость 378.75, результат +221.25 USDT (+58.42%).
Повторный запуск добавляет 0 новых операций.

## Состав

- src/load.py — загрузка и очистка CSV.
- src/portfolio.py — оценка позиций и сводка, модуль КТ4.
- src/performance.py — средняя себестоимость и результат.
- src/storage.py — SQLite и защита от дублей.
- src/analyze.py — среднее, минимум, максимум, количество.
- src/report.py — таблица, 2 графика, текстовые выводы.
- docs/ — бэклог, доска, требования, архитектура, ретроспектива и защита.

## История Git и проверка изменений

Проект опубликован: https://github.com/plat312on-sys/bybit-portfolio-coursework
Рабочая версия до завершения ревью находится в ветке feature/report.

```sh
git clone https://github.com/plat312on-sys/bybit-portfolio-coursework.git
cd bybit-portfolio-coursework
git switch feature/report
```

- PR № 1: расчёт стоимости и структуры портфеля.
- PR № 2: CSV, SQLite и себестоимость.
- PR № 3: отчёт, два графика и полный запуск MVP.

- https://github.com/plat312on-sys/bybit-portfolio-coursework/pull/1
- https://github.com/plat312on-sys/bybit-portfolio-coursework/pull/2
- https://github.com/plat312on-sys/bybit-portfolio-coursework/pull/3

CI запускает flake8 и pytest при push и pull_request.
Независимое одобрение и слияние в main пока ожидаются.
