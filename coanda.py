import math
import struct
import numpy as np

# ==========================================
# 1. ГЕОМЕТРИЧЕСКИЕ ПАРАМЕТРЫ (в мм)
# ==========================================
N_SEG = 128               # Разрешение по окружности
wall = 2.5                # Толщина стенок, мм

# Вход воды: радиальный ерш под шланг 3/4" (внутр. диаметр ~19.0 мм)
barb_od = 19.2            # Базовый диаметр ерша
barb_rib = 20.6           # Диаметр 3 уплотнительных зубцов
barb_len = 26.0           # Длина выступающего ерша под шланг
inlet_bore = 14.0         # Внутренний проходной диаметр ерша

# Ступень 1: Активное кольцо Коанда с водяной щелью 0.55 мм
d1_in = 55.0              # Внутренний диаметр воздушного канала
d1_out = 68.0             # Выходной диаметр 1-й ступени
L1 = 46.0                 # Длина 1-й ступени
slot_gap = 0.55           # Ширина кольцевой водяной щели
manifold_r_out = 38.0     # Наружный радиус водяного ресивера (Ø 76 мм)

# Ступень 2: Второе каскадное кольцо (открытый зазор 6.0 мм)
d2_in = 80.0              # Внутренний диаметр горловины 2-й ступени
d2_out = 94.0             # Выходной диаметр 2-й ступени
L2 = 55.0                 # Длина 2-й ступени
z2_start = 38.0           # Начало 2-й ступени (перекрытие с выходом 1-й на 8 мм)

# Ступень 3: Третье каскадное кольцо (открытый зазор 8.0 мм)
d3_in = 110.0             # Внутренний диаметр горловины 3-й ступени
d3_out = 128.0            # Выходной диаметр 3-й ступени
L3 = 70.0                 # Длина 3-й ступени
z3_start = 83.0           # Начало 3-й ступени (перекрытие с выходом 2-й на 10 мм)

triangles = []

# ==========================================
# 2. ФУНКЦИИ ГЕНЕРАЦИИ ТРЕУГОЛЬНИКОВ
# ==========================================
def add_revolved_z(pts, invert=False, segs=N_SEG):
    n_p = len(pts)
    angles = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    for i in range(n_p):
        r1, z1_p = pts[i]
        r2, z2_p = pts[(i + 1) % n_p]
        for j in range(segs):
            a1, a2 = angles[j], angles[(j + 1) % segs]
            p1 = [r1 * math.cos(a1), r1 * math.sin(a1), z1_p]
            p2 = [r1 * math.cos(a2), r1 * math.sin(a2), z1_p]
            p3 = [r2 * math.cos(a2), r2 * math.sin(a2), z2_p]
            p4 = [r2 * math.cos(a1), r2 * math.sin(a1), z2_p]
            if not invert:
                triangles.append([p1, p2, p3])
                triangles.append([p1, p3, p4])
            else:
                triangles.append([p1, p3, p2])
                triangles.append([p1, p4, p3])

def add_revolved_x(pts, z_center, segs=64):
    """Вращает замкнутый контур (x, r) вокруг оси X со смещением по Z"""
    n_p = len(pts)
    angles = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    for i in range(n_p):
        x1, r1 = pts[i]
        x2, r2 = pts[(i + 1) % n_p]
        for j in range(segs):
            a1, a2 = angles[j], angles[(j + 1) % segs]
            p1 = [x1, r1 * math.cos(a1), z_center + r1 * math.sin(a1)]
            p2 = [x1, r1 * math.cos(a2), z_center + r1 * math.sin(a2)]
            p3 = [x2, r2 * math.cos(a2), z_center + r2 * math.sin(a2)]
            p4 = [x2, r2 * math.cos(a1), z_center + r2 * math.sin(a1)]
            triangles.append([p1, p3, p2])
            triangles.append([p1, p4, p3])

def add_strut(r_in, r_out, z_bot, z_top, thick=3.5, angle_deg=0.0):
    """Создает радиальный пилон между кольцами"""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    nx, ny = -sa * (thick / 2.0), ca * (thick / 2.0)
    v = [
        [r_in * ca - nx, r_in * sa - ny, z_bot],
        [r_in * ca + nx, r_in * sa + ny, z_bot],
        [r_out * ca + nx, r_out * sa + ny, z_bot],
        [r_out * ca - nx, r_out * sa - ny, z_bot],
        [r_in * ca - nx, r_in * sa - ny, z_top],
        [r_in * ca + nx, r_in * sa + ny, z_top],
        [r_out * ca + nx, r_out * sa + ny, z_top],
        [r_out * ca - nx, r_out * sa - ny, z_top],
    ]
    faces = [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (2, 3, 7, 6),
        (1, 2, 6, 5), (3, 0, 4, 7)
    ]
    for a, b, c, d in faces:
        triangles.append([v[a], v[b], v[c]])
        triangles.append([v[a], v[c], v[d]])

# ==========================================
# 3. СТУПЕНЬ 1: КОЛЬЦО КОАНДА + ВОДЯНОЙ РЕСИВЕР
# ==========================================
r1_in = d1_in / 2.0       # 27.5 мм
r1_out = d1_out / 2.0     # 34.0 мм
r_slot_in = r1_in + 0.8   # 28.3 мм
r_slot_out = r_slot_in + slot_gap  # 28.85 мм

# Внутренняя втулка воздушного канала (расширяется с Ø 55 до Ø 68 мм)
stage1_inner = [
    (r1_in, 0.0),
    (r1_out, L1),
    (r1_out + 1.2, L1),
    (r_slot_in, 12.0),             # Внутренняя стенка водяной щели
    (r1_in + 2.5, 5.0),            # Закругление профиля Коанда
    (r1_in + 2.5, 0.0),
]
add_revolved_z(stage1_inner, invert=False)

