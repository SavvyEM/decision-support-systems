"""Схема архитектуры системы (замена диаграммы draw.io средствами matplotlib)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(11, 7.5))
ax.set_xlim(0, 11)
ax.set_ylim(0, 8)
ax.axis("off")

BOX_STYLE = dict(boxstyle="round,pad=0.35", linewidth=1.3)

def box(x, y, w, h, text, fc="#DCE9F7", ec="#2E5A88", fontsize=9.5, weight="normal"):
    p = FancyBboxPatch((x, y), w, h, **BOX_STYLE, facecolor=fc, edgecolor=ec)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
             fontsize=fontsize, weight=weight, wrap=True)
    return (x, y, w, h)

def arrow(b1, b2, text="", side1="bottom", side2="top", rad=0.0):
    x1, y1, w1, h1 = b1
    x2, y2, w2, h2 = b2
    p1 = {"bottom": (x1 + w1/2, y1), "top": (x1 + w1/2, y1+h1),
          "right": (x1+w1, y1+h1/2), "left": (x1, y1+h1/2)}[side1]
    p2 = {"bottom": (x2 + w2/2, y2), "top": (x2 + w2/2, y2+h2),
          "right": (x2+w2, y2+h2/2), "left": (x2, y2+h2/2)}[side2]
    a = FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=14,
                         connectionstyle=f"arc3,rad={rad}", color="#444444", linewidth=1.2)
    ax.add_patch(a)
    if text:
        mx, my = (p1[0]+p2[0])/2, (p1[1]+p2[1])/2
        ax.text(mx + 0.15, my, text, fontsize=7.7, color="#333333")

ax.text(5.5, 7.6, "Архитектура экспертной системы нечёткого анализа погоды",
        ha="center", fontsize=12.5, weight="bold")

b_hist = box(0.3, 5.7, 3.1, 1.1, "src/historical_data.py\nАрхив ВНИИГМИ-МЦД\n(wr316844.txt, 1881-2024)")
b_cur = box(3.9, 5.7, 3.1, 1.1, "src/current_weather.py\nOpenWeatherMap\nCurrent Weather API")
b_cfg = box(7.5, 5.7, 3.2, 1.1, "config.json\nAppID / API-ключ,\nпуть к архиву, окно нормы")

b_norms = box(0.3, 4.0, 3.1, 1.0, "climate_norms()\nКлиматические нормы\nпо сезонам (30 лет)")
b_snap = box(3.9, 4.0, 3.1, 1.0, "Текущая погода города:\nT, влажность, ветер,\nявление")

b_anom = box(1.9, 2.5, 3.6, 1.0, "Отклонение температуры\nот сезонной нормы\n(temp_anomaly)")

b_fuzzy = box(0.6, 1.0, 5.0, 1.1,
              "src/fuzzy_system.py — нечёткий вывод Мамдани\n(фаззификация -> агрегирование -> активация ->\nаккумуляция -> дефаззификация)", fc="#FCEBD3", ec="#B8722A")

b_out = box(6.0, 1.0, 4.6, 1.1,
            "comfort_level, anomaly_alert\n+ рекомендации на естественном\nязыке (build_recommendation)", fc="#E3F2E1", ec="#3E7A3C")

b_viz = box(7.7, 4.0, 3.0, 1.0, "src/visualize.py\nГрафики (MFs, сезонные\nпрофили, тренды)")

b_main = box(3.6, 6.9, 3.9, 0.75, "main.py — оркестрация конвейера", fc="#F5F5F5", ec="#555555", weight="bold")

arrow(b_main, b_hist, rad=-0.15)
arrow(b_main, b_cur, rad=0.0)
arrow(b_main, b_cfg, rad=0.15)
arrow(b_hist, b_norms)
arrow(b_cur, b_snap)
arrow(b_norms, b_anom, side1="bottom", side2="left", rad=-0.1)
arrow(b_snap, b_anom, side1="bottom", side2="right", rad=0.1)
arrow(b_anom, b_fuzzy, side1="bottom", side2="top", rad=0.0)
arrow(b_fuzzy, b_out, side1="right", side2="left")
arrow(b_norms, b_viz, side1="right", side2="left", rad=-0.25)
arrow(b_out, b_viz, side1="top", side2="bottom", rad=0.25)

fig.tight_layout()
fig.savefig("/home/claude/lab3_fuzzy/report/architecture_diagram.png", dpi=150)
print("OK")
