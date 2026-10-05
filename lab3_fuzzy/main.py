
"""
Лабораторная работа 3: экспертная система на основе нечёткой логики
для анализа погодных условий городов России (Казань, Москва, Санкт-Петербург).

Точка входа. Выполняет весь конвейер:
  1. Разбор архива исторических метеоданных -> климатические нормы по сезонам.
  2. Получение текущей погоды через OpenWeatherMap API.
  3. Нечёткий вывод (Мамдани, scikit-fuzzy): сравнение текущих показателей
     с сезонными нормами, оценка комфортности и аномальности.
  4. Формирование рекомендаций.
  5. Визуализация (функции принадлежности, сезонные профили, тренды).
  6. Сохранение всех результатов в results/.
"""
import json
import logging
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

from src.historical_data import parse_wr_file, climate_norms, yearly_season_means, SEASONS
from src.current_weather import fetch_all
from src.fuzzy_system import build_system, evaluate, build_recommendation
from src.visualize import (
    plot_membership_functions, plot_seasonal_profiles, plot_trends, plot_current_vs_norm,
)

BASE_DIR = os.path.dirname(__file__)
RESULTS_DIR = os.path.join(BASE_DIR, "results")


def setup_logger():
    os.makedirs(os.path.join(BASE_DIR, "logs"), exist_ok=True)
    logger = logging.getLogger("fuzzy_weather")
    logger.setLevel(logging.DEBUG)
    if logger.handlers:
        return logger
    fmt = logging.Formatter("%(asctime)s | %(levelname)-8s | %(message)s", "%Y-%m-%d %H:%M:%S")
    fh = logging.FileHandler(os.path.join(BASE_DIR, "logs", "run.log"), encoding="utf-8")
    fh.setFormatter(fmt)
    ch = logging.StreamHandler()
    ch.setFormatter(fmt)
    logger.addHandler(fh)
    logger.addHandler(ch)
    return logger


def current_season(month: int) -> str:
    return SEASONS[month]


def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    logger = setup_logger()
    logger.info("=== Запуск экспертной системы нечёткого вывода (погода) ===")

    with open(os.path.join(BASE_DIR, "config.json"), encoding="utf-8") as f:
        config = json.load(f)
    api_key = config["openweathermap"]["api_key"]
    archive_path = os.path.join(BASE_DIR, config["data"]["archive_file"])
    norm_years = config["data"]["climate_norm_years"]

    # 1. Исторические данные -> климатические нормы
    logger.info("Разбор архива исторических данных: %s", archive_path)
    records = parse_wr_file(archive_path)
    logger.info("Прочитано %s записей за %s-%s гг.",
                len(records), min(r.year for r in records), max(r.year for r in records))
    norms = climate_norms(records, last_n_years=norm_years)
    yearly = yearly_season_means(records)
    with open(os.path.join(RESULTS_DIR, "climate_norms.json"), "w", encoding="utf-8") as f:
        json.dump(norms, f, ensure_ascii=False, indent=2)
    logger.info("Климатические нормы рассчитаны и сохранены в results/climate_norms.json")

    # 2. Текущая погода
    logger.info("Запрос текущей погоды через OpenWeatherMap API...")
    snapshot_path = os.path.join(BASE_DIR, "data", "current_weather_snapshot.json")
    current = fetch_all(api_key, logger, snapshot_path=snapshot_path)
    current_raw = {
        city: {
            "temp": w.temp_c, "feels_like": w.feels_like_c, "humidity": w.humidity_pct,
            "wind": w.wind_speed_ms, "pressure": w.pressure_hpa,
            "condition": w.condition, "condition_ru": w.condition_ru,
        }
        for city, w in current.items()
    }
    with open(os.path.join(RESULTS_DIR, "current_weather.json"), "w", encoding="utf-8") as f:
        json.dump(current_raw, f, ensure_ascii=False, indent=2)
    logger.info("Текущая погода получена и сохранена в results/current_weather.json")

    # 3-4. Нечёткий вывод + рекомендации
    season = current_season(datetime.now().month)
    logger.info("Текущий сезон: %s", season)
    system, _ = build_system()

    analysis = {}
    for city, w in current.items():
        norm = norms.get(city, {}).get(season)
        temp_anomaly = w.temp_c - norm["temp_mean"] if norm else 0.0
        fis_out = evaluate(system, temp_anomaly, w.humidity_pct, w.wind_speed_ms)
        recommendation = build_recommendation(
            city, w.temp_c, temp_anomaly, w.condition_ru,
            fis_out["comfort_level"], fis_out["anomaly_alert"],
        )
        analysis[city] = {
            "current_temp": w.temp_c,
            "season": season,
            "seasonal_norm_mean": norm["temp_mean"] if norm else None,
            "seasonal_norm_period": norm["period"] if norm else None,
            "temp_anomaly": round(temp_anomaly, 2),
            "humidity": w.humidity_pct,
            "wind_speed": w.wind_speed_ms,
            "comfort_level": fis_out["comfort_level"],
            "anomaly_alert": fis_out["anomaly_alert"],
            "condition_ru": w.condition_ru,
            "recommendation": recommendation,
        }
        logger.info("%s: temp=%.1f norm=%.1f anomaly=%+.1f comfort=%.1f alert=%.1f",
                     city, w.temp_c, norm["temp_mean"] if norm else float("nan"),
                     temp_anomaly, fis_out["comfort_level"], fis_out["anomaly_alert"])

    with open(os.path.join(RESULTS_DIR, "analysis.json"), "w", encoding="utf-8") as f:
        json.dump(analysis, f, ensure_ascii=False, indent=2)

    # 5. Визуализация
    logger.info("Построение графиков...")
    plot_membership_functions(os.path.join(RESULTS_DIR, "membership_functions.png"))
    plot_seasonal_profiles(norms, os.path.join(RESULTS_DIR, "seasonal_profiles.png"))
    plot_trends(yearly, os.path.join(RESULTS_DIR, "trend_winter.png"), season="зима")
    plot_trends(yearly, os.path.join(RESULTS_DIR, "trend_summer.png"), season="лето")
    plot_current_vs_norm(
        {c: {"temp": a["current_temp"]} for c, a in analysis.items()},
        norms, season, os.path.join(RESULTS_DIR, "current_vs_norm.png"),
    )
    logger.info("Графики сохранены в results/*.png")

    # Текстовая сводка
    with open(os.path.join(RESULTS_DIR, "summary.txt"), "w", encoding="utf-8") as f:
        for city, a in analysis.items():
            f.write(f"=== {city} ===\n")
            f.write(f"Текущая температура: {a['current_temp']}°C, влажность {a['humidity']}%, "
                    f"ветер {a['wind_speed']} м/с, явление: {a['condition_ru']}\n")
            f.write(f"Сезонная норма ({a['season']}, {a['seasonal_norm_period']}): "
                    f"{a['seasonal_norm_mean']}°C\n")
            f.write(f"Отклонение от нормы: {a['temp_anomaly']:+.1f}°C\n")
            f.write(f"Уровень комфортности (нечёткий вывод): {a['comfort_level']}/100\n")
            f.write(f"Уровень аномальности (нечёткий вывод): {a['anomaly_alert']}/100\n")
            f.write(f"Рекомендация: {a['recommendation']}\n\n")

    logger.info("=== Готово. Все результаты — в папке results/ ===")
    print("\nГотово. См. results/summary.txt, results/analysis.json и графики results/*.png")


if __name__ == "__main__":
    main()