# Наружный корпус водяного ресивера 1-й ступени
stage1_outer = [
    (r_slot_out, 12.0),            # Наружная кромка щели Коанда
    (r1_out + 1.2 + slot_gap + wall, L1),
    (manifold_r_out, L1),
    (manifold_r_out, 0.0),
    (r1_in + 3.5, 0.0),
    (r1_in + 3.5, 7.0),
]
# Кольцевая полость ресивера внутри стенки
manifold_cavity = [
    (r_slot_out + 2.0, 14.0),
    (manifold_r_out - wall, 14.0),
    (manifold_r_out - wall, L1 - wall),
    (r_slot_out + 2.0, L1 - wall),
]
add_revolved_z(stage1_outer, invert=False)
add_revolved_z(manifold_cavity, invert=True)

# 4 перемычки внутри щели, удерживающие внутреннюю втулку (0, 90, 180, 270 град)
for ang in range(0, 360, 90):
    add_strut(r_slot_in - 0.5, r_slot_out + 2.5, 15.0, 25.0, thick=2.2, angle_deg=ang)

# ==========================================
# 4. НАРУЖНЫЙ ВХОДНОЙ ЕРШ ПОД ШЛАНГ 3/4" (СТРОГО ПО ОСИ +X НАРУЖУ)
# ==========================================
z_water_in = 28.0
x_in_cavity = manifold_r_out - wall - 0.5  # 35.0 мм (начинается внутри полости ресивера)
x_barb_base = manifold_r_out               # 38.0 мм (выходит из наружной стенки)
x_barb_tip = x_barb_base + barb_len        # 64.0 мм (выступает наружу на 26 мм!)

# Замкнутый контур стенки ерша (вращается вокруг оси X)
water_barb = [
    # Внутренний проходной канал (от полости ресивера к кончику ерша)
    (x_in_cavity, inlet_bore / 2.0),
    (x_barb_tip, inlet_bore / 2.0),
    # Торцевая фаска на кончике ерша (x = 64.0)
    (x_barb_tip, barb_od / 2.0 - 1.2),
    (x_barb_tip - 1.5, barb_od / 2.0),
    # 1-й зубец (пологий заход от кончика, упор к корпусу)
    (x_barb_tip - 3.5, barb_od / 2.0),
    (x_barb_tip - 7.0, barb_rib / 2.0),
    (x_barb_tip - 7.0, barb_od / 2.0),
    # 2-й зубец
    (x_barb_tip - 9.5, barb_od / 2.0),
    (x_barb_tip - 13.0, barb_rib / 2.0),
    (x_barb_tip - 13.0, barb_od / 2.0),
    # 3-й зубец
    (x_barb_tip - 15.5, barb_od / 2.0),
    (x_barb_tip - 19.0, barb_rib / 2.0),
    (x_barb_tip - 19.0, barb_od / 2.0),
    # Шейка у корпуса и заход в стенку ресивера
    (x_in_cavity, barb_od / 2.0),
]
add_revolved_x(water_barb, z_center=z_water_in, segs=64)

# ==========================================
# 5. СТУПЕНЬ 2 И СТУПЕНЬ 3 (С ОТКРЫТЫМИ ВОЗДУШНЫМИ ЗАЗОРАМИ)
# ==========================================
def build_ring(r_in, r_out, z_start, length):
    profile = [
        (r_in, z_start + 6.0),
        (r_out, z_start + length),
        (r_out + wall, z_start + length),
        (r_in + wall + 1.5, z_start + 6.0),
        (r_in + wall, z_start),
        (r_in + 1.5, z_start),
    ]
    add_revolved_z(profile, invert=False)

build_ring(d2_in / 2.0, d2_out / 2.0, z2_start, L2)
build_ring(d3_in / 2.0, d3_out / 2.0, z3_start, L3)

# 4 радиальных пилона между 1 -> 2 и 2 -> 3 ступенями (под 45, 135, 225, 315 град)
for ang in range(45, 360, 90):
    add_strut(manifold_r_out - 1.0, d2_in / 2.0 + 1.5, z2_start + 2.0, L1 - 1.0, thick=3.5, angle_deg=ang)
    add_strut(d2_out / 2.0 + 1.0, d3_in / 2.0 + 1.5, z3_start + 2.0, z2_start + L2 - 1.0, thick=4.0, angle_deg=ang)

# ==========================================
# 6. СОХРАНЕНИЕ БИНАРНОГО STL
# ==========================================
def write_binary_stl(filename, tris):
    with open(filename, 'wb') as f:
        header = b'Coanda 3-Stage Amplifier STL' + b'\0' * (80 - 28)
        f.write(header)
        f.write(struct.pack('<I', len(tris)))
        for p1, p2, p3 in tris:
            v1 = np.array(p1, dtype=np.float32)
            v2 = np.array(p2, dtype=np.float32)
            v3 = np.array(p3, dtype=np.float32)
            n = np.cross(v2 - v1, v3 - v1)
            norm = np.linalg.norm(n)
            if norm > 0:
                n /= norm
            f.write(struct.pack('<3f', *n))
            f.write(struct.pack('<3f', *v1))
            f.write(struct.pack('<3f', *v2))
            f.write(struct.pack('<3f', *v3))
            f.write(struct.pack('<H', 0))

output_file = "coanda_3stage_amplifier_3_4_inch.stl"
write_binary_stl(output_file, triangles)
print(f"Готово! Создан файл {output_file} (треугольников: {len(triangles)})")
