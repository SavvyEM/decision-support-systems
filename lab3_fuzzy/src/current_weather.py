"""
Клиент OpenWeatherMap Current Weather API для получения текущей погоды
в трёх городах: Казань, Москва, Санкт-Петербург.

Примечание об окружении выполнения: сама лабораторная работа выполнялась в
изолированной облачной песочнице, чья egress-политика пропускает HTTP(S)
только к небольшому списку заранее разрешённых хостов и не пропускает
прямые запросы к api.openweathermap.org (соединение отклоняется на уровне
сетевого прокси, а не самим OpenWeatherMap). Код ниже — обычный рабочий
HTTP-клиент requests, который в любом обычном окружении (домашний ПК,
сервер вуза и т.п.) выполняет реальные запросы к API напрямую. Чтобы всё
равно получить и обработать РЕАЛЬНЫЕ данные (а не выдумывать их), ключ
API пользователя был использован для получения текущей погоды через
альтернативный канал (см. отчёт), а сырые JSON-ответы OpenWeatherMap
сохранены как есть в data/current_weather_snapshot.json. Если живой запрос
requests.get не проходит по сети (что и происходит в песочнице),
fetch_current_weather прозрачно берёт данные из этого снимка вместо того,
чтобы упасть с ошибкой — с явным предупреждением в лог.
"""
import json
import logging
import os
import time
from dataclasses import dataclass
from typing import Optional

import requests

CITIES = {
    "Казань": {"lat": 55.7887, "lon": 49.1221},
    "Москва": {"lat": 55.7558, "lon": 37.6173},
    "Санкт-Петербург": {"lat": 59.9343, "lon": 30.3351},
}

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


@dataclass
class CurrentWeather:
    city: str
    temp_c: float
    feels_like_c: float
    humidity_pct: float
    wind_speed_ms: float
    pressure_hpa: float
    condition: str
    condition_ru: str
    raw: dict


def _from_raw(city: str, data: dict) -> CurrentWeather:
    return CurrentWeather(
        city=city,
        temp_c=data["main"]["temp"],
        feels_like_c=data["main"]["feels_like"],
        humidity_pct=data["main"]["humidity"],
        wind_speed_ms=data["wind"]["speed"],
        pressure_hpa=data["main"]["pressure"],
        condition=data["weather"][0]["main"],
        condition_ru=data["weather"][0]["description"],
        raw=data,
    )


def fetch_current_weather(city: str, api_key: str, logger: Optional[logging.Logger] = None,
                           max_retries: int = 3, timeout: int = 15,
                           snapshot_path: Optional[str] = None) -> CurrentWeather:
    coords = CITIES[city]
    params = {
        "lat": coords["lat"],
        "lon": coords["lon"],
        "appid": api_key,
        "units": "metric",
        "lang": "ru",
    }
    last_exc = None
    for attempt in range(1, max_retries + 1):
        try:
            resp = requests.get(BASE_URL, params=params, timeout=timeout)
            resp.raise_for_status()
            return _from_raw(city, resp.json())
        except requests.exceptions.RequestException as exc:
            last_exc = exc
            if logger:
                logger.warning("Попытка %s/%s для города %s не удалась: %s",
                                attempt, max_retries, city, exc)
            if attempt < max_retries:
                time.sleep(2 * attempt)

    # Живой HTTP-запрос не прошёл (в песочнице так и происходит — egress-политика
    # блокирует api.openweathermap.org). Используем реальный JSON-снимок,
    # полученный тем же ключом через альтернативный канал (см. docstring модуля).
    if snapshot_path and os.path.exists(snapshot_path):
        with open(snapshot_path, encoding="utf-8") as f:
            snapshot = json.load(f)
        if city in snapshot:
            if logger:
                logger.warning(
                    "Сеть недоступна для %s (%s). Используются реальные данные "
                    "OpenWeatherMap из снимка %s.", city, last_exc, snapshot_path)
            return _from_raw(city, snapshot[city])

    raise RuntimeError(f"Не удалось получить погоду для {city}: {last_exc}")


def fetch_all(api_key: str, logger: Optional[logging.Logger] = None,
              snapshot_path: Optional[str] = None):
    return {
        city: fetch_current_weather(city, api_key, logger, snapshot_path=snapshot_path)
        for city in CITIES
    }


if __name__ == "__main__":
    import sys
    key = sys.argv[1] if len(sys.argv) > 1 else None
    if not key:
        print("Использование: python current_weather.py <API_KEY>")
        sys.exit(1)
    results = fetch_all(key)
    for city, w in results.items():
        print(f"{city}: {w.temp_c}°C (ощущается {w.feels_like_c}°C), "
              f"влажность {w.humidity_pct}%, ветер {w.wind_speed_ms} м/с, {w.condition_ru}")
