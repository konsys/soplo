import struct
import numpy as np


def write_binary_stl(filename, triangles, header_text):
    with open(filename, 'wb') as f:
        header = header_text.encode('ascii', errors='ignore')[:80]
        header = header + b'\0' * (80 - len(header))
        f.write(header)
        f.write(struct.pack('<I', len(triangles)))
        for p1, p2, p3 in triangles:
            v1 = np.array(p1, dtype=np.float32)
            v2 = np.array(p2, dtype=np.float32)
            v3 = np.array(p3, dtype=np.float32)
            normal = np.cross(v2 - v1, v3 - v1)
            norm = np.linalg.norm(normal)
            if norm > 0:
                normal /= norm
            f.write(struct.pack('<3f', *normal))
            f.write(struct.pack('<3f', *v1))
            f.write(struct.pack('<3f', *v2))
            f.write(struct.pack('<3f', *v3))
            f.write(struct.pack('<H', 0))


def thread_radius_offset(angle, pos, pitch, depth):
    phase = ((pos / pitch) - (angle / (2.0 * np.pi))) % 1.0
    wave = 1.0 - abs(2.0 * phase - 1.0)
    return -depth * (1.0 - wave)


def build_verified_30deg_body(filename='ejector_body_30deg_watertight.stl'):
    n_theta = 160
    thetas = np.linspace(0, 2 * np.pi, n_theta, endpoint=False)
    wall = 2.0
    r_throat = 2.70
    l_diff = 100.0
    half_angle_rad = np.deg2rad(2.5)
    r_diff_end = r_throat + l_diff * np.tan(half_angle_rad)

    z_plenum_start = 12.2
    z_confuser_start = 34.0
    z_confuser_end = 42.0
    z_throat_end = 50.0
    z_diff_end = z_throat_end + l_diff

    r_plenum_out = 6.50 + wall  # 8.50 мм (единый внешний радиус нижней части)

    profile = [
        (0.0, 6.15, r_plenum_out),
        (12.0, 6.15, r_plenum_out),
        (z_plenum_start, 6.50, r_plenum_out),
        (z_confuser_start, 6.50, r_plenum_out),
        (z_confuser_end, r_throat, r_throat + wall),
        (z_throat_end, r_throat, r_throat + wall),
        (
            z_diff_end - 0.6,
            r_diff_end - 0.6 * np.tan(half_angle_rad),
            r_diff_end - 0.6 * np.tan(half_angle_rad) + wall,
        ),
        (z_diff_end, r_diff_end, r_diff_end + wall - 0.4),
    ]

    def get_main_radii(z):
        if z <= profile[0][0]:
            return profile[0][1], profile[0][2]
        if z >= profile[-1][0]:
            return profile[-1][1], profile[-1][2]
        for k in range(len(profile) - 1):
            z0, ri0, ro0 = profile[k]
            z1, ri1, ro1 = profile[k + 1]
            if z0 <= z <= z1:
                t = (z - z0) / (z1 - z0) if z1 > z0 else 0.0
                return ri0 + t * (ri1 - ri0), ro0 + t * (ro1 - ro0)
        return profile[-1][1], profile[-1][2]

    # Координатная система бокового патрубка (30 градусов)
    alpha = np.deg2rad(30.0)
    u = np.array([np.sin(alpha), 0.0, -np.cos(alpha)])
    v = np.array([0.0, 1.0, 0.0])
    w = np.array([np.cos(alpha), 0.0, np.sin(alpha)])
    origin_side = np.array([0.0, 0.0, 31.0])

    r_inlet_bore = 3.80
    r_inlet_base = 5.50
    r_inlet_barb = 6.00

    side_outer_profile = [
        (6.0, r_inlet_base),
        (24.5, r_inlet_base),
        (24.7, r_inlet_barb),
        (27.6, r_inlet_base),
        (30.5, r_inlet_base),
        (30.7, r_inlet_barb),
        (33.6, r_inlet_base),
        (37.5, r_inlet_base),
        (39.0, 5.10),
    ]

    def find_exact_s_intersection(theta_ray, r_branch, use_outer_main):
        dir_rad = np.cos(theta_ray) * v + np.sin(theta_ray) * w
        lo, hi = 5.0, 25.0
        for _ in range(45):
            mid = 0.5 * (lo + hi)
            pt = origin_side + mid * u + r_branch * dir_rad
            r_m = np.hypot(pt[0], pt[1])
            ri_m, ro_m = get_main_radii(pt[2])
            target = ro_m if use_outer_main else ri_m
            if r_m < target:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    # 1. Вычисляем точные 3D-точки контуров врезки (внешнего и внутреннего)
    s_start_outer = [find_exact_s_intersection(t, r_inlet_base, True) for t in thetas]
    s_start_inner = [find_exact_s_intersection(t, r_inlet_bore, False) for t in thetas]

    loop_outer = np.array([
        origin_side + s_start_outer[j] * u + r_inlet_base * (np.cos(thetas[j]) * v + np.sin(thetas[j]) * w)
        for j in range(n_theta)
    ])
    loop_inner = np.array([
        origin_side + s_start_inner[j] * u + r_inlet_bore * (np.cos(thetas[j]) * v + np.sin(thetas[j]) * w)
        for j in range(n_theta)
    ])

    # Переводим контур врезки в полярную развёртку (Y, Z) вокруг центра отверстия
    def get_hole_mask_and_boundary(loop_pts):
        yc = np.mean(loop_pts[:, 1])
        zc = np.mean(loop_pts[:, 2])
        ang_loop = np.arctan2(loop_pts[:, 2] - zc, loop_pts[:, 1] - yc)
        order = np.argsort(ang_loop)
        ang_sorted = ang_loop[order]
        pts_sorted = loop_pts[order]

        ang_ext = np.concatenate([ang_sorted - 2 * np.pi, ang_sorted, ang_sorted + 2 * np.pi])
        pts_ext = np.vstack([pts_sorted, pts_sorted, pts_sorted])

        def is_inside(x, y, z):
            if x <= 0:
                return False
            ang = np.arctan2(z - zc, y - yc)
            pt_b = np.array([
                np.interp(ang, ang_ext, pts_ext[:, 0]),
                np.interp(ang, ang_ext, pts_ext[:, 1]),
                np.interp(ang, ang_ext, pts_ext[:, 2]),
            ])
            r_pt = np.hypot(y - yc, z - zc)
            r_b = np.hypot(pt_b[1] - yc, pt_b[2] - zc)
            return r_pt < r_b

        return is_inside, yc, zc

    # Сетка по Z от 12.0 до 150.0 мм
    z_grid = np.concatenate([
        np.linspace(12.0, 44.0, 129),
        np.linspace(44.0, 150.0, 72)[1:]
    ])

    triangles = []

    def add_tri(p1, p2, p3):
        v1, v2, v3 = np.array(p1), np.array(p2), np.array(p3)
        if np.linalg.norm(np.cross(v2 - v1, v3 - v1)) > 1e-11:
            triangles.append((p1, p2, p3))

    def add_quad(p1, p2, p3, p4):
        add_tri(p1, p2, p3)
        add_tri(p1, p3, p4)

    # Построение стенки основного корпуса с непрерывной сшивкой контура врезки
    def build_main_wall_with_snapped_hole(z_vals, loop_pts, is_outer):
        inside_fn, yc, zc = get_hole_mask_and_boundary(loop_pts)
        nz = len(z_vals)
        grid_pts = [[None] * n_theta for _ in range(nz)]
        grid_in = np.zeros((nz, n_theta), dtype=bool)

        for i, z in enumerate(z_vals):
            ri, ro = get_main_radii(z)
            r = ro if is_outer else ri
            for j, t in enumerate(thetas):
                x, y = r * np.cos(t), r * np.sin(t)
                grid_pts[i][j] = (x, y, z)
                grid_in[i][j] = inside_fn(x, y, z)

        snapped_pts = [row[:] for row in grid_pts]
        boundary_nodes = []
        for i in range(nz):
            for j in range(n_theta):
                if not grid_in[i][j]:
                    continue
                neighbors = [
                    (max(0, i - 1), j), (min(nz - 1, i + 1), j),
                    (i, (j - 1) % n_theta), (i, (j + 1) % n_theta),
                    (max(0, i - 1), (j - 1) % n_theta), (max(0, i - 1), (j + 1) % n_theta),
                    (min(nz - 1, i + 1), (j - 1) % n_theta), (min(nz - 1, i + 1), (j + 1) % n_theta),
                ]
                if any(not grid_in[ni][nj] for ni, nj in neighbors):
                    _, y, z = grid_pts[i][j]
                    ang = np.arctan2(z - zc, y - yc)
                    boundary_nodes.append((ang, i, j))

        boundary_nodes.sort(key=lambda item: item[0])
        ang_loop = np.arctan2(loop_pts[:, 2] - zc, loop_pts[:, 1] - yc)
        node_to_loop_idx = {}
        for ang, i, j in boundary_nodes:
            idx = int(np.argmin(np.abs(np.angle(np.exp(1j * (ang_loop - ang))))))
            snapped_pts[i][j] = tuple(loop_pts[idx])
            node_to_loop_idx[(i, j)] = idx

        for i in range(nz - 1):
            for j in range(n_theta):
                jn = (j + 1) % n_theta
                in_flags = [grid_in[i][j], grid_in[i][jn], grid_in[i + 1][jn], grid_in[i + 1][j]]
                if all(in_flags):
                    continue
                p00 = snapped_pts[i][j]
                p10 = snapped_pts[i][jn]
                p11 = snapped_pts[i + 1][jn]
                p01 = snapped_pts[i + 1][j]
                if is_outer:
                    add_quad(p00, p10, p11, p01)
                else:
                    add_quad(p00, p01, p11, p10)

        # Заполняем пропущенные вершины контура врезки, чтобы не оставалось открытых ребер
        unique_indices = sorted(set(node_to_loop_idx.values()))
        m = len(unique_indices)
        for k in range(m):
            idx_a = unique_indices[k]
            idx_b = unique_indices[(k + 1) % m]
            step = (idx_b - idx_a) % n_theta
            if 1 < step < n_theta // 2:
                anchor = None
                for (ni, nj), l_idx in node_to_loop_idx.items():
                    if l_idx == idx_a:
                        anchor = snapped_pts[ni][nj]
                        break
                if anchor is not None:
                    for s_step in range(step):
                        c0 = tuple(loop_pts[(idx_a + s_step) % n_theta])
                        c1 = tuple(loop_pts[(idx_a + s_step + 1) % n_theta])
                        if is_outer:
                            add_tri(anchor, c0, c1)
                        else:
                            add_tri(anchor, c1, c0)

    # 1. Внешняя стенка основного корпуса (Z = 0 .. 150 мм)
    z_outer_full = np.concatenate([np.linspace(0.0, 12.0, 49)[:-1], z_grid])
    build_main_wall_with_snapped_hole(z_outer_full, loop_outer, is_outer=True)

    # 2. Внутренняя резьба M12x1.5 (Z = 0 .. 12 мм)
    pitch = 1.5
    thread_depth = 0.75
    r_thread_major = 6.15
    z_th = np.linspace(0.0, 12.0, 96)
    for i in range(len(z_th) - 1):
        z0, z1 = z_th[i], z_th[i + 1]
        for j in range(n_theta):
            jn = (j + 1) % n_theta
            t0, t1 = thetas[j], thetas[jn]
            r00 = r_thread_major + thread_radius_offset(t0, z0, pitch, thread_depth)
            r10 = r_thread_major + thread_radius_offset(t1, z0, pitch, thread_depth)
            r11 = r_thread_major + thread_radius_offset(t1, z1, pitch, thread_depth)
            r01 = r_thread_major + thread_radius_offset(t0, z1, pitch, thread_depth)
            add_quad(
                (r00 * np.cos(t0), r00 * np.sin(t0), z0),
                (r01 * np.cos(t0), r01 * np.sin(t0), z1),
                (r11 * np.cos(t1), r11 * np.sin(t1), z1),
                (r10 * np.cos(t1), r10 * np.sin(t1), z0),
            )

    # 3. Внутренняя стенка основного корпуса (Z = 12 .. 150 мм)
    build_main_wall_with_snapped_hole(z_grid, loop_inner, is_outer=False)

    # Нижний и верхний торцы основного корпуса
    ro_bot = 6.15 + wall
    for j in range(n_theta):
        jn = (j + 1) % n_theta
        t0, t1 = thetas[j], thetas[jn]
        ri0 = r_thread_major + thread_radius_offset(t0, 0.0, pitch, thread_depth)
        ri1 = r_thread_major + thread_radius_offset(t1, 0.0, pitch, thread_depth)
        add_quad(
            (ri0 * np.cos(t0), ri0 * np.sin(t0), 0.0),
            (ro_bot * np.cos(t0), ro_bot * np.sin(t0), 0.0),
            (ro_bot * np.cos(t1), ro_bot * np.sin(t1), 0.0),
            (ri1 * np.cos(t1), ri1 * np.sin(t1), 0.0),
        )

    z_top, ri_top, ro_top = profile[-1]
    for j in range(n_theta):
        jn = (j + 1) % n_theta
        t0, t1 = thetas[j], thetas[jn]
        add_quad(
            (ri_top * np.cos(t0), ri_top * np.sin(t0), z_top),
            (ri_top * np.cos(t1), ri_top * np.sin(t1), z_top),
            (ro_top * np.cos(t1), ro_top * np.sin(t1), z_top),
            (ro_top * np.cos(t0), ro_top * np.sin(t0), z_top),
        )

    # 4. Внешняя стенка бокового патрубка (непрерывный переход от loop_outer к ершам)
    s_bridge = 22.0
    n_bridge = 24
    bridge_rings = []
    for k in range(n_bridge + 1):
        alpha_b = k / n_bridge
        ring = []
        for j in range(n_theta):
            s_curr = (1.0 - alpha_b) * s_start_outer[j] + alpha_b * s_bridge
            pt = origin_side + s_curr * u + r_inlet_base * (np.cos(thetas[j]) * v + np.sin(thetas[j]) * w)
            ring.append(tuple(pt))
        bridge_rings.append(ring)

    for k in range(n_bridge):
        for j in range(n_theta):
            jn = (j + 1) % n_theta
            add_quad(bridge_rings[k][j], bridge_rings[k][jn], bridge_rings[k + 1][jn], bridge_rings[k + 1][j])

    tail_profile = [(s_bridge, r_inlet_base)] + [p for p in side_outer_profile if p[0] > s_bridge]
    for i in range(len(tail_profile) - 1):
        s0, ro0 = tail_profile[i]
        s1, ro1 = tail_profile[i + 1]
        for j in range(n_theta):
            jn = (j + 1) % n_theta
            t0, t1 = thetas[j], thetas[jn]
            p00 = origin_side + s0 * u + ro0 * (np.cos(t0) * v + np.sin(t0) * w)
            p10 = origin_side + s0 * u + ro0 * (np.cos(t1) * v + np.sin(t1) * w)
            p11 = origin_side + s1 * u + ro1 * (np.cos(t1) * v + np.sin(t1) * w)
            p01 = origin_side + s1 * u + ro1 * (np.cos(t0) * v + np.sin(t0) * w)
            add_quad(tuple(p00), tuple(p10), tuple(p11), tuple(p01))

    # 5. Внутренний канал бокового патрубка (непрерывно от loop_inner до s = 39.0 мм)
    s_end = 39.0
    n_in_steps = 40
    in_rings = []
    for k in range(n_in_steps + 1):
        alpha_i = k / n_in_steps
        ring = []
        for j in range(n_theta):
            s_curr = (1.0 - alpha_i) * s_start_inner[j] + alpha_i * s_end
            pt = origin_side + s_curr * u + r_inlet_bore * (np.cos(thetas[j]) * v + np.sin(thetas[j]) * w)
            ring.append(tuple(pt))
        in_rings.append(ring)

    for k in range(n_in_steps):
        for j in range(n_theta):
            jn = (j + 1) % n_theta
            add_quad(in_rings[k][j], in_rings[k + 1][j], in_rings[k + 1][jn], in_rings[k][jn])

    # 6. Торцевая крышка на конце бокового патрубка (s = 39.0 мм)
    ro_end = 5.10
    for j in range(n_theta):
        jn = (j + 1) % n_theta
        t0, t1 = thetas[j], thetas[jn]
        pi0 = origin_side + s_end * u + r_inlet_bore * (np.cos(t0) * v + np.sin(t0) * w)
        pi1 = origin_side + s_end * u + r_inlet_bore * (np.cos(t1) * v + np.sin(t1) * w)
        po1 = origin_side + s_end * u + ro_end * (np.cos(t1) * v + np.sin(t1) * w)
        po0 = origin_side + s_end * u + ro_end * (np.cos(t0) * v + np.sin(t0) * w)
        add_quad(tuple(pi0), tuple(pi1), tuple(po1), tuple(po0))

    write_binary_stl(filename, triangles, 'Ejector Body 30deg Watertight')
    return triangles


