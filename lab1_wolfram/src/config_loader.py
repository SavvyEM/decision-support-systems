"""
Модуль конфигурации.
Отвечает за чтение config/config.json и config/queries.json.
API-ключ (AppID) хранится в конфигурационном файле, а не в коде.
"""
import json
import os
from dataclasses import dataclass
from typing import List, Dict


@dataclass
class WolframConfig:
    app_id: str
    base_url: str
    output: str
    format: str
    timeout_seconds: int
    max_retries: int
    retry_backoff_seconds: int


@dataclass
class Paths:
    raw_dir: str
    extracted_dir: str
    log_file: str


def load_config(config_path: str = "config\config.json") -> tuple[WolframConfig, Paths]:
    """Читает конфигурационный файл и возвращает настройки клиента и путей."""
    if not os.path.exists(config_path):
        raise FileNotFoundError(
            f"Конфигурационный файл не найден: {config_path}. "
            f"Скопируйте config/config.example.json в config/config.json и укажите свой AppID."
        )

    with open(config_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    wa = raw["wolfram_alpha"]
    wolfram_cfg = WolframConfig(
        app_id=wa["app_id"],
        base_url=wa["base_url"],
        output=wa.get("output", "json"),
        format=wa.get("format", "plaintext"),
        timeout_seconds=wa.get("timeout_seconds", 20),
        max_retries=wa.get("max_retries", 3),
        retry_backoff_seconds=wa.get("retry_backoff_seconds", 2),
    )

    if not wolfram_cfg.app_id or wolfram_cfg.app_id == "YOUR-APP-ID-HERE":
        raise ValueError("Не указан AppID Wolfram Alpha в config/config.json")

    p = raw["paths"]
    paths = Paths(
        raw_dir=p["raw_dir"],
        extracted_dir=p["extracted_dir"],
        log_file=p["log_file"],
    )

    return wolfram_cfg, paths


def load_queries(queries_path: str = "config/queries.json") -> List[Dict]:
    """Читает список из 15 запросов (10 обязательных + 5 собственных)."""
    with open(queries_path, "r", encoding="utf-8") as f:
        return json.load(f)
