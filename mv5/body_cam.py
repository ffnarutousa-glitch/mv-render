
# ======================================================================
# CAMERA
# ======================================================================
# segment list: (t, pos, target, mode) ; mode of the segment ENDING at this key: 'hold' linear, 'move' eased, 'cut'
K = [
    (0.0,  (0.0, -0.92, 1.5), (0.0, 6.0, 1.25), 'hold'),
    (5.0,  (0.0, -0.75, 1.55), (0.0, 6.0, 1.2), 'hold'),
    (6.0,  (0.0, -0.65, 1.55), (0.0, 6.0, 1.2), 'hold'),
    (7.8,  (0.0, -0.2, 1.55), (0.0, 2.8, 0.3), 'move'),
    (8.7,  (0.0, 0.25, 1.55), (0.0, 2.35, 0.0), 'move'),
    (9.8,  (0.0, 0.75, 1.5), (0.0, 2.3, 0.0), 'hold'),
    (10.4, (-0.45, 1.3, 1.55), (CW, 3.75, 1.5), 'move'),
    (11.4, (-0.55, 1.6, 1.55), (CW, 3.75, 1.5), 'hold'),
    (12.3, (0.45, 2.9, 1.55), (-CW, 4.55, 1.5), 'move'),
    (13.9, (0.55, 3.15, 1.55), (-CW, 4.55, 1.5), 'hold'),
    (14.6, (0.0, 3.5, 1.55), (0.0, 5.25, 0.0), 'move'),
    (15.6, (0.0, 3.95, 1.55), (0.0, 5.3, 0.0), 'hold'),
    (16.3, (0.1, 5.4, 1.6), (0.9, 8.6, 1.0), 'move'),
    (17.0, (0.3, 6.45, 1.75), (1.6, 9.75, 1.25), 'move'),
    (17.8, (0.4, 6.8, 1.75), (1.6, 9.75, 1.25), 'hold'),
    (18.5, (0.2, 7.0, 1.65), (RX1, 7.95, 1.75), 'move'),
    (19.9, (0.1, 7.2, 1.65), (RX1, 7.95, 1.75), 'hold'),
    (20.6, (0.4, 7.9, 1.6), (RX0, 8.6, 1.65), 'move'),
    (22.6, (0.3, 8.1, 1.6), (RX0, 8.6, 1.65), 'hold'),
    (23.3, (-0.4, 6.95, 1.7), (-0.55, 8.55, 0.0), 'move'),
    (25.2, (-0.45, 6.8, 1.75), (-0.55, 8.55, 0.0), 'hold'),
]
VIA = {  # extra keys inserted before the shot of line i: list of (dt before shot start, pos, target)
    9: [(0.9, (-0.9, 10.2, 1.6), (-0.9, 20.0, 1.4))],
    10: [(1.2, (-0.85, 12.5, 1.75), (-3.0, 16.5, -1.0))],
    48: [(1.4, (OX - 1.15, 3.9, 1.6), (OX - 1.15, 8.0, 1.2)), (0.7, (OX - 1.15, 5.6, 1.65), (OX - 1.0, 9.0, 0.3))],
    56: [(1.0, (OX + 1.0, 33.0, 2.6), (OX + 1.0, 44.0, 2.4))],
    75: [(1.2, (101.0, 280.0, 4.5), (101.0, 290.0, -3.0))],
}
CUTS = {35}  # shot starts with a hard cut (hidden by a dip to black in post)

def clampb(p, b):
    return Vector((min(max(p.x, b[0]), b[1]), min(max(p.y, b[2]), b[3]), min(max(p.z, b[4]), b[5])))

def cam_for(centre, nrm, width, hgt, bnd, kind):
    d = min(max(1.05 * max(width, hgt * 1.7) + 0.35, 1.25), 11.0)
    c = Vector(centre)
    if kind in ('F', 'BF'):
        if kind == 'BF':
            p = c + Vector((-1.05, -0.1, 1.25))
        else:
            back = max(1.2, 0.72 * width); up = min(max(0.85 * width, 1.45), 3.6)
            p = c + Vector((0, -back, up))
        tg = c + Vector((0, 0.15, 0)) if kind == 'F' else c
        return clampb(p, bnd), tg
    if kind == 'C':
        return clampb(c + Vector((0, -0.55 * width - 0.2, -1.45)), bnd), c
    if kind in ('L', 'R'):
        s = 1 if kind == 'L' else -1
        p = c + Vector((s * d, -0.3 * d, -0.05))
        q = clampb(p, bnd)
        lost = abs(p.x - q.x)
        q.y -= lost * 0.9
        return clampb(q, bnd), c
    if kind in ('A', 'S', 'SKY'):
        p = c + Vector((0, -d, 0.25 if kind != 'SKY' else 0.35))
        return clampb(p, bnd), c
    if kind == 'B':
        return clampb(c + Vector((0, d, 0)), bnd), c
    if kind == 'SX':
        return clampb(c + Vector((-d, 0, 0.5)), bnd), c
    return clampb(c - Vector(nrm) * -d, bnd), c

