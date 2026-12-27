import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['svg.fonttype'] = 'none'
plt.rcParams['axes.edgecolor'] = '#2C3E50'
plt.rcParams['axes.linewidth'] = 1.0

# 1. ГЕОМЕТРИЧЕСКИЕ ПАРАМЕТРЫ (в мм)
r_fillet = 14.0
alpha_c1 = np.arctan2(4.75 - 2.50, 13.0)
t_vals = np.linspace(0, alpha_c1, 20)
x_fillet = list(35.0 - r_fillet * np.sin(alpha_c1 - t_vals))
r_fillet_pts = list(2.50 + r_fillet * (1.0 - np.cos(alpha_c1 - t_vals)))

# Входной ерш 1/2" (X = 0..22 мм)
x_barb = [0.0, 1.5, 4.0, 6.2, 6.2, 9.5, 11.7, 11.7, 15.0, 17.2, 17.2, 22.0]
r_barb = [5.6, 6.6, 6.6, 7.2, 6.6, 6.6, 7.2,  6.6,  6.6,  7.2,  6.6,  6.6]

# Наружный контур корпуса (L = 124.00 мм)
x_outer = x_barb + [22.0, 31.0,  34.0,  47.0,  50.0,  65.0, 93.0, 103.0, 108.0, 124.00]
r_outer = r_barb + [7.50, 7.50, 12.00, 12.00,  9.50,  9.50,  9.50,  7.20,  6.90,   7.20]

# Внутренний проточный канал (L = 124.00 мм)
x_inner = [0.00, 22.00] + x_fillet + [45.00, 65.00, 93.00, 103.00, 108.00, 124.00]
r_inner = [4.75,  4.75] + r_fillet_pts + [2.50,  5.75,  5.75,   4.40,   4.40,   5.31]

poly_x = x_outer + x_inner[::-1]
poly_r_top = r_outer + r_inner[::-1]
poly_r_bot = [-r for r in poly_r_top]

# 2. ПОЛОТНО ЧЕРТЕЖА
fig, (ax, ax_sec) = plt.subplots(
    1, 2, figsize=(17.5, 7.8),
    gridspec_kw={'width_ratios': [3.5, 1.0]}
)

ax.fill(poly_x, poly_r_top, facecolor='#5DADE2', edgecolor='#1B4F72',
        linewidth=1.4, alpha=0.9, label='Корпус сопла (верх)')
ax.fill(poly_x, poly_r_bot, facecolor='#D6EAF8', edgecolor='#2874A6',
        linewidth=1.1, hatch='///', alpha=0.75, label='Осевой разрез (низ)')
ax.axhline(0, color='#C0392B', linestyle='-.', linewidth=1.1, label='Ось симметрии X')

# Кольцевой воздушный ресивер (X = 35.5..45.5, R = 5.8..9.8 мм)
for sign in [1, -1]:
    y_rec = 5.8 if sign == 1 else -9.8
    ax.add_patch(patches.Rectangle((35.5, y_rec), 10.0, 4.0,
                                   facecolor='#FADBD8', edgecolor='#C0392B', linewidth=1.0))

# Воздушный ерш под шланг Ø 11.5 мм сверху (X = 40.5, проход Ø 7.6 мм)
x_air = 40.5
y_air_base, y_air_tip = 12.0, 28.0
air_barb_l = [
    (x_air - 3.8, 9.8), (x_air - 3.8, y_air_tip),
    (x_air - 5.0, y_air_tip), (x_air - 5.85, y_air_tip - 1.5),
    (x_air - 5.85, y_air_tip - 3.5), (x_air - 6.3, y_air_tip - 6.5), (x_air - 5.85, y_air_tip - 6.5),
    (x_air - 5.85, y_air_tip - 9.0), (x_air - 6.3, y_air_tip - 12.0), (x_air - 5.85, y_air_tip - 12.0),
    (x_air - 5.85, y_air_base), (x_air - 3.8, 9.8)
]
air_barb_r = [(2 * x_air - x, r) for (x, r) in air_barb_l]
ax.fill([p[0] for p in air_barb_l], [p[1] for p in air_barb_l], facecolor='#5DADE2', edgecolor='#1B4F72', lw=1.1)
ax.fill([p[0] for p in air_barb_r], [p[1] for p in air_barb_r], facecolor='#5DADE2', edgecolor='#1B4F72', lw=1.1)
ax.add_patch(patches.Rectangle((x_air - 3.8, 9.8), 7.6, y_air_tip - 9.8, facecolor='#FADBD8', edgecolor='none', zorder=1))

