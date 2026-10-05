#!/usr/bin/env python3
"""
Лабораторная работа: Интеграция экспертной системы Wolfram|Alpha через API.

Точка входа программы. Последовательно выполняет 15 запросов
(10 обязательных категорий + 5 собственных) к Wolfram|Alpha API,
обрабатывает ответы и сохраняет:
  - полные ("сырые") ответы API      -> results/raw/<id>.json
  - извлечённые ключевые данные       -> results/extracted/<id>.json
  - сводный человекочитаемый отчёт    -> results/extracted/summary.txt
  - сводный JSON со всеми результатами -> results/extracted/summary.json
  - лог выполнения                    -> logs/run.log

Запуск:
    python main.py
(предварительно укажите свой AppID в config/config.json,
 см. config/config.example.json)
"""
import sys
import time

from src.config_loader import load_config, load_queries
from src.logger_setup import setup_logger
from src.wolfram_client import WolframAlphaClient, WolframAlphaError
from src.response_processor import extract_key_data, format_extracted_as_text
from src.storage import (
    save_raw_response,
    save_extracted_json,
    append_summary_text,
    write_summary_json,
)


def main() -> int:
    try:
        wolfram_cfg, paths = load_config()
    except (FileNotFoundError, ValueError, KeyError) as exc:
        print(f"Ошибка конфигурации: {exc}", file=sys.stderr)
        return 1

    logger = setup_logger(paths.log_file)
    logger.info("=== Запуск программы: выполнение 15 запросов к Wolfram|Alpha ===")

    queries = load_queries()
    client = WolframAlphaClient(wolfram_cfg, logger)

    # Обнуляем сводный текстовый файл перед новым запуском
    open(f"{paths.extracted_dir}/summary.txt", "w", encoding="utf-8").close()

    all_results = []
    success_count = 0
    error_count = 0
    started_at = time.time()

    for item in queries:
        query_id = item["id"]
        category = item["category"]
        query_text = item["query"]

        logger.info("Обработка запроса %s (%s): '%s'", query_id, category, query_text)

        try:
            raw = client.query(query_text)
        except WolframAlphaError as exc:
            logger.error("Запрос %s завершился ошибкой: %s", query_id, exc)
            error_count += 1
            all_results.append({
                "id": query_id,
                "category": category,
                "query": query_text,
                "status": "error",
                "error": str(exc),
            })
            continue

        raw_path = save_raw_response(paths.raw_dir, query_id, raw)
        extracted = extract_key_data(raw)
        extracted_path = save_extracted_json(paths.extracted_dir, query_id, extracted)

        text_block = format_extracted_as_text(query_id, category, query_text, extracted)
        append_summary_text(paths.extracted_dir, text_block)

        all_results.append({
            "id": query_id,
            "category": category,
            "query": query_text,
            "status": "ok",
            "input_interpretation": extracted["input_interpretation"],
            "primary_result": extracted["primary_result"],
            "raw_file": raw_path,
            "extracted_file": extracted_path,
        })
        success_count += 1

    write_summary_json(paths.extracted_dir, all_results)

    elapsed = time.time() - started_at
    logger.info(
        "=== Завершено: %s успешно, %s с ошибками, время %.1f сек ===",
        success_count, error_count, elapsed,
    )

    print(f"\nГотово. Успешно: {success_count}/{len(queries)}. "
          f"Результаты в {paths.extracted_dir}/summary.txt и summary.json")
    return 0 if error_count == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