TT = []
for idx, (i, centre, nrm, width, hgt, bnd, camo, kind, times) in enumerate(SHOTS):
    nxt = SHOTS[idx + 1][8][0] if idx + 1 < len(SHOTS) else T_END + 1
    tA = times[0] - 0.55
    if i == 6: tA = max(tA, 26.0)
    tB = min(max(times[-1] + 0.3, nxt - 0.95), nxt - 0.4)
    if i == 82: tB = T_END + 1
    TT.append([tA, max(tB, tA + 0.4)])
for idx, sh in enumerate(SHOTS):
    i = sh[0]
    if i in VIA and idx > 0:
        need = max(dt for dt, _, _ in VIA[i]) + 0.45
        TT[idx - 1][1] = min(TT[idx - 1][1], TT[idx][0] - need)
        TT[idx - 1][1] = max(TT[idx - 1][1], TT[idx - 1][0] + 0.3)
last = K[-1][0]
for idx, (i, centre, nrm, width, hgt, bnd, camo, kind, times) in enumerate(SHOTS):
    tA, tB = TT[idx]
    tA = max(tA, last + 0.3); tB = max(tB, tA + 0.3)
    p, tg = cam_for(centre, nrm, width, hgt, bnd, kind)
    if camo is not None: p = Vector(camo)
    vias = VIA.get(i, [])
    prev_t = last
    for n_, (dt, vp, vt) in enumerate(vias):
        tv = tA - dt
        if tv <= prev_t + 0.2:
            tv = prev_t + (tA - prev_t) * (n_ + 1) / (len(vias) + 1)
        K.append((tv, vp, vt, 'move')); prev_t = tv
    mode = 'cut' if i in CUTS else 'move'
    K.append((tA, tuple(p), tuple(tg), mode))
    p2 = p + (tg - p) * (0.10 if kind != 'SKY' else 0.18)
    if i == 82: p2 = p + Vector((0, 1.6, -1.0))
    K.append((tB, tuple(p2), tuple(tg), 'hold'))
    last = tB
K.sort(key=lambda k: k[0])

def interp(t):
    ts = [k[0] for k in K]
    j = int(np.searchsorted(ts, t, side='right'))
    if j <= 0: return Vector(K[0][1]), Vector(K[0][2])
    if j >= len(K): return Vector(K[-1][1]), Vector(K[-1][2])
    a, b = K[j - 1], K[j]
    u = (t - a[0]) / max(1e-6, b[0] - a[0])
    if b[3] == 'cut': u = 0.0 if u < 0.5 else 1.0
    elif b[3] == 'move': u = u * u * u * (u * (6 * u - 15) + 10)
    pa, pb, ta, tb = Vector(a[1]), Vector(b[1]), Vector(a[2]), Vector(b[2])
    # interpolate look direction (slerp-ish) rather than the target point
    da, db = (ta - pa), (tb - pb)
    la, lb = da.length, db.length
    p = pa.lerp(pb, u)
    dirv = da.normalized().slerp(db.normalized(), u) if da.normalized().dot(db.normalized()) > -0.99 else db.normalized()
    return p, p + dirv * (la + (lb - la) * u)

cd = bpy.data.cameras.new('cam'); cd.lens = 17; cd.sensor_width = 36; cd.clip_start = 0.03; cd.clip_end = 2000
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
rng = np.random.default_rng(7)
def smooth_noise(n, sigma):
    x = rng.normal(0, 1, n + 80); k = np.exp(-np.linspace(-3, 3, 41) ** 2); k /= k.sum()
    return np.convolve(x, k, 'same')[40:40 + n] * sigma
nx, ny, nz, nr = (smooth_noise(NF + 2, s) for s in (0.05, 0.05, 0.04, 0.10))
prev = None
CAMLOG = []
prevq = None
for f in range(1, NF + 1):
    t = T0 + (f - 1) / FPS
    p, tg = interp(t)
    speed = (p - prev).length * FPS if prev is not None else 0.0; prev = p.copy()
    walk = min(speed / 0.6, 1.0) if speed < 6 else 0.0
    p = p + Vector((nx[f] * 0.25 + 0.012 * walk * math.sin(t * 2 * math.pi * 0.95), ny[f] * 0.2, nz[f] * 0.25 + 0.018 * walk * abs(math.sin(t * 2 * math.pi * 0.95))))
    d = (tg - p)
    if d.length < 1e-4: d = Vector((0, 1, 0))
    qq = d.normalized().to_track_quat('-Z', 'Y')
    qq = qq @ __import__('mathutils').Quaternion((0, 0, 1), nr[f] * 0.25)
    q = qq.to_euler('XYZ', prevq) if prevq is not None else qq.to_euler('XYZ')
    prevq = q.copy()
    cam.location = p; cam.rotation_euler = q
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    CAMLOG.append((round(t, 3), tuple(round(v, 3) for v in p)))
for fc in cam.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
json.dump({'keys': [(k[0], k[1], k[2], k[3]) for k in K]}, open(ROOT + '/camkeys.json', 'w'))