# 24 наклонных тангенциальных канала Ø 0.85 мм в 2 ряда (наклон 25°)
for x_in_throat in [36.8, 41.5]:
    x_in_rec = x_in_throat - 1.5
    ax.plot([x_in_rec, x_in_throat], [5.8, 2.50], color='#C0392B', linestyle='--', linewidth=1.6)
    ax.plot([x_in_rec, x_in_throat], [-5.8, -2.50], color='#C0392B', linestyle='--', linewidth=1.6)
    ax.plot(x_in_throat, 2.50, 'ro', markersize=3.0)
    ax.plot(x_in_throat, -2.50, 'ro', markersize=3.0)

# Линия сечения А-А
ax.plot([40.5, 40.5], [-15.5, 15.5], color='#1F2937', linestyle='--', linewidth=1.0)
ax.text(40.5, -16.0, 'А', ha='center', va='top', fontsize=9.5, fontweight='bold', color='#1F2937')

# 3. ВЫНОСКИ
arrow_props = dict(arrowstyle='->', color='#2C3E50', lw=1.0, connectionstyle='arc3,rad=0.04')
red_arrow = dict(arrowstyle='->', color='#C0392B', lw=1.1)

ax.annotate('Вход воды: ерш 1/2" (Ø 13,2 / 14,4)\nпроход Ø 9,50 мм (0,75 атм, ~23,5 л/мин | ~42 Вт)',
            xy=(11.7, 7.2), xytext=(-4, 21.0),
            arrowprops=arrow_props, fontsize=8.5, fontweight='bold', color='#1B4F72')

ax.annotate('Подача воздуха: ерш под шланг Ø 11,5 мм\nпроход Ø 7,6 мм -> ресивер Ø 19,6/11,6 мм',
            xy=(46.35, 22.0), xytext=(53, 27.5),
            arrowprops=red_arrow, fontsize=8.5, fontweight='bold', color='#922B21')

ax.annotate('Вакуумное горло Ø 5,00 мм (P ≈ 0,15 атм)\n24 накл. тангенц. отв. Ø 0,85 мм (S = 13,6 мм²)\nПодсос ~52 л/мин (эжекция 2,2:1 | отбор тепла воды)',
            xy=(41.5, 2.50), xytext=(49, 16.5),
            arrowprops=red_arrow, fontsize=8.0, fontweight='bold', color='#922B21')

ax.annotate('Диффузор 14° (L = 20,0 мм)\n+ Камера теплообмена Ø 11,5 мм',
            xy=(79, 9.50), xytext=(70, 12.2),
            arrowprops=arrow_props, fontsize=8.0, color='#1F2937')

ax.annotate('Удлинённое сопло Лаваля (6,5°, L = 16 мм)\nгорло Ø 8,80 → вых. Ø 10,62 мм',
            xy=(114.0, 7.00), xytext=(94, 19.5),
            arrowprops=arrow_props, fontsize=8.5, fontweight='bold', color='#145A32')

# Диаметральные размеры на выходе
ax.annotate('', xy=(128.5, 5.31), xytext=(128.5, -5.31),
            arrowprops=dict(arrowstyle='<->', color='#1F2937', lw=0.9))
ax.plot([124.00, 129.5], [5.31, 5.31], color='#7F8C8D', ls=':', lw=0.7)
ax.plot([124.00, 129.5], [-5.31, -5.31], color='#7F8C8D', ls=':', lw=0.7)
ax.text(130.0, 0, 'Ø 10,62\nвнутр.', va='center', fontsize=8, fontweight='bold', color='#1F2937')

ax.annotate('', xy=(142.5, 7.20), xytext=(142.5, -7.20),
            arrowprops=dict(arrowstyle='<->', color='#1B4F72', lw=0.9))
