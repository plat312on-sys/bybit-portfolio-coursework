# Git и pull request

Ветки опубликованы, изменения разделены на три PR:

- PR № 1: https://github.com/plat312on-sys/bybit-portfolio-coursework/pull/1 (feature/portfolio в main)
- PR № 2: https://github.com/plat312on-sys/bybit-portfolio-coursework/pull/2 (feature/import-storage в feature/portfolio)
- PR № 3: https://github.com/plat312on-sys/bybit-portfolio-coursework/pull/3 (feature/report в feature/import-storage)

PR подготовлены последовательно. Сначала нужно проверить и одобрить PR № 1.
После его слияния в main базовую ветку PR № 2 следует поменять на main.
После слияния второго PR базовую ветку PR № 3 также следует поменять на main.
Перед каждым слиянием требуется успешный CI и независимое одобрение.

Чек-лист: соответствие КТ3, понятные имена, Decimal, отсутствие подмены
неизвестных значений нулём, граничные и ошибочные случаи, зелёные проверки.
Независимый ревьюер пока не назначен. Слияние не выполнено.
