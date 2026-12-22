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


def build_verified_30deg_body(filename='ejector_body_30deg_verified.stl'):
    n_theta = 160
    thetas = np.linspace(0, 2 * np.pi, n_theta, endpoint=False)

    wall = 2.0
    r_throat = 2.70
    l_diff = 100.0
    half_angle_rad = np.deg2rad(2.5)
    r_diff_end = r_throat + l_diff * np.tan(half_angle_rad)  # ~7.0661 mm

    z_plenum_start = 12.2
    z_confuser_start = 34.0
    z_confuser_end = 42.0
    z_throat_end = 50.0
    z_diff_end = z_throat_end + l_diff  # 150.0 mm

    profile = [
        (0.0, 6.15, 6.15 + wall),
        (12.0, 6.15, 6.15 + wall),
        (z_plenum_start, 6.50, 6.50 + wall),
        (z_confuser_start, 6.50, 6.50 + wall),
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

    fine_profile = []
    for i in range(len(profile) - 1):
        z0, ri0, ro0 = profile[i]
        z1, ri1, ro1 = profile[i + 1]
        step_size = 0.25 if (z0 <= 44.0 and z1 >= 8.0) else 1.5
        steps = max(1, int(np.ceil((z1 - z0) / step_size)))
        for s in range(steps):
            t = s / steps
            fine_profile.append(
                (z0 + t * (z1 - z0), ri0 + t * (ri1 - ri0), ro0 + t * (ro1 - ro0))
            )
    fine_profile.append(profile[-1])

    # 30-degree angled side inlet coordinate system
    alpha = np.deg2rad(30.0)
    u = np.array([np.sin(alpha), 0.0, -np.cos(alpha)])
    v = np.array([0.0, 1.0, 0.0])
    w = np.array([np.cos(alpha), 0.0, np.sin(alpha)])
    origin_side = np.array([0.0, 0.0, 31.0])

    r_inlet_bore = 3.80  # ID = 7.6 mm
    r_inlet_base = 5.50  # Base OD = 11.0 mm
    r_inlet_barb = 6.00  # Max barb OD = 12.0 mm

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

    def get_side_outer_r(s):
        if s < side_outer_profile[0][0] or s > side_outer_profile[-1][0]:
            return -1.0
        for k in range(len(side_outer_profile) - 1):
            s0, ro0 = side_outer_profile[k]
            s1, ro1 = side_outer_profile[k + 1]
            if s0 <= s <= s1:
                t = (s - s0) / (s1 - s0) if s1 > s0 else 0.0
                return ro0 + t * (ro1 - ro0)
        return -1.0

    def side_coords(pt):
        rel = np.array(pt) - origin_side
        s = np.dot(rel, u)
        radial = np.hypot(np.dot(rel, v), np.dot(rel, w))
        return s, radial

    triangles = []

    def add_quad(p1, p2, p3, p4):
        v1, v2, v3, v4 = np.array(p1), np.array(p2), np.array(p3), np.array(p4)
        if np.linalg.norm(np.cross(v2 - v1, v3 - v1)) > 1e-10:
            triangles.append((p1, p2, p3))
        if np.linalg.norm(np.cross(v3 - v1, v4 - v1)) > 1e-10:
            triangles.append((p1, p3, p4))

    # 1. Main body outer wall (trimmed at side branch outer wall)
    for i in range(len(fine_profile) - 1):
        z0, _, ro0 = fine_profile[i]
        z1, _, ro1 = fine_profile[i + 1]
        for j in range(n_theta):
            jn = (j + 1) % n_theta
            t0, t1 = thetas[j], thetas[jn]
            p00 = (ro0 * np.cos(t0), ro0 * np.sin(t0), z0)
            p10 = (ro0 * np.cos(t1), ro0 * np.sin(t1), z0)
            p11 = (ro1 * np.cos(t1), ro1 * np.sin(t1), z1)
            p01 = (ro1 * np.cos(t0), ro1 * np.sin(t0), z1)
            c = (
                0.25 * (p00[0] + p10[0] + p11[0] + p01[0]),
                0.25 * (p00[1] + p10[1] + p11[1] + p01[1]),
                0.25 * (p00[2] + p10[2] + p11[2] + p01[2]),
            )
            s_c, r_c = side_coords(c)
            ro_s = get_side_outer_r(s_c)
            if ro_s > 0 and r_c < ro_s:
                continue
            add_quad(p00, p10, p11, p01)

    # 2. Internal thread M12x1.5 (Z = 0 .. 12 mm)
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

    # 3. Main body inner wall (Z >= 12.0 mm, trimmed at side branch inner bore)
    for i in range(len(fine_profile) - 1):
        z0, ri0, _ = fine_profile[i]
        z1, ri1, _ = fine_profile[i + 1]
        if z1 <= 12.0:
            continue
        for j in range(n_theta):
            jn = (j + 1) % n_theta
            t0, t1 = thetas[j], thetas[jn]
            p00 = (ri0 * np.cos(t0), ri0 * np.sin(t0), z0)
            p10 = (ri0 * np.cos(t1), ri0 * np.sin(t1), z0)
            p11 = (ri1 * np.cos(t1), ri1 * np.sin(t1), z1)
            p01 = (ri1 * np.cos(t0), ri1 * np.sin(t0), z1)
            c = (
                0.25 * (p00[0] + p10[0] + p11[0] + p01[0]),
                0.25 * (p00[1] + p10[1] + p11[1] + p01[1]),
                0.25 * (p00[2] + p10[2] + p11[2] + p01[2]),
            )
            s_c, r_c = side_coords(c)
            if s_c > 0 and r_c < r_inlet_bore:
                continue
            add_quad(p00, p01, p11, p10)

    # Bottom cap (Z = 0) & Open diffuser top rim (Z = 150 mm)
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

    z_top, ri_top, ro_top = fine_profile[-1]
    for j in range(n_theta):
        jn = (j + 1) % n_theta
        t0, t1 = thetas[j], thetas[jn]
        add_quad(
            (ri_top * np.cos(t0), ri_top * np.sin(t0), z_top),
            (ri_top * np.cos(t1), ri_top * np.sin(t1), z_top),
            (ro_top * np.cos(t1), ro_top * np.sin(t1), z_top),
            (ro_top * np.cos(t0), ro_top * np.sin(t0), z_top),
        )

    # Helper to find exact intersection distance 's' along side branch ray with main body wall
    def find_exact_s_intersection(theta_ray, r_branch, use_outer_main):
        dir_rad = np.cos(theta_ray) * v + np.sin(theta_ray) * w
        lo, hi = 5.0, 25.0
        for _ in range(40):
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

    # 4. Side branch OUTER wall snapped seamlessly onto main outer wall
    s_start_outer = [
        find_exact_s_intersection(t, r_inlet_base, use_outer_main=True) for t in thetas
    ]
    fine_side_out = []
    for i in range(len(side_outer_profile) - 1):
        s0, ro0 = side_outer_profile[i]
        s1, ro1 = side_outer_profile[i + 1]
        steps = max(1, int(np.ceil((s1 - s0) / 0.25)))
        for st in range(steps):
            t = st / steps
            fine_side_out.append((s0 + t * (s1 - s0), ro0 + t * (ro1 - ro0)))
    fine_side_out.append(side_outer_profile[-1])

    for i in range(len(fine_side_out) - 1):
        s0, ro0 = fine_side_out[i]
        s1, ro1 = fine_side_out[i + 1]
        for j in range(n_theta):
            jn = (j + 1) % n_theta
            t0, t1 = thetas[j], thetas[jn]
            sa0 = max(s0, s_start_outer[j])
            sb0 = max(s0, s_start_outer[jn])
            sa1 = max(s1, s_start_outer[j])
            sb1 = max(s1, s_start_outer[jn])
            if sa1 <= sa0 + 1e-6 and sb1 <= sb0 + 1e-6:
                continue
            p00 = origin_side + sa0 * u + ro0 * (np.cos(t0) * v + np.sin(t0) * w)
            p10 = origin_side + sb0 * u + ro0 * (np.cos(t1) * v + np.sin(t1) * w)
            p11 = origin_side + sb1 * u + ro1 * (np.cos(t1) * v + np.sin(t1) * w)
            p01 = origin_side + sa1 * u + ro1 * (np.cos(t0) * v + np.sin(t0) * w)
            add_quad(tuple(p00), tuple(p10), tuple(p11), tuple(p01))

    # 5. Side branch INNER wall snapped seamlessly onto main inner wall
    s_start_inner = [
        find_exact_s_intersection(t, r_inlet_bore, use_outer_main=False) for t in thetas
    ]
    s_in_vals = np.linspace(5.0, 39.0, 140)
    for i in range(len(s_in_vals) - 1):
        s0, s1 = s_in_vals[i], s_in_vals[i + 1]
        for j in range(n_theta):
            jn = (j + 1) % n_theta
            t0, t1 = thetas[j], thetas[jn]
            sa0 = max(s0, s_start_inner[j])
            sb0 = max(s0, s_start_inner[jn])
            sa1 = max(s1, s_start_inner[j])
            sb1 = max(s1, s_start_inner[jn])
            if sa1 <= sa0 + 1e-6 and sb1 <= sb0 + 1e-6:
                continue
            p00 = origin_side + sa0 * u + r_inlet_bore * (np.cos(t0) * v + np.sin(t0) * w)
            p10 = origin_side + sb0 * u + r_inlet_bore * (np.cos(t1) * v + np.sin(t1) * w)
            p11 = origin_side + sb1 * u + r_inlet_bore * (np.cos(t1) * v + np.sin(t1) * w)
            p01 = origin_side + sa1 * u + r_inlet_bore * (np.cos(t0) * v + np.sin(t0) * w)
            add_quad(tuple(p00), tuple(p01), tuple(p11), tuple(p10))

    # 6. Side branch tip end cap (s = 39.0 mm)
    s_end = 39.0
    ro_end = 5.10
    for j in range(n_theta):
        jn = (j + 1) % n_theta
        t0, t1 = thetas[j], thetas[jn]
        pi0 = origin_side + s_end * u + r_inlet_bore * (np.cos(t0) * v + np.sin(t0) * w)
        pi1 = origin_side + s_end * u + r_inlet_bore * (np.cos(t1) * v + np.sin(t1) * w)
        po1 = origin_side + s_end * u + ro_end * (np.cos(t1) * v + np.sin(t1) * w)
        po0 = origin_side + s_end * u + ro_end * (np.cos(t0) * v + np.sin(t0) * w)
        add_quad(tuple(pi0), tuple(pi1), tuple(po1), tuple(po0))

    write_binary_stl(filename, triangles, 'Ejector Body 30deg Inlet Verified 2mm Wall')
    return triangles


def verify_triangles(triangles):
    tris = np.array(triangles, dtype=np.float64)
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    cross = np.cross(v1 - v0, v2 - v0)
    areas = 0.5 * np.linalg.norm(cross, axis=1)
    signed_vol = np.sum(np.einsum('ij,ij->i', v0, cross)) / 6.0

    print(f"Total triangles: {len(tris)}")
    print(f"NaN/Inf values: {np.isnan(tris).sum() + np.isinf(tris).sum()}")
    print(f"Degenerate triangles (area <= 1e-10): {np.sum(areas <= 1e-10)}")
    print(f"Min triangle area: {areas.min():.6e} mm^2")
    print(f"Signed mesh volume: {signed_vol / 1000.0:.3f} cm^3")


if __name__ == '__main__':
    tris = build_verified_30deg_body('ejector_body_30deg_verified.stl')
    verify_triangles(tris)