ax.plot([124.00, 143.5], [7.20, 7.20], color='#7F8C8D', ls=':', lw=0.7)
ax.plot([124.00, 143.5], [-7.20, -7.20], color='#7F8C8D', ls=':', lw=0.7)
ax.text(144.0, 0, 'Ø 14,40\nнар.', va='center', fontsize=8, color='#1B4F72')

# =========================================================================
# 4. ПРОДОЛЬНЫЕ РАЗМЕРНЫЕ ЦЕПОЧКИ (НИЖНИЕ И ВЕРХНИЕ)
# =========================================================================
# Уровень 1 (снизу): Посекционные длины проточной части
dim_y1 = -19.5
segments = [
    (0.00,   22.00,  -5.60, '22'),
    (22.00,  35.00,  -7.50, '13'),
    (35.00,  45.00, -12.00, '10'),
    (45.00,  65.00, -12.00, '20'),
    (65.00,  93.00,  -9.50, '28'),
    (93.00, 103.00,  -9.50, '10'),
    (103.00,108.00,  -7.20, '5'),
    (108.00,124.00,  -6.90, '16')
]
for x1, x2, r_start, label in segments:
    ax.plot([x1, x1], [r_start, dim_y1 - 1.0], color='#7F8C8D', linestyle=':', linewidth=0.8)
    ax.annotate('', xy=(x1, dim_y1), xytext=(x2, dim_y1),
                arrowprops=dict(arrowstyle='<->', color='#2C3E50', lw=0.9))
    ax.text((x1 + x2) / 2, dim_y1 + 0.5, label, ha='center', va='bottom', fontsize=8.0, fontweight='bold', color='#2C3E50')
ax.plot([124.00, 124.00], [-7.20, dim_y1 - 1.0], color='#7F8C8D', linestyle=':', linewidth=0.8)

# Уровень 2 (снизу): Координаты от базового торца X=0 и шаг отверстий аэрации
dim_y2 = -25.0
ax.plot([0.00, 0.00], [dim_y1 - 1.0, dim_y2 - 1.0], color='#7F8C8D', linestyle=':', linewidth=0.8)
ax.plot([36.80, 36.80], [-2.50, dim_y2 - 1.0], color='#C0392B', linestyle=':', linewidth=0.8)
ax.plot([41.50, 41.50], [-2.50, dim_y2 - 1.0], color='#C0392B', linestyle=':', linewidth=0.8)

ax.annotate('', xy=(0.00, dim_y2), xytext=(36.80, dim_y2),
            arrowprops=dict(arrowstyle='<->', color='#922B21', lw=0.9))
ax.text(36.80 / 2, dim_y2 + 0.5, '36,8 (1-й ряд)', ha='center', va='bottom', fontsize=7.8, color='#922B21', fontweight='bold')

ax.annotate('', xy=(36.80, dim_y2), xytext=(41.50, dim_y2),
            arrowprops=dict(arrowstyle='<->', color='#922B21', lw=0.9))
ax.text((36.80 + 41.50) / 2, dim_y2 + 0.5, '4,7', ha='center', va='bottom', fontsize=7.8, color='#922B21', fontweight='bold')

# Уровень 3 (снизу): Полная габаритная длина сопла L = 124,00 мм
dim_y3 = -30.5
ax.plot([0.00, 0.00], [dim_y2 - 1.0, dim_y3 - 1.0], color='#1B4F72', linestyle=':', linewidth=0.8)
ax.plot([124.00, 124.00], [dim_y1 - 1.0, dim_y3 - 1.0], color='#1B4F72', linestyle=':', linewidth=0.8)

ax.annotate('', xy=(0.00, dim_y3), xytext=(124.00, dim_y3),
            arrowprops=dict(arrowstyle='<->', color='#1B4F72', lw=1.3))
ax.text(124.00 / 2, dim_y3 + 0.6, 'Полная длина сопла Лаваля (режим макс. эжекции воздуха): L = 124,00 мм',
        ha='center', va='bottom', fontsize=8.8, fontweight='bold', color='#1B4F72')