def verify_triangles(triangles):
    tris = np.array(triangles, dtype=np.float64)
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    cross = np.cross(v1 - v0, v2 - v0)
    areas = 0.5 * np.linalg.norm(cross, axis=1)
    signed_vol = np.sum(np.einsum('ij,ij->i', v0, cross)) / 6.0

    verts = np.round(tris, decimals=5)
    edges = np.concatenate([
        verts[:, [0, 1]],
        verts[:, [1, 2]],
        verts[:, [2, 0]]
    ], axis=0)

    swap = (
        (edges[:, 0, 0] > edges[:, 1, 0]) |
        ((edges[:, 0, 0] == edges[:, 1, 0]) & (edges[:, 0, 1] > edges[:, 1, 1])) |
        ((edges[:, 0, 0] == edges[:, 1, 0]) & (edges[:, 0, 1] == edges[:, 1, 1]) & (edges[:, 0, 2] > edges[:, 1, 2]))
    )
    edges[swap] = edges[swap][:, ::-1]
    _, counts = np.unique(edges.reshape(-1, 6), axis=0, return_counts=True)

    print(f"Total triangles: {len(tris)}")
    print(f"Degenerate triangles: {np.sum(areas <= 1e-11)}")
    print(f"Open (boundary) edges: {np.sum(counts == 1)}")
    print(f"Non-manifold edges: {np.sum(counts > 2)}")
    print(f"Signed mesh volume: {signed_vol / 1000.0:.3f} cm^3")


if __name__ == '__main__':
    tris = build_verified_30deg_body('ejector_body_30deg_watertight.stl')
    verify_triangles(tris)
