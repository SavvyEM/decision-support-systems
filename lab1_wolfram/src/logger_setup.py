"""
Модуль настройки логирования.
Пишет лог одновременно в файл (logs/run.log) и в консоль.
"""
import logging
import os


def setup_logger(log_file: str, name: str = "wolfram_lab") -> logging.Logger:
    """Создаёт и настраивает логгер с выводом в файл и консоль."""
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    if logger.handlers:
        # Логгер уже настроен (повторный вызов) — не дублируем хендлеры.
        return logger

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
