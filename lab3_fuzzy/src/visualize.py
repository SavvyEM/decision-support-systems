"""
Визуализация результатов: функции принадлежности, сезонные профили
и многолетние тренды температуры.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

try:
    import skfuzzy as fuzz
except ImportError:
    from src import mini_fuzzy as fuzz


def plot_membership_functions(out_path):
    fig, axes = plt.subplots(3, 1, figsize=(9, 10))

    x_t = np.arange(-15, 15.1, 0.1)
    axes[0].plot(x_t, fuzz.trimf(x_t, [-15, -15, -5]), label="сильно ниже нормы")
    axes[0].plot(x_t, fuzz.trimf(x_t, [-10, -5, 0]), label="ниже нормы")
    axes[0].plot(x_t, fuzz.trimf(x_t, [-3, 0, 3]), label="норма")
    axes[0].plot(x_t, fuzz.trimf(x_t, [0, 5, 10]), label="выше нормы")
    axes[0].plot(x_t, fuzz.trimf(x_t, [5, 15, 15]), label="сильно выше нормы")
    axes[0].set_title("Функции принадлежности: отклонение температуры от нормы, °C")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)

    x_h = np.arange(0, 101, 1)
    axes[1].plot(x_h, fuzz.trimf(x_h, [0, 0, 40]), label="сухо")
    axes[1].plot(x_h, fuzz.trimf(x_h, [30, 55, 80]), label="нормально")
    axes[1].plot(x_h, fuzz.trimf(x_h, [65, 100, 100]), label="влажно")
    axes[1].set_title("Функции принадлежности: влажность воздуха, %")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.3)

    x_w = np.arange(0, 30.1, 0.1)
    axes[2].plot(x_w, fuzz.trimf(x_w, [0, 0, 3]), label="штиль")
    axes[2].plot(x_w, fuzz.trimf(x_w, [2, 6, 10]), label="умеренный")
    axes[2].plot(x_w, fuzz.trimf(x_w, [8, 15, 20]), label="сильный")
    axes[2].plot(x_w, fuzz.trimf(x_w, [18, 30, 30]), label="штормовой")
    axes[2].set_title("Функции принадлежности: скорость ветра, м/с")
    axes[2].legend(fontsize=8)
    axes[2].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)


def plot_seasonal_profiles(norms, out_path):
    """norms: результат climate_norms() из historical_data.py"""
    seasons = ["зима", "весна", "лето", "осень"]
    cities = list(norms.keys())

    fig, ax = plt.subplots(figsize=(8, 5))
    width = 0.25
    x = np.arange(len(seasons))
    for i, city in enumerate(cities):
        means = [norms[city].get(s, {}).get("temp_mean", np.nan) for s in seasons]
        ax.bar(x + i * width, means, width, label=city)
    ax.set_xticks(x + width)
    ax.set_xticklabels(seasons)
    ax.set_ylabel("Средняя сезонная температура, °C")
    ax.set_title("Сезонные климатические нормы температуры (реальные исторические данные)")
    ax.legend()
    ax.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)


def plot_trends(yearly_series, out_path, season="зима"):
    """yearly_series: результат yearly_season_means() из historical_data.py"""
    fig, ax = plt.subplots(figsize=(9, 5))
    for city, series in yearly_series.items():
        data = series.get(season, {})
        if not data:
            continue
        years = sorted(data.keys())
        vals = [data[y] for y in years]
        ax.plot(years, vals, label=city, alpha=0.7, linewidth=1)
        if len(years) > 5:
            coeffs = np.polyfit(years, vals, 1)
            trend = np.poly1d(coeffs)
            ax.plot(years, trend(years), linestyle="--", linewidth=2,
                     label=f"{city} (тренд {coeffs[0]:+.3f}°C/год)")
    ax.set_title(f"Многолетний тренд средней температуры сезона «{season}»")
    ax.set_xlabel("Год")
    ax.set_ylabel("Средняя температура, °C")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)


def plot_current_vs_norm(current_data, norms, season, out_path):
    """current_data: {city: {"temp":.., "humidity":.., "wind":..}}"""
    cities = list(current_data.keys())
    fig, ax = plt.subplots(figsize=(7, 5))
    x = np.arange(len(cities))
    current_temps = [current_data[c]["temp"] for c in cities]
    norm_temps = [norms.get(c, {}).get(season, {}).get("temp_mean", np.nan) for c in cities]
    width = 0.35
    ax.bar(x - width / 2, norm_temps, width, label=f"Норма ({season})")
    ax.bar(x + width / 2, current_temps, width, label="Текущая температура")
    ax.set_xticks(x)
    ax.set_xticklabels(cities)
    ax.set_ylabel("Температура, °C")
    ax.set_title("Текущая температура vs. сезонная климатическая норма")
    ax.legend()
    ax.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
