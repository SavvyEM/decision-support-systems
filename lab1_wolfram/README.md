# Лабораторная работа: Интеграция экспертной системы Wolfram|Alpha через API

Программа на Python подключается к Wolfram|Alpha Full Results API, выполняет
15 запросов (10 обязательных категорий + 5 собственных), обрабатывает
JSON-ответы и сохраняет результаты в файлы.

## Структура проекта

```
lab1_wolfram/
├── main.py                     # точка входа
├── config/
│   ├── config.json             # реальный конфиг (AppID и т.д.) — не публикуйте его
│   ├── config.example.json     # шаблон конфига без ключа
│   └── queries.json            # список 15 запросов с категориями
├── src/
│   ├── config_loader.py        # чтение конфигурации
│   ├── wolfram_client.py       # HTTP-клиент Wolfram|Alpha API, retry, обработка ошибок
│   ├── response_processor.py   # извлечение ключевых данных из JSON-ответа
│   ├── storage.py              # сохранение raw/extracted файлов
│   └── logger_setup.py         # настройка логирования (файл + консоль)
├── results/
│   ├── raw/                    # полные JSON-ответы API (по одному файлу на запрос)
│   └── extracted/              # извлечённые данные: *.json, summary.json, summary.txt
├── logs/
│   └── run.log                 # лог выполнения программы
└── requirements.txt
```

Разделение на модули: `config_loader` (конфигурация) → `wolfram_client` (сетевые
запросы) → `response_processor` (обработка ответов) → `storage` (сохранение).
`main.py` только оркестрирует вызовы этих модулей и не содержит бизнес-логики.

## Установка и запуск

1. Установите зависимости:
   ```
   pip install -r requirements.txt
   ```
2. Получите свой AppID на https://developer.wolframalpha.com/portal/myapps/
   и укажите его в `config/config.json` (за основу возьмите `config.example.json`).
3. Запустите программу:
   ```
   python main.py
   ```
4. Результаты появятся в:
   - `results/raw/<id>.json` — полный ответ API по каждому запросу;
   - `results/extracted/<id>.json` — извлечённые интерпретация и основной результат;
   - `results/extracted/summary.txt` — сводный человекочитаемый отчёт по всем 15 запросам;
   - `results/extracted/summary.json` — сводный JSON;
   - `logs/run.log` — лог выполнения (сетевые ошибки, повторные попытки и т.д.).

## Обработка ошибок и логирование

- `wolfram_client.py` перехватывает сетевые исключения (`requests.exceptions.RequestException`)
  и делает до `max_retries` повторных попыток с нарастающей задержкой
  (`retry_backoff_seconds * номер_попытки`).
- Если Wolfram|Alpha возвращает `error: true` в теле ответа — выбрасывается
  `WolframAlphaError` с деталями, запрос помечается как `error` в сводном отчёте,
  но выполнение программы для остальных запросов продолжается.
- Все события (старт запроса, успех, предупреждения, ошибки, итог) пишутся
  через `logging` одновременно в `logs/run.log` и в консоль.

## Список выполненных 15 запросов

| № | Категория | Запрос |
|---|-----------|--------|
| 1 | Математический расчёт | `integrate x^2 sin^3 x dx` |
| 2 | Фактологический запрос | `population of Russia 2024` |
| 3 | Химический расчёт | `molar mass of H2SO4` |
| 4 | Физический расчёт | `kinetic energy of 5kg object at 10m/s` |
| 5 | Географический запрос | `distance between Moscow and Saint Petersburg` |
| 6 | Финансовый запрос | `100 USD to RUB` |
| 7 | Временной запрос | `current time in Kazan` |
| 8 | Астрономический запрос | `distance to Mars` |
| 9 | Медицинский запрос | `body mass index 180cm 75kg` |
| 10 | Лингвистический запрос | `translate hello to Russian` |
| 11 | Доп. — математика (производная) | `derivative of x^3 + 2x` |
| 12 | Доп. — физическая константа | `speed of light` |
| 13 | Доп. — экономика (ВВП) | `GDP of Russia` |
| 14 | Доп. — физхимия | `boiling point of water at 2 atm` |
| 15 | Доп. — временной интервал | `days until January 1 2027` |

## Пример вывода программы (реальный запуск, 19.09.2026)

```
2026-09-19 18:17:32 | INFO | wolfram_lab | === Запуск программы: выполнение 15 запросов к Wolfram|Alpha ===
2026-09-19 18:17:32 | INFO | wolfram_lab | Обработка запроса 01_math_integral (Математический расчёт): 'integrate x^2 sin^3 x dx'
2026-09-19 18:17:32 | INFO | wolfram_lab | Запрос 'integrate x^2 sin^3 x dx' выполнен успешно
...
2026-09-19 18:17:32 | INFO | wolfram_lab | === Завершено: 15 успешно, 0 с ошибками, время 18.4 сек ===

Готово. Успешно: 15/15. Результаты в results/extracted/summary.txt и summary.json
```

Полный лог реального запуска — см. `logs/run.log`, извлечённые ответы — `results/extracted/summary.txt`.

## Автор

Аминов Ильдар Ильнурович, гр. 09-301, КФУ ИФМиИТ КАДиТП
