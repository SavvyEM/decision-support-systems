"""
Мини-реализация алгоритма нечёткого вывода Мамдани (совместимая по интерфейсу
с библиотекой scikit-fuzzy: fuzz.trimf, control.Antecedent/Consequent/Rule/
ControlSystem/ControlSystemSimulation).

Зачем этот модуль:
    В песочнице (изолированное облачное окружение), где выполняется эта работа,
    сетевой доступ ограничен корпоративной политикой egress и не позволяет
    установить пакет scikit-fuzzy через pip (PyPI недоступен для новых
    пакетов). Чтобы не подменять реальные данные и не нарушать требование
    задания «реализовать нечёткий вывод по алгоритму Мамдани», ниже с нуля
    реализованы все пять этапов алгоритма Мамдани (см. методичку, раздел
    «Алгоритм Мамдани»):
        1. Фаззификация    — интерполяция значения по треугольной функции
                              принадлежности (trimf).
        2. Агрегирование   — операции И (min) / ИЛИ (max) над термами
                              антецедентов (см. _Combo.degree).
        3. Активация       — усечение (min) функции принадлежности терма
                              консеквента на уровне силы срабатывания правила.
        4. Аккумуляция     — объединение (max) активированных термов всех
                              правил, относящихся к одной выходной переменной.
        5. Дефаззификация  — метод центра тяжести (центроид) итогового
                              агрегированного нечёткого множества.

    src/fuzzy_system.py и src/visualize.py сначала пытаются импортировать
    настоящую scikit-fuzzy (import skfuzzy) и используют её, если она
    доступна в окружении (например, при проверке работы преподавателем на
    другой машине), и только при ImportError переключаются на этот модуль.
    Публичный интерфейс (trimf, control.Antecedent, control.Consequent,
    control.Rule, control.ControlSystem, control.ControlSystemSimulation)
    специально повторяет scikit-fuzzy, поэтому остальной код лаборатории
    не зависит от того, какая из двух реализаций используется.
"""
import types
import numpy as np


def trimf(x, abc):
    """Треугольная функция принадлежности (тот же алгоритм, что и в scikit-fuzzy).

    a, b, c — абсциссы левого края, вершины (мю=1) и правого края треугольника.
    Вырожденные случаи a==b или b==c дают функцию с плоской «полкой» на 1
    у соответствующего края универсума (стандартное поведение trimf).
    """
    x = np.asarray(x, dtype=float)
    a, b, c = [float(v) for v in abc]
    assert a <= b <= c, "Некорректные параметры треугольной функции: должно быть a <= b <= c"

    y = np.ones(len(x))
    if a != b:
        idx = x <= b
        y[idx] = (x[idx] - a) / (b - a)
    y[x < a] = 0.0
    if b != c:
        idx = x >= b
        y[idx] = np.fmin(y[idx], (c - x[idx]) / (c - b))
    y[x >= c] = 0.0 if b != c else y[x >= c]
    if b == c:
        y[x > c] = 0.0
    return y


class _Term:
    """Один лингвистический терм переменной (например, temp_anomaly['норма'])."""

    def __init__(self, parent, name, mf):
        self.parent = parent
        self.name = name
        self.mf = np.asarray(mf, dtype=float)

    def __and__(self, other):
        return _Combo("and", [self, other])

    def __or__(self, other):
        return _Combo("or", [self, other])

    def degree(self, inputs):
        x_val = inputs[self.parent.label]
        return float(np.interp(x_val, self.parent.universe, self.mf))


class _Combo:
    """Результат объединения термов через & (И, min) или | (ИЛИ, max)."""

    def __init__(self, op, items):
        self.op = op
        self.items = items

    def __and__(self, other):
        return _Combo("and", [self, other])

    def __or__(self, other):
        return _Combo("or", [self, other])

    def degree(self, inputs):
        vals = [it.degree(inputs) for it in self.items]
        return min(vals) if self.op == "and" else max(vals)


class Antecedent:
    """Входная лингвистическая переменная (например, температура, влажность)."""

    def __init__(self, universe, label):
        self.universe = np.asarray(universe, dtype=float)
        self.label = label
        self.terms = {}

    def __setitem__(self, name, mf):
        self.terms[name] = _Term(self, name, mf)

    def __getitem__(self, name):
        return self.terms[name]


class Consequent(Antecedent):
    """Выходная лингвистическая переменная (например, уровень комфортности)."""
    pass


class Rule:
    """Правило вида ЕСЛИ <антецедент> ТО <консеквент(ы)>."""

    def __init__(self, antecedent, consequent):
        self.antecedent = antecedent
        self.consequents = consequent if isinstance(consequent, (list, tuple)) else [consequent]

    def strength(self, inputs):
        return self.antecedent.degree(inputs)


class ControlSystem:
    def __init__(self, rules):
        self.rules = list(rules)


class ControlSystemSimulation:
    def __init__(self, control_system):
        self.system = control_system
        self.input = {}
        self.output = {}

    def compute(self):
        # Аккумуляция: для каждой выходной переменной собираем максимум
        # по всем активированным (усечённым по силе правила) термам.
        aggregated = {}   # label -> np.array той же длины, что universe
        variables = {}    # label -> объект Consequent

        for rule in self.system.rules:
            strength = rule.strength(self.input)
            if strength <= 0:
                continue
            for term in rule.consequents:
                var = term.parent
                clipped = np.fmin(term.mf, strength)  # Активация (min-импликация Мамдани)
                if var.label not in aggregated:
                    aggregated[var.label] = np.zeros_like(var.universe, dtype=float)
                    variables[var.label] = var
                aggregated[var.label] = np.fmax(aggregated[var.label], clipped)  # Аккумуляция

        for label, y in aggregated.items():
            var = variables[label]
            total = y.sum()
            if total <= 0:
                centroid = float(np.mean(var.universe))
            else:
                centroid = float(np.sum(var.universe * y) / total)  # Дефаззификация (центроид)
            self.output[label] = centroid


control = types.SimpleNamespace(
    Antecedent=Antecedent,
    Consequent=Consequent,
    Rule=Rule,
    ControlSystem=ControlSystem,
    ControlSystemSimulation=ControlSystemSimulation,
)
