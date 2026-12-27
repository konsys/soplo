import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#2C3E50'
plt.rcParams['axes.linewidth'] = 1.0

with PdfPages('pasport_sopla_lavalya.pdf') as pdf:
    # =========================================================================
    # СТРАНИЦА 1: ВЕКТОРНЫЙ ЧЕРТЁЖ ИЗДЕЛИЯ (АЛЬБОМНЫЙ ФОРМАТ A4)
    # =========================================================================
    r_fillet = 14.0
    alpha_c1 = np.arctan2(4.75 - 2.50, 13.0)
    t_vals = np.linspace(0, alpha_c1, 20)
    x_fillet = list(35.0 - r_fillet * np.sin(alpha_c1 - t_vals))
    r_fillet_pts = list(2.50 + r_fillet * (1.0 - np.cos(alpha_c1 - t_vals)))

    x_barb = [0.0, 1.5, 4.0, 6.2, 6.2, 9.5, 11.7, 11.7, 15.0, 17.2, 17.2, 22.0]
    r_barb = [5.6, 6.6, 6.6, 7.2, 6.6, 6.6, 7.2,  6.6,  6.6,  7.2,  6.6,  6.6]

    x_outer = x_barb + [22.0, 31.0,  34.0,  47.0,  50.0,  65.0, 93.0, 103.0, 108.0, 124.00]
    r_outer = r_barb + [7.50, 7.50, 12.00, 12.00,  9.50,  9.50,  9.50,  7.20,  6.90,   7.20]

    x_inner = [0.00, 22.00] + x_fillet + [45.00, 65.00, 93.00, 103.00, 108.00, 124.00]
    r_inner = [4.75,  4.75] + r_fillet_pts + [2.50,  5.75,  5.75,   4.40,   4.40,   5.31]

    poly_x = x_outer + x_inner[::-1]
    poly_r_top = r_outer + r_inner[::-1]
    poly_r_bot = [-r for r in poly_r_top]

    fig, (ax, ax_sec) = plt.subplots(
        1, 2, figsize=(11.69, 8.27),
        gridspec_kw={'width_ratios': [3.4, 1.0]}
    )

    ax.fill(poly_x, poly_r_top, facecolor='#5DADE2', edgecolor='#1B4F72',
            linewidth=1.3, alpha=0.9, label='Корпус сопла (верх)')
    ax.fill(poly_x, poly_r_bot, facecolor='#D6EAF8', edgecolor='#2874A6',
            linewidth=1.0, hatch='///', alpha=0.75, label='Осевой разрез (низ)')
    ax.axhline(0, color='#C0392B', linestyle='-.', linewidth=1.0, label='Ось симметрии X')

    for sign in [1, -1]:
        y_rec = 5.8 if sign == 1 else -9.8
        ax.add_patch(patches.Rectangle((35.5, y_rec), 10.0, 4.0,
                                       facecolor='#FADBD8', edgecolor='#C0392B', linewidth=0.9))

    x_air, y_air_base, y_air_tip = 40.5, 12.0, 28.0
    air_barb_l = [
        (x_air - 3.8, 9.8), (x_air - 3.8, y_air_tip),
        (x_air - 5.0, y_air_tip), (x_air - 5.85, y_air_tip - 1.5),
        (x_air - 5.85, y_air_tip - 3.5), (x_air - 6.3, y_air_tip - 6.5), (x_air - 5.85, y_air_tip - 6.5),
        (x_air - 5.85, y_air_tip - 9.0), (x_air - 6.3, y_air_tip - 12.0), (x_air - 5.85, y_air_tip - 12.0),
        (x_air - 5.85, y_air_base), (x_air - 3.8, 9.8)
    ]
    air_barb_r = [(2 * x_air - x, r) for (x, r) in air_barb_l]
    ax.fill([p[0] for p in air_barb_l], [p[1] for p in air_barb_l], facecolor='#5DADE2', edgecolor='#1B4F72', lw=1.0)
    ax.fill([p[0] for p in air_barb_r], [p[1] for p in air_barb_r], facecolor='#5DADE2', edgecolor='#1B4F72', lw=1.0)
    ax.add_patch(patches.Rectangle((x_air - 3.8, 9.8), 7.6, y_air_tip - 9.8, facecolor='#FADBD8', edgecolor='none', zorder=1))

    for x_in_throat in [36.8, 41.5]:
        x_in_rec = x_in_throat - 1.5
        ax.plot([x_in_rec, x_in_throat], [5.8, 2.50], color='#C0392B', linestyle='--', linewidth=1.4)
        ax.plot([x_in_rec, x_in_throat], [-5.8, -2.50], color='#C0392B', linestyle='--', linewidth=1.4)
        ax.plot(x_in_throat, 2.50, 'ro', markersize=2.8)
        ax.plot(x_in_throat, -2.50, 'ro', markersize=2.8)

    ax.plot([40.5, 40.5], [-15.5, 15.5], color='#1F2937', linestyle='--', linewidth=0.9)
    ax.text(40.5, -16.0, 'А', ha='center', va='top', fontsize=8.5, fontweight='bold', color='#1F2937')

    arrow_props = dict(arrowstyle='->', color='#2C3E50', lw=0.9, connectionstyle='arc3,rad=0.04')
    red_arrow = dict(arrowstyle='->', color='#C0392B', lw=1.0)

    ax.annotate('Вход воды: ерш 1/2" (Ø 13,2 / 14,4)\nпроход Ø 9,50 мм (0,75 атм, ~23,5 л/мин | ~42 Вт)',
                xy=(11.7, 7.2), xytext=(-4, 21.5),
                arrowprops=arrow_props, fontsize=7.5, fontweight='bold', color='#1B4F72')
    ax.annotate('Подача воздуха: ерш под шланг Ø 11,5 мм\nпроход Ø 7,6 мм -> ресивер Ø 19,6/11,6 мм',
                xy=(46.35, 22.0), xytext=(53, 27.5),
                arrowprops=red_arrow, fontsize=7.5, fontweight='bold', color='#922B21')
    ax.annotate('Вакуумное горло Ø 5,00 мм (P ≈ 0,15 атм)\n24 накл. тангенц. отв. Ø 0,85 мм (S = 13,6 мм²)\nПодсос ~52 л/мин (эжекция 2,2:1)',
                xy=(41.5, 2.50), xytext=(49, 16.5),
                arrowprops=red_arrow, fontsize=7.2, fontweight='bold', color='#922B21')
    ax.annotate('Диффузор 14° (L = 20 мм)\n+ Камера теплообмена Ø 11,5 мм',
                xy=(79, 9.50), xytext=(69, 12.2),
                arrowprops=arrow_props, fontsize=7.2, color='#1F2937')
    ax.annotate('Удлинённое сопло Лаваля (6,5°, L = 16 мм)\nгорло Ø 8,80 → вых. Ø 10,62 мм',
                xy=(114.0, 7.00), xytext=(91, 19.5),
                arrowprops=arrow_props, fontsize=7.5, fontweight='bold', color='#145A32')

    ax.annotate('', xy=(128.5, 5.31), xytext=(128.5, -5.31), arrowprops=dict(arrowstyle='<->', color='#1F2937', lw=0.8))
    ax.text(130.0, 0, 'Ø 10,62\nвнутр.', va='center', fontsize=7, fontweight='bold', color='#1F2937')
    ax.annotate('', xy=(143.0, 7.20), xytext=(143.0, -7.20), arrowprops=dict(arrowstyle='<->', color='#1B4F72', lw=0.8))
    ax.text(144.5, 0, 'Ø 14,40\nнар.', va='center', fontsize=7, color='#1B4F72')

    dim_y1, dim_y2 = -21.0, -27.5
    segments = [
        (0.00, 22.00, -5.60, '22'), (22.00, 35.00, -7.50, '13'),
        (35.00, 45.00, -12.00, '10'), (45.00, 65.00, -12.00, '20'),
        (65.00, 93.00, -9.50, '28'), (93.00, 103.00, -9.50, '10'),
        (103.00, 108.00, -7.20, '5'), (108.00, 124.00, -6.90, '16')
    ]
    for x1, x2, r_start, label in segments:
        ax.plot([x1, x1], [r_start, dim_y1 - 1.0], color='#95A5A6', linestyle=':', linewidth=0.6)
        ax.annotate('', xy=(x1, dim_y1), xytext=(x2, dim_y1), arrowprops=dict(arrowstyle='<->', color='#2C3E50', lw=0.7))
        ax.text((x1 + x2) / 2, dim_y1 + 0.6, label, ha='center', va='bottom', fontsize=6.8, color='#2C3E50')

    ax.annotate('', xy=(0.00, dim_y2), xytext=(124.00, dim_y2), arrowprops=dict(arrowstyle='<->', color='#1B4F72', lw=1.0))
    ax.text(62.0, dim_y2 + 0.7, 'Полная длина сопла Лаваля (режим макс. эжекции воздуха): L = 124,00 мм',
            ha='center', va='bottom', fontsize=7.8, fontweight='bold', color='#1B4F72')

    ax.set_aspect('equal')
    ax.set_xlim(-6, 158)
    ax.set_ylim(-31, 33)
    ax.set_xlabel('Координата X вдоль оси сопла (мм)', fontsize=8.5, fontweight='bold', color='#1F2937')
    ax.set_ylabel('Радиус R (мм)', fontsize=8.5, fontweight='bold', color='#1F2937')
    ax.set_title('Чертёж 1. Гибридное двухфазное сопло Лаваля 1/2" с тангенциальной аэрацией',
                 fontsize=9.5, fontweight='bold', color='#1B4F72', pad=10)
    ax.grid(True, linestyle='--', alpha=0.35, color='#BDC3C7')
    ax.legend(loc='lower right', fontsize=7, framealpha=0.95)

    theta = np.linspace(0, 2 * np.pi, 200)
    R_outer_sec, R_rec_out, R_rec_in, R_throat_sec = 12.00, 9.80, 5.80, 2.50
    ax_sec.fill(R_outer_sec * np.cos(theta), R_outer_sec * np.sin(theta), facecolor='#D6EAF8', edgecolor='#1B4F72', lw=1.2, hatch='///')
    ax_sec.fill(R_rec_out * np.cos(theta), R_rec_out * np.sin(theta), facecolor='#FADBD8', edgecolor='#C0392B', lw=0.9)
    ax_sec.fill(R_rec_in * np.cos(theta), R_rec_in * np.sin(theta), facecolor='#D6EAF8', edgecolor='#1B4F72', lw=1.2, hatch='///')
    ax_sec.fill(R_throat_sec * np.cos(theta), R_throat_sec * np.sin(theta), facecolor='white', edgecolor='#1B4F72', lw=1.2)
    ax_sec.axhline(0, color='#C0392B', linestyle='-.', linewidth=0.8)
    ax_sec.axvline(0, color='#C0392B', linestyle='-.', linewidth=0.8)

    r_tan = R_throat_sec - 0.42
    for i in range(12):
        ang = np.radians(i * 30)
        x0, y0 = r_tan * np.cos(ang), r_tan * np.sin(ang)
        tx, ty = -np.sin(ang), np.cos(ang)
        L_chord = np.sqrt(R_rec_in**2 - r_tan**2)
        x1, y1 = x0 + tx * L_chord, y0 + ty * L_chord
        ax_sec.plot([x0, x1], [y0, y1], color='#C0392B', linewidth=1.5)

    ax_sec.set_aspect('equal')
    ax_sec.set_xlim(-15, 15)
    ax_sec.set_ylim(-18, 18)
    ax_sec.set_title('Разрез А-А (М 2:1)\n12 отв. в ряду (24 всего)', fontsize=8.8, fontweight='bold', color='#1B4F72', pad=10)
    ax_sec.text(0, -14.8, '12 тангенц. отв. Ø 0,85 мм в ряду\n(2 ряда = 24 отв., наклон 25°)', ha='center', va='center', fontsize=7, color='#922B21', fontweight='bold')
    ax_sec.axis('off')

    fig.subplots_adjust(left=0.05, right=0.98, top=0.90, bottom=0.10, wspace=0.12)
    pdf.savefig(fig)
    plt.close(fig)

    # =========================================================================
    # СТРАНИЦА 2: ТЕХНИЧЕСКОЕ ОПИСАНИЕ И ТАБЛИЦА ПАРАМЕТРОВ (A4 КНИЖНЫЙ)
    # =========================================================================
    fig_txt = plt.figure(figsize=(8.27, 11.69))
    ax_t = fig_txt.add_axes([0.07, 0.05, 0.86, 0.90])
    ax_t.axis('off')

    ax_t.text(0.0, 0.98, 'ТЕХНИЧЕСКОЕ ОПИСАНИЕ И РАСЧЁТНЫЕ ПАРАМЕТРЫ',
              fontsize=13, fontweight='bold', color='#1B4F72', va='top')
    ax_t.text(0.0, 0.955, 'Гибридное двухфазное сопло Лаваля 1/2" с тангенциальной аэрацией (L = 124,00 мм)',
              fontsize=9.5, color='#34495E', va='top')
    ax_t.plot([0.0, 1.0], [0.94, 0.94], color='#1B4F72', lw=1.5)

    # Раздел 1
    y = 0.92
    ax_t.text(0.0, y, '1. Назначение и принцип работы устройства', fontsize=10.5, fontweight='bold', color='#1B4F72', va='top')
    desc_text = (
        'Устройство представляет собой двухступенчатый струйно-кавитационный эжектор с выходным профилем сопла Лаваля,\n'
        'оптимизированный для работы в режиме максимальной эжекции воздуха (коэффициент инжекции 2,1–2,3) при пониженном\n'
        'напоре водяного насоса (0,75 атм изб.) и минимальной затрачиваемой гидравлической мощности (~42 Вт).\n\n'
        '• Ступень 1 (Разгон и вакуумирование): Вода поступает через ерш 1/2" (внутр. Ø 9,50 мм) и плавно ускоряется в конфузоре\n'
        '  со скруглением R = 14 мм до горловины Ø 5,00 мм. Скорость потока возрастает до ~20 м/с, формируя зону глубокого\n'
        '  разрежения (P ≈ 0,12–0,18 атм абс.) в начале цилиндрического участка X = 35..45 мм.\n'
        '• Ступень 2 (Тангенциальная микроаэрация): Из кольцевого ресивера (Ø 19,6 / 11,6 мм) атмосферный воздух через 24 наклонных\n'
        '  тангенциальных канала Ø 0,85 мм (2 ряда по 12 отверстий, наклон 25° по потоку) втягивается в горловину. Закрутка\n'
        '  потока и сдвиговые напряжения дробят воздух на микропузырьки, обеспечивая быстрый изотермический теплообмен с водой.\n'
        '• Ступень 3 (Гомогенизация и расширение Лаваля): В диффузоре 14° и камере Ø 11,50 мм (L = 28 мм) пузырьки выравнивают\n'
        '  температуру с жидкостью. Далее водовоздушная смесь проходит второе критическое горло Ø 8,80 мм и плавно расширяется\n'
        '  в удлинённом раструбе Лаваля (угол 6,5°, L = 16,0 мм) до выходного среза Ø 10,62 мм без отрыва потока.'
    )
    ax_t.text(0.0, y - 0.025, desc_text, fontsize=8.2, color='#1F2937', va='top', linespacing=1.35)

    # Раздел 2: Таблица геометрии
    y = 0.64
    ax_t.text(0.0, y, '2. Таблица геометрических участков проточной части (координата X от входного торца)',
              fontsize=10.5, fontweight='bold', color='#1B4F72', va='top')

    col_labels = ['№', 'Наименование участка', 'X нач–кон (мм)', 'Длина L (мм)', 'Ø внутр. (мм)', 'Ø наруж. (мм)']
    table_data = [
        ['1', 'Входной ерш под шланг 1/2"', '0,0 – 22,0', '22,0', '9,50', '13,2 / 14,4'],
        ['2', 'Конфузор 1 (со скруглением R14)', '22,0 – 35,0', '13,0', '9,50 → 5,00', '15,0 → 24,0'],
        ['3', 'Кавитационная горловина + ввод воздуха', '35,0 – 45,0', '10,0', '5,00', '24,00'],
        ['4', 'Диффузор первичного смешения (14°)', '45,0 – 65,0', '20,0', '5,00 → 11,50', '24,0 → 19,0'],
        ['5', 'Камера гомогенизации и теплообмена', '65,0 – 93,0', '28,0', '11,50', '19,00'],
        ['6', 'Конфузор 2 (подвод к горлу Лаваля)', '93,0 – 103,0', '10,0', '11,50 → 8,80', '19,0 → 14,4'],
        ['7', 'Критическое горло сопла Лаваля', '103,0 – 108,0', '5,0', '8,80', '14,4 → 13,8'],
        ['8', 'Удлинённый выходной раструб Лаваля (6,5°)', '108,0 – 124,0', '16,0', '8,80 → 10,62', '13,8 → 14,4']
    ]

    tbl = ax_t.table(
        cellText=table_data,
        colLabels=col_labels,
        loc='upper left',
        bbox=[0.0, 0.36, 1.0, 0.255],
        cellLoc='center',
        colWidths=[0.05, 0.41, 0.14, 0.12, 0.14, 0.14]
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(7.6)
    for (row, col), cell in tbl.get_celld().items():
        cell.set_edgecolor('#BDC3C7')
        if row == 0:
            cell.set_facecolor('#1B4F72')
            cell.get_text().set_color('white')
            cell.get_text().set_weight('bold')
        elif row % 2 == 1:
            cell.set_facecolor('#F4F6F7')
        if col == 1 and row > 0:
            cell.get_text().set_ha('left')

    # Раздел 3: Расчётные показатели и рекомендации по изготовлению
    y = 0.33
    ax_t.text(0.0, y, '3. Расчётные рабочие параметры и требования к изготовлению',
              fontsize=10.5, fontweight='bold', color='#1B4F72', va='top')

    specs_text = (
        '• Рабочее давление воды на входе: 0,75 атм изб. (порог начала эжекции воздуха — от 0,18 атм изб.).\n'
        '• Расход воды / гидравлическая мощность насоса: ~23,5 л/мин (0,392 кг/с) | ~42,0 Вт.\n'
        '• Подсос атмосферного воздуха (при P_атм = 1,0 атм): ~50–55 л/мин (объёмное газосодержание на выходе α ≈ 68–70%).\n'
        '• Параметры аэрационного узла: 24 отверстия Ø 0,85 мм (суммарная площадь S = 13,6 мм²), расположение — 2 ряда по 12 шт.\n'
        '  в сечениях X = 36,8 мм и X = 41,5 мм, касательно к окружности Ø 4,16 мм с осевым наклоном 25° в сторону выхода.\n'
        '• Материал и технология изготовления:\n'
        '  1) Фотополимерная 3D-печать (SLA/DLP) или FDM с толщиной слоя 0,05–0,10 мм (материал PETG / ABS / инженерная смола)\n'
        '     с последующей промывкой 24 каналов Ø 0,85 мм сверлом или калиброванной проволокой.\n'
        '  2) Токарно-фрезерная обработка на ЧПУ из латуни ЛС59-1, нержавеющей стали AISI 304 или полиацеталя (POM-C)\n'
        '     (рекомендуется выполнить корпус разборным по плоскости X = 45,0 мм на резьбе М20×1 с уплотнительным кольцом\n'
        '     для удобного сверления 24 наклонных отверстий Ø 0,85 мм и доступа в кольцевой ресивер).'
    )
    ax_t.text(0.0, y - 0.025, specs_text, fontsize=8.1, color='#1F2937', va='top', linespacing=1.38)

    # Нижний колонтитул
    ax_t.plot([0.0, 1.0], [0.032, 0.032], color='#BDC3C7', lw=0.8)
    ax_t.text(0.0, 0.015, 'Документ сформирован автоматически | Все размеры указаны в миллиметрах (мм)',
              fontsize=7.5, color='#7F8C8D')
    ax_t.text(1.0, 0.015, 'Лист 2 из 2', fontsize=7.5, color='#7F8C8D', ha='right')

    pdf.savefig(fig_txt)
    plt.close(fig_txt)

print('Файл pasport_sopla_lavalya.pdf успешно сохранён.')
