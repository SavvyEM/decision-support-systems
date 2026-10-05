"""
Разбор архива исторических метеоданных (Погода.zip, формат ВНИИГМИ-МЦД /
meteo.ru) и расчёт климатических норм по сезонам для трёх городов:
Казань (ст. 27595), Москва, ВДНХ (ст. 27612), Санкт-Петербург (ст. 26063).

Формат строки wr316844.txt: Индекс;Год;Месяц;День;СредняяТемпература;Осадки
Файл в кодировке cp1251.
"""
import csv
import statistics
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List

STATIONS = {
    "27595": "Казань",
    "27612": "Москва",
    "26063": "Санкт-Петербург",
}

SEASONS = {
    12: "зима", 1: "зима", 2: "зима",
    3: "весна", 4: "весна", 5: "весна",
    6: "лето", 7: "лето", 8: "лето",
    9: "осень", 10: "осень", 11: "осень",
}

SEASON_ORDER = ["зима", "весна", "лето", "осень"]


@dataclass
class DayRecord:
    station: str
    year: int
    month: int
    day: int
    temp: float
    precip: float


def parse_wr_file(path: str) -> List[DayRecord]:
    records = []
    with open(path, "r", encoding="cp1251") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = [p.strip() for p in line.split(";")]
            if len(parts) < 6:
                continue
            station, year, month, day, temp, precip = parts[:6]
            if station not in STATIONS:
                continue
            try:
                records.append(DayRecord(
                    station=station,
                    year=int(year),
                    month=int(month),
                    day=int(day),
                    temp=float(temp.replace(",", ".")),
                    precip=float(precip.replace(",", ".")),
                ))
            except ValueError:
                continue
    return records


def climate_norms(records: List[DayRecord], last_n_years: int = 30) -> Dict:
    """
    Возвращает климатические нормы по станциям и сезонам:
    {station_name: {season: {"temp_mean": .., "temp_std": .., "precip_mean_day": ..,
                              "n_years": .., "period": (y0, y1)}}}
    Норма рассчитывается за последние last_n_years лет записи (стандартная практика
    ВМО — климатическая норма за 30-летний период), если данных меньше — используется
    весь доступный период.
    """
    by_station = defaultdict(list)
    for r in records:
        by_station[r.station].append(r)

    result = {}
    for station, recs in by_station.items():
        max_year = max(r.year for r in recs)
        min_allowed_year = max_year - last_n_years + 1
        recent = [r for r in recs if r.year >= min_allowed_year]
        used_years = sorted(set(r.year for r in recent))

        by_season = defaultdict(list)
        precip_by_season = defaultdict(list)
        for r in recent:
            season = SEASONS[r.month]
            by_season[season].append(r.temp)
            precip_by_season[season].append(r.precip)

        station_name = STATIONS[station]
        result[station_name] = {}
        for season in SEASON_ORDER:
            temps = by_season[season]
            precs = precip_by_season[season]
            if not temps:
                continue
            result[station_name][season] = {
                "temp_mean": round(statistics.mean(temps), 2),
                "temp_std": round(statistics.pstdev(temps), 2) if len(temps) > 1 else 0.0,
                "temp_min": round(min(temps), 2),
                "temp_max": round(max(temps), 2),
                "precip_mean_day": round(statistics.mean(precs), 2),
                "wet_day_share": round(sum(1 for p in precs if p >= 0.1) / len(precs), 3),
                "n_days": len(temps),
                "n_years": len(used_years),
                "period": (min(used_years), max(used_years)),
            }
    return result


def yearly_season_means(records: List[DayRecord]) -> Dict:
    """Для графика тренда: среднегодовая температура по станции/сезону/году."""
    by_station = defaultdict(list)
    for r in records:
        by_station[r.station].append(r)

    out = {}
    for station, recs in by_station.items():
        station_name = STATIONS[station]
        by_year_season = defaultdict(list)
        for r in recs:
            season = SEASONS[r.month]
            # декабрь относим к зиме СЛЕДУЮЩЕГО года (стандартная метеорологическая зима)
            y = r.year + 1 if r.month == 12 else r.year
            by_year_season[(y, season)].append(r.temp)
        series = defaultdict(dict)
        for (y, season), temps in by_year_season.items():
            series[season][y] = round(statistics.mean(temps), 2)
        out[station_name] = series
    return out


if __name__ == "__main__":
    import json
    recs = parse_wr_file("/home/claude/lab3_fuzzy/data/wr316844.txt")
    print(f"Всего записей: {len(recs)}")
    years = sorted(set(r.year for r in recs))
    print(f"Диапазон лет: {years[0]}-{years[-1]}")
    norms = climate_norms(recs)
    print(json.dumps(norms, ensure_ascii=False, indent=2))
