# КТ4

Модуль src/portfolio.py реализует интерфейсы КТ3, пункт 4.3:
value_positions(balances, quotes), build_summary(positions).
В tests/test_portfolio.py находятся 15 тестовых методов.
Линтер и pytest прошли в GitHub Actions.

Pull request: https://github.com/plat312on-sys/bybit-portfolio-coursework/pull/1

Проверены точность Decimal, пустой портфель, нулевая сумма, отсутствие
котировок, неверные числа, дубли и несовпадение тикера котировки.
Независимое одобрение PR и слияние в main пока ожидаются.
