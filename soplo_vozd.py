import math
import numpy as np
from stl import mesh

# ==========================================
# 1. ГЕОМЕТРИЧЕСКИЕ ПАРАМЕТРЫ (в мм)
# ==========================================
N_SEGMENTS = 128          # Разрешение по окружности
wall_t = 2.5              # Постоянная толщина стенки корпуса, мм

# Вход воды: ерш под шланг 3/4" (внутр. диаметр ~19.0 мм)
water_barb_od = 19.2
water_barb_rib = 20.6
water_barb_len = 25.0
inlet_bore = 15.0         # При стенке 2.5 мм наружный диаметр = 20.0 мм

# Проточная часть (оптимизированная геометрия)
L1_conv = 18.0            # Длина конфузора (15.0 -> 10.0 мм)
D2_throat = 10.0          # Диаметр горловины
L2_throat = 22.0          # Длина камеры смешения
D3_exit = 12.5            # Диаметр выходного среза
L3_diff = 38.0            # Длина диффузора (угол раскрытия 3.77°)

# Воздушные каналы (8 шт. Ø 1.6 мм под углом 35°)
num_holes = 8
hole_r = 1.6 / 2.0
hole_angle_deg = 35.0
hole_offset = 2.5

# Воздушный ерш под шланг 11.5 мм (внутр. диаметр)
air_barb_od = 11.7
air_barb_rib = 12.6
air_barb_len = 18.0
air_port_r = 8.0 / 2.0    # Внутренний проход Ø 8.0 мм

# Координаты вдоль оси Z (снизу от входа к выходу)
z0 = 0.0
z1 = water_barb_len                 # 25.0 (конец ерша, начало конфузора)
z2 = z1 + L1_conv                   # 43.0 (начало горловины)
z3 = z2 + L2_throat                 # 65.0 (конец горловины, начало диффузора)
z4 = z3 + L3_diff                   # 103.0 (выходной срез)

# Параметры обтекаемого кольцевого ресивера
rec_z_in_start = z2 + 1.5           # 44.5
rec_z_in_end = z3 - 2.5             # 62.5
rec_r_inner_wall = D2_throat / 2.0 + wall_t   # 7.5 мм
rec_r_cavity = rec_r_inner_wall + 2.0         # 9.5 мм
rec_r_outer = rec_r_cavity + 2.0              # 11.5 мм (Ø 23.0 мм)

bulge_slope = rec_r_outer - (D2_throat / 2.0 + wall_t)  # 4.0 мм
z_bulge_1 = rec_z_in_start - 1.5 - bulge_slope          # 39.0
z_bulge_2 = rec_z_in_start - 1.5                        # 43.0
z_bulge_3 = rec_z_in_end + 1.5                          # 64.0
z_bulge_4 = rec_z_in_end + 1.5 + bulge_slope            # 68.0

r_at_b1 = (D2_throat / 2.0 + wall_t) + ((z2 - z_bulge_1) / L1_conv) * ((inlet_bore - D2_throat) / 2.0)
r_at_b4 = (D2_throat / 2.0 + wall_t) + ((z_bulge_4 - z3) / L3_diff) * ((D3_exit - D2_throat) / 2.0)

# ==========================================
# 2. КОНТУР ОСНОВНОГО ТЕЛА (ОБОЛОЧКА 2.5 ММ)
# ==========================================
fillet_pts = []
r_fillet = 3.0
alpha_conv = math.atan2((inlet_bore - D2_throat) / 2.0, L1_conv)
n_fillet = 12
for i in range(n_fillet + 1):
    t = (i / n_fillet) * alpha_conv
    zf = z2 - r_fillet * math.sin(alpha_conv - t)
    rf = (D2_throat / 2.0) + r_fillet * (1.0 - math.cos(alpha_conv - t))
    fillet_pts.append((rf, zf))

