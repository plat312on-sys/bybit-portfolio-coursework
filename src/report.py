"""Текстовый отчёт, таблица и два SVG-графика без внешних зависимостей."""

from html import escape

from src.analyze import basic_stats


def formatted(value):
    return '-' if value is None else f'{value:.2f}'


def bar_chart(title, labels, values, unit):
    height = 100 + 55 * len(labels)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="880" '
             f'height="{height}" viewBox="0 0 880 {height}" role="img" '
             f'aria-label="{escape(title)}">',
             '<rect width="100%" height="100%" fill="white"/>',
             f'<text x="20" y="32" font-size="21">{escape(title)}</text>']
    maximum = max(values, default=0)
    for index, (label, value) in enumerate(zip(labels, values)):
        top = 60 + 55 * index
        width = float(value / maximum * 570) if maximum else 0
        parts += [f'<text x="20" y="{top + 23}" font-size="18">'
                  f'{escape(label)}</text>',
                  f'<rect x="110" y="{top}" width="{width:.3f}" '
                  'height="30" fill="#555"/>',
                  f'<text x="{120 + width:.3f}" y="{top + 23}" '
                  f'font-size="16">{formatted(value)} {escape(unit)}</text>']
    parts.append('</svg>')
    return ''.join(parts)


def write_report(summary, results, history, messages, timestamp, directory):
    directory.mkdir(parents=True, exist_ok=True)
    stats = basic_stats(p.value for p in summary.positions)
    lines = ['Учебный анализ спотового портфеля Bybit',
             'Синтетические данные. Котировки не являются текущими.',
             f'Время снимка UTC: {timestamp.isoformat()}', '',
             'Актив; Количество; Цена USDT; Стоимость USDT; Доля %']
    html_rows = []
    for p in summary.positions:
        fields = [p.coin, str(p.quantity), formatted(p.price_usdt),
                  formatted(p.value), formatted(summary.shares[p.coin])]
        lines.append('; '.join(fields))
        html_rows.append('<tr>' + ''.join(f'<td>{escape(v)}</td>' for v in fields)
                         + '</tr>')
    if not summary.positions:
        lines.append('Портфель пуст')
    lines += ['', f'Известная стоимость: {formatted(summary.known_value)} USDT',
              f'Полная стоимость: {formatted(summary.total_value)} USDT']
    if not summary.complete:
        lines.append('Неполная сводка: общая стоимость и доли недоступны')
    lines += ['', 'Статистика стоимости оценённых позиций, USDT:',
              f'Среднее: {formatted(stats["mean"])}',
              f'Минимум: {formatted(stats["min"])}',
              f'Максимум: {formatted(stats["max"])}',
              f'Количество: {stats["count"]}', '', 'Результат открытых позиций:']
    for coin, result in results.items():
        if result.status == 'ok':
            lines.append(f'{coin}: себестоимость {formatted(result.remaining_cost)}, '
                         f'стоимость {formatted(result.current_value)}, '
                         f'результат {formatted(result.pnl)} USDT '
                         f'({formatted(result.pnl_percent)}%)')
        else:
            lines.append(f'{coin}: недостаточно данных. {result.reason}')
    lines += ['', f'Операций в исходном наборе: {len(history.operations)}',
              'История операций:']
    for op in sorted(history.operations, key=lambda x: (x.time, x.id)):
        lines.append(f'{op.id}; {op.time.isoformat()}; {op.coin}; {op.kind}; '
                     f'{op.quantity}; {formatted(op.price_usdt)}; '
                     f'{op.fee} {op.fee_coin}')
    lines += ['', 'Очистка данных:'] + (messages or ['Повторов нет'])
    known = [p for p in summary.positions if p.value is not None]
    if known:
        largest = max(known, key=lambda p: p.value)
        lines += ['', f'Вывод: наибольшая известная стоимость у {largest.coin}: '
                  f'{formatted(largest.value)} USDT.']
    lines.append('Расчёт описывает только загруженный учебный снимок.')
    text = '\n'.join(lines) + '\n'
    (directory / 'report.txt').write_text(text, encoding='utf-8')
    values_svg = bar_chart('Стоимость позиций', [p.coin for p in known],
                           [p.value for p in known], 'USDT')
    if summary.complete and summary.total_value:
        shares_svg = bar_chart('Структура портфеля', list(summary.shares),
                               list(summary.shares.values()), '%')
    else:
        shares_svg = bar_chart('Доли недоступны при неполной или нулевой оценке',
                               [], [], '%')
    (directory / 'values.svg').write_text(values_svg, encoding='utf-8')
    (directory / 'shares.svg').write_text(shares_svg, encoding='utf-8')
    document = ('<!doctype html><html lang="ru"><meta charset="utf-8">'
                '<title>Спотовый портфель Bybit</title><style>'
                'body{font:17px Arial;color:#000;background:#fff;'
                'max-width:1000px;margin:32px auto;padding:0 20px}'
                'table{border-collapse:collapse;width:100%}'
                'td,th{border:1px solid #777;padding:9px;text-align:right}'
                'td:first-child,th:first-child{text-align:left}'
                'pre{white-space:pre-wrap;font:15px Consolas,monospace}'
                'svg{max-width:100%;height:auto;font-family:Arial}'
                '</style><h1>Спотовый портфель Bybit</h1>'
                '<p>Учебные данные. Снимок: ' + escape(timestamp.isoformat())
                + '</p><table><tr><th>Актив</th><th>Количество</th>'
                '<th>Цена, USDT</th><th>Стоимость, USDT</th><th>Доля, %</th></tr>'
                + ''.join(html_rows) + '</table><p>Полная стоимость: '
                + formatted(summary.total_value) + ' USDT</p>'
                + values_svg + shares_svg + '<h2>Отчёт</h2><pre>'
                + escape(text) + '</pre></html>')
    (directory / 'dashboard.html').write_text(document, encoding='utf-8')
    return text
