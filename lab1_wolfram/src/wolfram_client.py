"""
Модуль клиента Wolfram|Alpha API.
Отвечает за HTTP-запросы к API, повторные попытки при сбоях сети
и обработку ошибок API.
"""
import logging
import time
from typing import Optional

import requests

from src.config_loader import WolframConfig


class WolframAlphaError(Exception):
    """Базовое исключение для ошибок работы с Wolfram Alpha API."""


class WolframAlphaClient:
    """Простой клиент для Wolfram|Alpha Full Results API (v2/query)."""

    def __init__(self, config: WolframConfig, logger: logging.Logger):
        self.config = config
        self.logger = logger
        self.session = requests.Session()

    def query(self, input_text: str) -> dict:
        """
        Выполняет запрос к Wolfram|Alpha и возвращает разобранный JSON-ответ.
        При сетевых ошибках делает несколько повторных попыток (retry) с задержкой.
        """
        params = {
            "input": input_text,
            "appid": self.config.app_id,
            "output": self.config.output,
            "format": self.config.format,
        }

        last_error: Optional[Exception] = None

        for attempt in range(1, self.config.max_retries + 1):
            try:
                self.logger.debug(
                    "Попытка %s/%s: запрос '%s'", attempt, self.config.max_retries, input_text
                )
                response = self.session.get(
                    self.config.base_url,
                    params=params,
                    timeout=self.config.timeout_seconds,
                )
                response.raise_for_status()
                data = response.json()

                qr = data.get("queryresult", {})
                if qr.get("error"):
                    # Wolfram Alpha вернул структурированную ошибку API
                    raise WolframAlphaError(
                        f"API вернул ошибку для запроса '{input_text}': {qr}"
                    )
                if not qr.get("success", False):
                    self.logger.warning(
                        "Wolfram Alpha не смог интерпретировать запрос '%s' "
                        "(success=false, возможно нужны уточнения)",
                        input_text,
                    )

                self.logger.info("Запрос '%s' выполнен успешно", input_text)
                return data

            except requests.exceptions.RequestException as exc:
                last_error = exc
                self.logger.warning(
                    "Сетевая ошибка при запросе '%s' (попытка %s/%s): %s",
                    input_text, attempt, self.config.max_retries, exc,
                )
                if attempt < self.config.max_retries:
                    time.sleep(self.config.retry_backoff_seconds * attempt)

        self.logger.error("Не удалось выполнить запрос '%s' после %s попыток",
                           input_text, self.config.max_retries)
        raise WolframAlphaError(
            f"Не удалось выполнить запрос '{input_text}' после "
            f"{self.config.max_retries} попыток: {last_error}"
        )