main_profile = [
    # Внутренний канал (от входа z0=0 к выходу z4=103)
    (inlet_bore / 2.0, z0),
    (inlet_bore / 2.0, z1),
] + fillet_pts + [
    (D2_throat / 2.0, z3),
    (D3_exit / 2.0, z4),

    # Наружная оболочка (от выхода z4=103 вниз ко входу z0=0)
    (D3_exit / 2.0 + wall_t, z4),
    (r_at_b4, z_bulge_4),
    (rec_r_outer, z_bulge_3),
    (rec_r_outer, z_bulge_2),
    (r_at_b1, z_bulge_1),
    (inlet_bore / 2.0 + wall_t, z1),

    # Входной ерш под шланг 3/4" (надевается снизу от z0 к z1: пологий скос снизу, упор вверх)
    (water_barb_od / 2.0, z1),
    (water_barb_od / 2.0, z0 + 18.0),      # Шейка у корпуса
    (water_barb_rib / 2.0, z0 + 18.0),     # Острый упор 3-го зубца (смотрит вверх к корпусу)
    (water_barb_od / 2.0, z0 + 15.0),      # Пологий заходной скос 3-го зубца (смотрит вниз на вход)
    (water_barb_od / 2.0, z0 + 12.0),      # Шейка 2
    (water_barb_rib / 2.0, z0 + 12.0),     # Острый упор 2-го зубца
    (water_barb_od / 2.0, z0 + 9.0),       # Пологий заходной скос 2-го зубца
    (water_barb_od / 2.0, z0 + 6.0),       # Шейка 1
    (water_barb_rib / 2.0, z0 + 6.0),      # Острый упор 1-го зубца
    (water_barb_od / 2.0, z0 + 3.0),       # Пологий заходной скос 1-го зубца
    (water_barb_od / 2.0, z0 + 1.5),       # Цилиндрический носик
    (water_barb_od / 2.0 - 1.2, z0),       # Заходная фаска на торце входа
]

receiver_profile = [
    (rec_r_inner_wall, rec_z_in_start),
    (rec_r_cavity, rec_z_in_start),
    (rec_r_cavity, rec_z_in_end),
    (rec_r_inner_wall, rec_z_in_end),
]

# ==========================================
# 3. ПОСТРОЕНИЕ ТРЕУГОЛЬНИКОВ MESH
# ==========================================
triangles = []

def add_revolved_z(pts, invert=False, segs=N_SEGMENTS):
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

def add_cylinder_tube(p_start, p_end, radius, segs=24):
    v = np.array(p_end) - np.array(p_start)
    v_unit = v / np.linalg.norm(v)
    ref = np.array([0.0, 0.0, 1.0]) if abs(v_unit[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(v_unit, ref)
    u /= np.linalg.norm(u)
    w = np.cross(v_unit, u)
    angles = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    for j in range(segs):
        a1, a2 = angles[j], angles[(j + 1) % segs]
        off1 = radius * (math.cos(a1) * u + math.sin(a1) * w)
        off2 = radius * (math.cos(a2) * u + math.sin(a2) * w)
        c1, c2 = np.array(p_start) + off1, np.array(p_start) + off2
        c3, c4 = np.array(p_end) + off2, np.array(p_end) + off1
        triangles.append([c1, c3, c2])
        triangles.append([c1, c4, c3])

add_revolved_z(main_profile, invert=False)
add_revolved_z(receiver_profile, invert=True)

rad_a = math.radians(hole_angle_deg)
z_in = z2 + hole_offset
r_in = D2_throat / 2.0
r_out = rec_r_inner_wall
dz_hole = (r_out - r_in) * math.tan(rad_a)

for k in range(num_holes):
    az = k * (2 * math.pi / num_holes)
    p_s = [r_in * math.cos(az), r_in * math.sin(az), z_in]
    p_e = [r_out * math.cos(az), r_out * math.sin(az), z_in + dz_hole]
    add_cylinder_tube(p_s, p_e, hole_r, segs=24)

z_port = (rec_z_in_start + rec_z_in_end) / 2.0
x_start = rec_r_cavity
x_tip = rec_r_outer + air_barb_len

air_barb_profile = [
    (x_start, air_port_r),
    (x_tip, air_port_r),
    (x_tip, air_barb_od / 2.0 - 0.8),
    (x_tip - 1.5, air_barb_od / 2.0),
    (x_tip - 3.0, air_barb_od / 2.0),
    (x_tip - 5.5, air_barb_rib / 2.0),
    (x_tip - 5.5, air_barb_od / 2.0),
    (x_tip - 8.5, air_barb_od / 2.0),
    (x_tip - 11.0, air_barb_rib / 2.0),
    (x_tip - 11.0, air_barb_od / 2.0),
    (x_start, air_barb_od / 2.0),
]
add_revolved_x(air_barb_profile, z_center=z_port, segs=64)

# ==========================================
# 4. СОХРАНЕНИЕ В STL
# ==========================================
stl_data = np.zeros(len(triangles), dtype=mesh.Mesh.dtype)
for idx, tri in enumerate(triangles):
    stl_data['vectors'][idx] = np.array(tri)

nozzle_mesh = mesh.Mesh(stl_data)
nozzle_mesh.save('venturi_shell_2_5mm_water34_air115.stl')
print(f"Готово! Создан файл venturi_shell_2_5mm_water34_air115.stl (треугольников: {len(triangles)})")