# Уровень (сверху): Продольные размеры ресивера и оси воздушного штуцера
dim_y_top = 14.5
ax.plot([31.00, 31.00], [7.50, dim_y_top + 1.0], color='#7F8C8D', linestyle=':', linewidth=0.8)
ax.plot([40.50, 40.50], [9.80, dim_y_top + 1.0], color='#C0392B', linestyle=':', linewidth=0.8)
ax.plot([50.00, 50.00], [9.50, dim_y_top + 1.0], color='#7F8C8D', linestyle=':', linewidth=0.8)

ax.annotate('', xy=(31.00, dim_y_top), xytext=(40.50, dim_y_top),
            arrowprops=dict(arrowstyle='<->', color='#2C3E50', lw=0.8))
ax.text((31.00 + 40.50) / 2, dim_y_top + 0.4, '9,5', ha='center', va='bottom', fontsize=7.5, color='#2C3E50')

ax.annotate('', xy=(40.50, dim_y_top), xytext=(50.00, dim_y_top),
            arrowprops=dict(arrowstyle='<->', color='#2C3E50', lw=0.8))
ax.text((40.50 + 50.00) / 2, dim_y_top + 0.4, '9,5', ha='center', va='bottom', fontsize=7.5, color='#2C3E50')

ax.set_aspect('equal')
ax.set_xlim(-6, 156)
ax.set_ylim(-34, 33)
ax.set_xlabel('Координата X вдоль оси сопла (мм)', fontsize=9.5, fontweight='bold', color='#1F2937')
ax.set_ylabel('Радиус R (мм)', fontsize=9.5, fontweight='bold', color='#1F2937')
ax.set_title('Гибридное сопло Лаваля 1/2" с полными продольными размерами (макс. работа воздуха)',
             fontsize=10.5, fontweight='bold', color='#1B4F72', pad=10)
ax.grid(True, linestyle='--', alpha=0.35, color='#BDC3C7')
ax.legend(loc='lower right', fontsize=8, framealpha=0.95)

# 5. ПОПЕРЕЧНЫЙ РАЗРЕЗ А-А СО ВСЕМИ ДИАМЕТРАМИ
theta = np.linspace(0, 2 * np.pi, 200)
R_outer_sec, R_rec_out, R_rec_in, R_throat_sec = 12.00, 9.80, 5.80, 2.50

ax_sec.fill(R_outer_sec * np.cos(theta), R_outer_sec * np.sin(theta), facecolor='#D6EAF8', edgecolor='#1B4F72', lw=1.3, hatch='///')
ax_sec.fill(R_rec_out * np.cos(theta), R_rec_out * np.sin(theta), facecolor='#FADBD8', edgecolor='#C0392B', lw=1.0)
ax_sec.fill(R_rec_in * np.cos(theta), R_rec_in * np.sin(theta), facecolor='#D6EAF8', edgecolor='#1B4F72', lw=1.3, hatch='///')
ax_sec.fill(R_throat_sec * np.cos(theta), R_throat_sec * np.sin(theta), facecolor='white', edgecolor='#1B4F72', lw=1.4)
ax_sec.axhline(0, color='#C0392B', linestyle='-.', linewidth=0.9)
ax_sec.axvline(0, color='#C0392B', linestyle='-.', linewidth=0.9)

# 12 тангенциальных каналов Ø 0.85 мм в ряду
r_tan = R_throat_sec - 0.42
for i in range(12):
    ang = np.radians(i * 30)
    x0, y0 = r_tan * np.cos(ang), r_tan * np.sin(ang)
    tx, ty = -np.sin(ang), np.cos(ang)
    L_chord = np.sqrt(R_rec_in**2 - r_tan**2)
    x1, y1 = x0 + tx * L_chord, y0 + ty * L_chord
    ax_sec.plot([x0, x1], [y0, y1], color='#C0392B', linewidth=1.8)

# 1) Диаметр горловины Ø 5,00 мм (наклонная размерная стрелка через центр под 45°)
a_th = np.radians(45)
ax_sec.annotate('', xy=(R_throat_sec * np.cos(a_th), R_throat_sec * np.sin(a_th)),
                xytext=(-R_throat_sec * np.cos(a_th), -R_throat_sec * np.sin(a_th)),
                arrowprops=dict(arrowstyle='<->', color='#1F2937', lw=0.9))
