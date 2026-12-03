import os
import numpy as np
import matplotlib.pyplot as plt

# ==========================================
# ПАРАМЕТРЫ 15 ПРОФИЛЕЙ (в миллиметрах)
# ==========================================
OUTPUT_DIR = "schauberger_15_profiles"
SEC_R_START = 15.0        # Начальный базовый радиус на скетче #1 (мм)
SEC_R_END = 5.5           # Конечный базовый радиус на скетче #15 (мм)
WALL_THICKNESS = 2.0      # Толщина стенки трубы (мм)
GROOVE_DEPTH = 0.28       # Относительная глубина канавки (28%)
EGG_ASYM = 0.22           # Яйцевидная асимметрия
VERTICAL_STRETCH = 1.25   # Вытянутость по вертикали

# Точные позиции Z и углы ваших 15 скетчей
SKETCH_POSITIONS = [
    (1,  0,   0.00),
    (2,  40,  6.67),
    (3,  80,  13.33),
    (4,  120, 20.00),
    (5,  160, 26.67),
    (6,  200, 33.33),
    (7,  240, 40.00),
    (8,  280, 46.67),
    (9,  320, 53.33),
    (10, 360, 60.00),
    (11, 400, 66.67),
    (12, 480, 80.00),
    (13, 560, 93.33),
    (14, 640, 106.67),
    (15, 720, 120.00),
]


def get_schauberger_contour(scale_r, num_pts=360):
    """Вычисляет замкнутый контур Шаубергера (яйцо с канавкой слева)."""
    theta = np.linspace(0, 2.0 * np.pi, num_pts)
    egg_asym = 1.0 + EGG_ASYM * np.sin(theta)
    groove = 1.0 - GROOVE_DEPTH * np.exp(-((theta - np.pi) ** 2) / 0.18)

    x = scale_r * np.cos(theta) * egg_asym * groove
    y = scale_r * VERTICAL_STRETCH * np.sin(theta)
    return x, y


def poly_area(x, y):
    """Вычисляет площадь замкнутого контура по формуле шнурков."""
    return 0.5 * np.abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


os.makedirs(OUTPUT_DIR, exist_ok=True)
max_limit = SEC_R_START * VERTICAL_STRETCH * 1.45

for sk_num, angle_deg, z_mm in SKETCH_POSITIONS:
    # Доля пути u пропорциональна углу поворота (от 0.0 до 1.0)
    u = angle_deg / 720.0

    r_outer = SEC_R_START + (SEC_R_END - SEC_R_START) * u
    r_inner = max(1.0, r_outer - WALL_THICKNESS)

    xo, yo = get_schauberger_contour(r_outer)
    xi, yi = get_schauberger_contour(r_inner)

    # Расчёт всех габаритных и внутренних размеров
    x_min, x_max = np.min(xo), np.max(xo)
    y_min, y_max = np.min(yo), np.max(yo)

    width = x_max - x_min
    height = y_max - y_min
    groove_mm = r_outer - abs(x_min)
    inner_width = np.max(xi) - np.min(xi)
    inner_height = np.max(yi) - np.min(yi)
    inner_area = poly_area(xi, yi)

    fig, ax = plt.subplots(figsize=(7.2, 7.2), facecolor="white")

    # Заливка стенки и отрисовка контуров
    ax.fill(xo, yo, color="#d98a5f", alpha=0.35)
    ax.fill(xi, yi, color="white")
    ax.plot(xo, yo, color="#8c3b19", linewidth=2.5, label="Наружный контур")
    ax.plot(xi, yi, color="#8c3b19", linewidth=1.3, linestyle="--", label="Внутренний канал")

    # Размерная линия высоты (справа)
    dim_x = x_max + 2.3
    ax.plot([dim_x, dim_x], [y_min, y_max], color="#2b5c8f", linewidth=1.5)
    ax.plot([x_max, dim_x + 0.7], [y_max, y_max], color="#2b5c8f", linewidth=0.9, linestyle=":")
    ax.plot([x_max, dim_x + 0.7], [y_min, y_min], color="#2b5c8f", linewidth=0.9, linestyle=":")
    ax.text(
        dim_x + 0.9,
        (y_min + y_max) / 2,
        f"H = {height:.1f} мм (внутр. {inner_height:.1f} мм)",
        color="#2b5c8f",
        fontsize=10,
        va="center",
        rotation=90,
        fontweight="bold",
    )

    # Размерная линия ширины (снизу)
    dim_y = y_min - 2.6
    ax.plot([x_min, x_max], [dim_y, dim_y], color="#1f7a4c", linewidth=1.5)
    ax.plot([x_min, x_min], [y_min, dim_y - 0.7], color="#1f7a4c", linewidth=0.9, linestyle=":")
    ax.plot([x_max, x_max], [y_min, dim_y - 0.7], color="#1f7a4c", linewidth=0.9, linestyle=":")
    ax.text(
        (x_min + x_max) / 2,
        dim_y - 1.1,
        f"W = {width:.1f} мм (внутр. {inner_width:.1f} мм)",
        color="#1f7a4c",
        fontsize=10,
        ha="center",
        va="top",
        fontweight="bold",
    )

    # Выноска глубины канавки (слева, со стороны оси ротора)
    ax.annotate(
        f"Канавка: {groove_mm:.1f} мм\n(внутрь к оси Z)",
        xy=(x_min, 0),
        xytext=(-max_limit + 0.8, 4.5),
        arrowprops=dict(arrowstyle="->", color="#b02a2a", lw=1.4),
        fontsize=9.5,
        color="#b02a2a",
        fontweight="bold",
    )

    # Осевые линии
    ax.axhline(0, color="gray", linewidth=0.7, linestyle="-.")
    ax.axvline(0, color="gray", linewidth=0.7, linestyle="-.")

    ax.set_title(
        f"Скетч #{sk_num:02d} из 15 | Угол витка: {angle_deg}° | Высота Z = {z_mm:.2f} мм\n"
        f"Базовый R = {r_outer:.1f} мм | Площадь канала = {inner_area:.0f} мм²",
        fontsize=11.5,
        fontweight="bold",
        pad=14,
    )

    ax.set_xlim(-max_limit, max_limit + 5.2)
    ax.set_ylim(-max_limit - 4.5, max_limit)
    ax.set_aspect("equal")
    ax.grid(True, linestyle=":", alpha=0.45)
    ax.set_xlabel("X скетча (мм) — слева к оси ротора", fontsize=9, color="gray")
    ax.set_ylabel("Y скетча (мм) — вверх", fontsize=9, color="gray")

    filename = os.path.join(OUTPUT_DIR, f"profile_{sk_num:02d}_Z{z_mm:.0f}.png")
    plt.tight_layout()
    plt.savefig(filename, dpi=200)
    plt.close(fig)

print(f"Готово! 15 чертежей сохранены в папку: {os.path.abspath(OUTPUT_DIR)}")
