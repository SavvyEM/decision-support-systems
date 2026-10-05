"""
Экспертная система нечёткого вывода (алгоритм Мамдани, scikit-fuzzy)
для анализа погодных условий Казани, Москвы и Санкт-Петербурга.

Входные лингвистические переменные (антецеденты):
  - temp_anomaly  — отклонение текущей температуры от сезонной климатической
                     нормы города (норма рассчитана по реальному архиву
                     метеоданных 1881-... гг., см. src/historical_data.py)
  - humidity      — относительная влажность воздуха, %
  - wind_speed    — скорость ветра, м/с

Выходные переменные (консеквенты):
  - comfort_level — уровень комфортности погоды, 0-100
  - anomaly_alert — степень погодной аномальности, 0-100
"""
import numpy as np

try:
    import skfuzzy as fuzz
    from skfuzzy import control as ctrl
except ImportError:
    # scikit-fuzzy недоступна для установки в песочнице (egress-политика
    # блокирует PyPI) -> используем собственную реализацию алгоритма Мамдани
    # с идентичным интерфейсом (см. docstring в src/mini_fuzzy.py).
    from src import mini_fuzzy as fuzz
    from src.mini_fuzzy import control as ctrl


def build_system():
    temp_anomaly = ctrl.Antecedent(np.arange(-15, 15.1, 0.1), "temp_anomaly")
    humidity = ctrl.Antecedent(np.arange(0, 101, 1), "humidity")
    wind_speed = ctrl.Antecedent(np.arange(0, 30.1, 0.1), "wind_speed")

    comfort_level = ctrl.Consequent(np.arange(0, 101, 1), "comfort_level")
    anomaly_alert = ctrl.Consequent(np.arange(0, 101, 1), "anomaly_alert")

    # --- функции принадлежности ---
    temp_anomaly["сильно_ниже_нормы"] = fuzz.trimf(temp_anomaly.universe, [-15, -15, -5])
    temp_anomaly["ниже_нормы"]        = fuzz.trimf(temp_anomaly.universe, [-10, -5, 0])
    temp_anomaly["норма"]             = fuzz.trimf(temp_anomaly.universe, [-3, 0, 3])
    temp_anomaly["выше_нормы"]        = fuzz.trimf(temp_anomaly.universe, [0, 5, 10])
    temp_anomaly["сильно_выше_нормы"] = fuzz.trimf(temp_anomaly.universe, [5, 15, 15])

    humidity["сухо"]      = fuzz.trimf(humidity.universe, [0, 0, 40])
    humidity["нормально"] = fuzz.trimf(humidity.universe, [30, 55, 80])
    humidity["влажно"]    = fuzz.trimf(humidity.universe, [65, 100, 100])

    wind_speed["штиль"]     = fuzz.trimf(wind_speed.universe, [0, 0, 3])
    wind_speed["умеренный"] = fuzz.trimf(wind_speed.universe, [2, 6, 10])
    wind_speed["сильный"]   = fuzz.trimf(wind_speed.universe, [8, 15, 20])
    wind_speed["штормовой"] = fuzz.trimf(wind_speed.universe, [18, 30, 30])

    comfort_level["низкий"]  = fuzz.trimf(comfort_level.universe, [0, 0, 40])
    comfort_level["средний"] = fuzz.trimf(comfort_level.universe, [30, 50, 70])
    comfort_level["высокий"] = fuzz.trimf(comfort_level.universe, [60, 100, 100])

    anomaly_alert["норма"]     = fuzz.trimf(anomaly_alert.universe, [0, 0, 35])
    anomaly_alert["умеренная"] = fuzz.trimf(anomaly_alert.universe, [25, 50, 75])
    anomaly_alert["сильная"]   = fuzz.trimf(anomaly_alert.universe, [65, 100, 100])

    # --- правила нечёткого вывода ---
    rules = [
        ctrl.Rule(temp_anomaly["норма"] & humidity["нормально"] & wind_speed["штиль"],
                   [comfort_level["высокий"], anomaly_alert["норма"]]),
        ctrl.Rule(temp_anomaly["норма"] & wind_speed["умеренный"],
                   [comfort_level["средний"], anomaly_alert["норма"]]),
        ctrl.Rule(temp_anomaly["сильно_ниже_нормы"],
                   [comfort_level["низкий"], anomaly_alert["сильная"]]),
        ctrl.Rule(temp_anomaly["сильно_выше_нормы"],
                   [comfort_level["низкий"], anomaly_alert["сильная"]]),
        ctrl.Rule(temp_anomaly["ниже_нормы"] | temp_anomaly["выше_нормы"],
                   anomaly_alert["умеренная"]),
        ctrl.Rule(wind_speed["штормовой"],
                   [comfort_level["низкий"], anomaly_alert["сильная"]]),
        ctrl.Rule(wind_speed["сильный"], comfort_level["низкий"]),
        ctrl.Rule(humidity["влажно"] & temp_anomaly["выше_нормы"], comfort_level["низкий"]),
        ctrl.Rule(humidity["сухо"] & temp_anomaly["норма"], comfort_level["средний"]),
        ctrl.Rule(temp_anomaly["норма"] & humidity["нормально"] & wind_speed["умеренный"],
                   comfort_level["высокий"]),
    ]

    system = ctrl.ControlSystem(rules)
    return system, (temp_anomaly, humidity, wind_speed, comfort_level, anomaly_alert)


def evaluate(system, temp_anomaly_val, humidity_val, wind_speed_val):
    sim = ctrl.ControlSystemSimulation(system)
    sim.input["temp_anomaly"] = float(np.clip(temp_anomaly_val, -15, 15))
    sim.input["humidity"] = float(np.clip(humidity_val, 0, 100))
    sim.input["wind_speed"] = float(np.clip(wind_speed_val, 0, 30))
    sim.compute()
    return {
        "comfort_level": round(sim.output["comfort_level"], 1),
        "anomaly_alert": round(sim.output["anomaly_alert"], 1),
    }


def build_recommendation(city, temp, temp_anomaly_val, condition_ru, comfort, anomaly):
    parts = []
    if anomaly >= 65:
        parts.append(f"Зафиксирована сильная погодная аномалия в г. {city}: "
                      f"текущая температура {temp:.1f}°C отклоняется от сезонной нормы "
                      f"на {temp_anomaly_val:+.1f}°C.")
    elif anomaly >= 25:
        parts.append(f"Умеренное отклонение погоды от сезонной нормы в г. {city} "
                      f"({temp_anomaly_val:+.1f}°C).")
    else:
        parts.append(f"Погода в г. {city} соответствует климатической норме для текущего сезона.")

    if comfort >= 60:
        parts.append("Условия комфортны для прогулок и активного отдыха на улице.")
    elif comfort >= 30:
        parts.append("Условия удовлетворительные, рекомендуется одеться по погоде.")
    else:
        parts.append("Условия дискомфортные — рекомендуется минимизировать время на улице "
                      "и одеться значительно теплее/легче обычного.")

    parts.append(f"Текущие погодные явления: {condition_ru}.")
    return " ".join(parts)