ax_sec.plot([R_throat_sec * np.cos(a_th), 5.2], [R_throat_sec * np.sin(a_th), 5.2], color='#1F2937', lw=0.8)
ax_sec.plot([5.2, 11.8], [5.2, 5.2], color='#1F2937', lw=0.8)
ax_sec.text(11.8, 5.5, 'Ø 5,00', ha='right', va='bottom', fontsize=7.5, fontweight='bold', color='#1F2937')

# 2) Внутренний диаметр ресивера Ø 11,60 мм (выноска влево, X = -14.8)
x_d1 = -14.8
ax_sec.plot([0, x_d1 - 0.8], [R_rec_in, R_rec_in], color='#7F8C8D', ls=':', lw=0.7)
ax_sec.plot([0, x_d1 - 0.8], [-R_rec_in, -R_rec_in], color='#7F8C8D', ls=':', lw=0.7)
ax_sec.annotate('', xy=(x_d1, R_rec_in), xytext=(x_d1, -R_rec_in),
                arrowprops=dict(arrowstyle='<->', color='#2874A6', lw=0.9))
ax_sec.text(x_d1 - 0.5, 0, 'Ø 11,60', ha='center', va='center', rotation=90, fontsize=7.5, fontweight='bold', color='#2874A6')

# 3) Наружный диаметр ресивера Ø 19,60 мм (выноска вправо, X = +14.8)
x_d2 = 14.8
ax_sec.plot([0, x_d2 + 0.8], [R_rec_out, R_rec_out], color='#7F8C8D', ls=':', lw=0.7)
ax_sec.plot([0, x_d2 + 0.8], [-R_rec_out, -R_rec_out], color='#7F8C8D', ls=':', lw=0.7)
ax_sec.annotate('', xy=(x_d2, R_rec_out), xytext=(x_d2, -R_rec_out),
                arrowprops=dict(arrowstyle='<->', color='#922B21', lw=0.9))
ax_sec.text(x_d2 + 0.6, 0, 'Ø 19,60', ha='center', va='center', rotation=90, fontsize=7.5, fontweight='bold', color='#922B21')

# 4) Наружный диаметр корпуса Ø 24,00 мм (выноска вправо, X = +18.8)
x_d3 = 18.8
ax_sec.plot([0, x_d3 + 0.8], [R_outer_sec, R_outer_sec], color='#7F8C8D', ls=':', lw=0.7)
ax_sec.plot([0, x_d3 + 0.8], [-R_outer_sec, -R_outer_sec], color='#7F8C8D', ls=':', lw=0.7)
ax_sec.annotate('', xy=(x_d3, R_outer_sec), xytext=(x_d3, -R_outer_sec),
                arrowprops=dict(arrowstyle='<->', color='#1B4F72', lw=1.0))
ax_sec.text(x_d3 + 0.6, 0, 'Ø 24,00', ha='center', va='center', rotation=90, fontsize=7.8, fontweight='bold', color='#1B4F72')

ax_sec.set_aspect('equal')
ax_sec.set_xlim(-18.5, 22.0)
ax_sec.set_ylim(-18.5, 16.5)
ax_sec.set_title('Разрез А-А (М 2:1)\n12 отв. в ряду (24 всего)', fontsize=10, fontweight='bold', color='#1B4F72', pad=10)
ax_sec.text(0, -15.2, '12 тангенц. отв. Ø 0,85 мм в ряду\n(2 ряда = 24 отв., наклон 25°)', ha='center', va='center', fontsize=8, color='#922B21', fontweight='bold')
ax_sec.axis('off')

fig.subplots_adjust(left=0.05, right=0.98, top=0.90, bottom=0.12, wspace=0.15)
plt.savefig('soplo_lavalya_max_air_gain.svg', format='svg')
print('Файл soplo_lavalya_max_air_gain.svg с продольными размерами и диаметрами разреза А-А успешно сохранён.')
