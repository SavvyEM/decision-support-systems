"""
Модуль сохранения результатов.
Сохраняет полные ("сырые") ответы API и извлечённые данные
в отдельные файлы, как того требует задание.
"""
import json
import os


def save_raw_response(raw_dir: str, query_id: str, data: dict) -> str:
    """Сохраняет полный JSON-ответ API в results/raw/<query_id>.json"""
    os.makedirs(raw_dir, exist_ok=True)
    path = os.path.join(raw_dir, f"{query_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return path


def save_extracted_json(extracted_dir: str, query_id: str, extracted: dict) -> str:
    """Сохраняет извлечённые ключевые данные одного запроса в JSON."""
    os.makedirs(extracted_dir, exist_ok=True)
    path = os.path.join(extracted_dir, f"{query_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(extracted, f, ensure_ascii=False, indent=2)
    return path


def append_summary_text(extracted_dir: str, text_block: str) -> str:
    """Дописывает текстовый блок в общий файл summary.txt со всеми результатами."""
    os.makedirs(extracted_dir, exist_ok=True)
    path = os.path.join(extracted_dir, "summary.txt")
    with open(path, "a", encoding="utf-8") as f:
        f.write(text_block)
        f.write("\n")
    return path


def write_summary_json(extracted_dir: str, all_results: list) -> str:
    """Записывает сводный JSON со всеми 15 результатами."""
    os.makedirs(extracted_dir, exist_ok=True)
    path = os.path.join(extracted_dir, "summary.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    return path
