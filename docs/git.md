# Git и pull request

Локальные ветки созданы последовательно. В main пока только настройка.
feature/portfolio — модуль КТ4.
feature/import-storage — CSV, себестоимость и SQLite.
feature/report — графики, отчёт, интеграционные тесты и документы.

После восстановления истории и создания своего пустого репозитория:

```sh
git remote add github https://github.com/OWNER/bybit-portfolio.git
git push github main:main
git push github feature/portfolio:feature/portfolio
git push github feature/import-storage:feature/import-storage
git push github feature/report:feature/report
```

OWNER заменить на своё имя GitHub.
PR1: feature/portfolio в main. Название: «Расчёт портфеля и тесты».
После зелёного CI и одобрения другого участника слить обычным merge commit.
PR2: feature/import-storage в main. Название: «Импорт CSV и история SQLite».
После зелёного CI и одобрения выполнить merge.
PR3: feature/report в main. Название: «Отчёт, графики и демонстрация MVP».
После зелёного CI и одобрения выполнить merge.
Последовательное слияние обычными merge commit сохраняет базу следующих PR.

Ревью каждого PR: соответствие требованиям, понятные имена, граничные
случаи, обработка ошибок, отсутствие секретов, зелёный линтер и тесты.
Ссылки на реальные PR и CI появятся после публикации. До этого удалённые
PR, одобрение и слияние не считаются выполненными.
