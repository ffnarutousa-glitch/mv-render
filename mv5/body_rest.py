
# ======================================================================
# PROPS
# ======================================================================
bd = dims('GothicBed_01')
bed_rot = 0.0 if bd.y >= bd.x else math.pi / 2
bed, (blo, bhi) = load_model('GothicBed_01', (1.6, 9.55), bed_rot, length=2.1)
table, (tlo, thi) = load_model('WoodenTable_01', (1.85, 6.95), math.pi / 2, length=1.1)
chair, _ = load_model('WoodenChair_01', (1.2, 7.0), -math.pi / 2, height=0.95)
lamp, _ = load_model('desk_lamp_arm_01', (2.05, 7.25), math.pi, height=0.45, zfloor=thi.z)
note, _ = load_model('binder_notebook', (1.75, 6.85), 0.3, length=0.3, zfloor=thi.z)
night, (nlo, nhi) = load_model('ClassicNightstand_01', (0.45, 10.32), math.pi, height=0.6)
# area 2
bed2, (b2lo, b2hi) = load_model('GothicBed_01', (OX + 1.6, 2.9), bed_rot, length=2.1)
night2, (n2lo, n2hi) = load_model('ClassicNightstand_01', (OX + 0.35, 4.28), math.pi, height=0.6)
table2, (t2lo, t2hi) = load_model('WoodenTable_01', (OX - 1.95, 1.3), math.pi / 2, length=1.1)
chair2, _ = load_model('WoodenChair_01', (OX - 1.25, 1.35), -math.pi / 2 + 0.3, height=0.95)
load_model('cigarette_pack', (OX - 1.85, 1.0), 0.4, length=0.09, zfloor=t2hi.z)
load_model('vintage_lighter', (OX - 1.75, 1.15), 1.2, length=0.06, zfloor=t2hi.z)
# pills + bottle
cyl('pillbottle', (OX - 2.1, 1.65, t2hi.z + 0.05), 0.022, 0.1, flat_mat('amber', (0.55, 0.22, 0.03), 0.2), 16)
for k in range(6):
    cyl('pill', (OX - 1.98 + 0.03 * k, 1.5 + 0.02 * (k % 2), t2hi.z + 0.004), 0.008, 0.006, flat_mat('pillw', (0.9, 0.9, 0.88), 0.4), 12)
# phone (screen glows) + ashtray on nightstand
ph = bx((OX + 0.25, 4.25, n2hi.z + 0.005), (0.075, 0.155, 0.009), flat_mat('phone', (0.02, 0.02, 0.02), 0.2), 'phone')
quad('screen', [(OX + 0.218, 4.18, n2hi.z + 0.0101), (OX + 0.282, 4.18, n2hi.z + 0.0101), (OX + 0.282, 4.32, n2hi.z + 0.0101), (OX + 0.218, 4.32, n2hi.z + 0.0101)],
     emit_mat('scr', (0.75, 0.85, 1.0), 3.0))
cyl('ashtray', (OX + 0.5, 4.2, n2hi.z + 0.015), 0.065, 0.03, flat_mat('ash', (0.1, 0.11, 0.12), 0.15), 24)
for k in range(4):
    b_ = cyl('butt', (OX + 0.48 + 0.02 * k, 4.19 + 0.012 * (k % 2), n2hi.z + 0.035), 0.0045, 0.03, flat_mat('buttw', (0.85, 0.8, 0.7), 0.6), 8)
    b_.rotation_euler = (1.3, 0, k * 0.9)
# alley + tunnel + roof props
for i, y in enumerate([18.0, 30.0, 42.0, 54.0]):
    sx = -1 if i % 2 == 0 else 1
    load_model('street_lamp_01', (sx * (AW - 0.5), y), 0 if sx < 0 else math.pi, height=4.6, zfloor=Z0 + 0.14)
load_model('painted_wooden_bench', (AW - 0.75, 30.0), math.pi / 2, length=1.6, zfloor=Z0 + 0.14)
load_model('metal_trash_can', (-AW + 0.45, 26.0), 0, height=0.9, zfloor=Z0 + 0.14)
load_model('utility_box_01', (AW - 0.35, 37.5), math.pi / 2, height=1.3, zfloor=Z0 + 0.14)
load_model('metal_trash_can', (AW - 0.45, 49.0), 1.0, height=0.9, zfloor=Z0 + 0.14)
TUBES = []
for y in np.arange(63.0, 111.0, 6.0):
    TUBES.append(y)
    load_model('mounted_fluorescent_lights', (0, y), math.pi / 2, length=1.3, zfloor=Z0 + TH - 0.12)
load_model('small_lpg_tank', (OX + 9.5, 3.0), 0, height=0.9)
load_model('plastic_crate_01', (OX - 8.5, 18.0), 0.3, length=0.55)
load_model('plastic_crate_01', (OX - 8.4, 18.1), 0.9, length=0.55, zfloor=0.32)
load_model('potted_plant_02', (OX - 3.2, 5.6), 0, height=0.8)

bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def top_at(x, y, z=3.0):
    hit, loc, *_ = sc.ray_cast(dg, Vector((x, y, z)), Vector((0, 0, -1)))
    return loc.z if hit else 0.6
BED_TOP = top_at(1.6, 9.4, 1.2)
BED_TOP2 = top_at(OX + 1.6, 2.9, 1.2)
print('BED_TOP', BED_TOP, BED_TOP2)

# ======================================================================
# LIGHTS
# ======================================================================
def bulb(name, pos, energy, color=(1.0, 0.78, 0.5), cord_top=None, glow=6.0):
    L = bpy.data.lights.new(name, 'POINT'); L.energy = energy; L.color = color; L.shadow_soft_size = 0.06
    ob = bpy.data.objects.new(name, L); ob.location = pos; sc.collection.objects.link(ob)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=pos, segments=16, ring_count=8)
    g = bpy.context.active_object; g.data.materials.append(emit_mat(name + 'g', color, glow))
    g.visible_shadow = False
    if cord_top:
        h = cord_top - pos[2]
        box('cord', (pos[0], pos[1], pos[2] + h / 2 + 0.04), (0.008, 0.008, h), M_CORD)
    return ob, g
b1, g1 = bulb('b1', (0, 2.6, 2.05), 55, cord_top=CH)
b2, g2 = bulb('b2', (0, 5.2, 2.1), 35, cord_top=CH)
b3, g3 = bulb('b3', (0.2, 8.3, 2.25), 45, color=(1.0, 0.72, 0.45), cord_top=RH)
sp = bpy.data.lights.new('desk', 'SPOT'); sp.energy = 60; sp.spot_size = 1.1; sp.color = (1, 0.8, 0.55)
spo = bpy.data.objects.new('desk', sp); spo.location = (2.0, 7.15, thi.z + 0.45); sc.collection.objects.link(spo)
spo.rotation_euler = (math.radians(20), 0, math.radians(30))
fill = bpy.data.lights.new('fill', 'AREA'); fill.energy = 25; fill.size = 3; fill.color = (0.7, 0.75, 0.9)
fo = bpy.data.objects.new('fill', fill); fo.location = (0, 1.0, 2.5); sc.collection.objects.link(fo)
moon = bpy.data.lights.new('moon', 'SUN'); moon.energy = 0.09; moon.color = (0.6, 0.72, 1.0); moon.angle = 0.02
mo = bpy.data.objects.new('moon', moon); sc.collection.objects.link(mo); mo.rotation_euler = (math.radians(55), 0, math.radians(200))
world.node_tree.nodes['Background'].inputs[0].default_value = (0.012, 0.018, 0.04, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
for f in range(1, NF + 1, 2):
    t = T0 + (f - 1) / FPS
    if t > 40: break
    k = 1.0 if (math.sin(t * 7.3) + math.sin(t * 13.1)) > -1.4 else 0.25
    b2.data.energy = 35 * k; b2.data.keyframe_insert('energy', frame=f)
# street lamps
for i, y in enumerate([18.0, 30.0, 42.0, 54.0]):
    sx = -1 if i % 2 == 0 else 1
    L = bpy.data.lights.new('sl', 'POINT'); L.energy = 420; L.color = (1.0, 0.66, 0.35); L.shadow_soft_size = 0.15
    o = bpy.data.objects.new('sl', L); o.location = (sx * (AW - 1.3), y, Z0 + 4.35); sc.collection.objects.link(o)
# tunnel tubes: area lights, cut at "خاموش شده چراغه"
T_OFF = 95.5
for j, y in enumerate(TUBES):
    L = bpy.data.lights.new('tube', 'AREA'); L.shape = 'RECTANGLE'; L.size = 1.2; L.size_y = 0.15; L.energy = 70; L.color = (0.85, 0.95, 1.0)
    o = bpy.data.objects.new('tube', L); o.location = (0, y, Z0 + TH - 0.2); sc.collection.objects.link(o)
    toff = T_OFF + 0.12 * j
    for (t, e) in [(0, 70), (toff - 0.05, 70), (toff, 0)]:
        L.energy = e; L.keyframe_insert('energy', frame=max(1, int(round((t - T0) * FPS)) + 1))
    if j % 2 == 1:   # half come back weak and flickering
        for t in np.arange(toff + 1.5, 142, 0.25):
            L.energy = 38 if math.sin(t * 9.1 + j * 1.7) > -0.4 else 6
            L.keyframe_insert('energy', frame=int(round((t - T0) * FPS)) + 1)
red = bpy.data.lights.new('emerg', 'POINT'); red.energy = 0; red.color = (1.0, 0.12, 0.08); red.shadow_soft_size = 0.1
ro = bpy.data.objects.new('emerg', red); ro.location = (0, 110.8, Z0 + 2.6); sc.collection.objects.link(ro)
for (t, e) in [(0, 0), (T_OFF + 0.6, 0), (T_OFF + 1.0, 140)]:
    red.energy = e; red.keyframe_insert('energy', frame=max(1, int(round((t - T0) * FPS)) + 1))
# area 2 lights
b4, g4 = bulb('b4', (OX, 2.3, 2.3), 48, color=(1.0, 0.7, 0.42), cord_top=PH)
pl = bpy.data.lights.new('phonel', 'POINT'); pl.energy = 3; pl.color = (0.7, 0.8, 1.0); pl.shadow_soft_size = 0.05
plo = bpy.data.objects.new('phonel', pl); plo.location = (OX + 0.25, 4.25, n2hi.z + 0.08); sc.collection.objects.link(plo)
b5, g5 = bulb('b5', (OX - 1.15, PY1 + 0.45, 2.35), 45, color=(1.0, 0.75, 0.45))
f2 = bpy.data.lights.new('fill2', 'AREA'); f2.energy = 22; f2.size = 2.5; f2.color = (0.65, 0.72, 0.95)
f2o = bpy.data.objects.new('fill2', f2); f2o.location = (OX - 1.15, PY1 - 0.4, 2.2); sc.collection.objects.link(f2o); f2o.rotation_euler = (math.radians(-60), 0, 0)
bm_ = bpy.data.lights.new('balfill', 'AREA'); bm_.energy = 45; bm_.size = 1.4; bm_.color = (0.55, 0.68, 1.0)
bmo = bpy.data.objects.new('balfill', bm_); bmo.location = (-1.0, RY1 + 0.6, 2.0); sc.collection.objects.link(bmo); bmo.rotation_euler = (math.radians(-70), 0, 0)
# city windows fade out at "سیاهی ریشه کرده"
for m in (M_CITY, M_CITYFAR):
    v = m.node_tree.nodes['EMS'].outputs[0]
    for (t, e) in [(0, 0.9), (292.0, 0.9), (297.5, 0.28)]:
        v.default_value = e; v.keyframe_insert('default_value', frame=int(round((t - T0) * FPS)) + 1)

for (x, y) in [(101, 290), (101, 306), (101, 322), (101, 338)]:
    L_ = bpy.data.lights.new('landl', 'AREA'); L_.size = 6.0; L_.energy = 0; L_.color = (1.0, 0.72, 0.5)
    o_ = bpy.data.objects.new('landl', L_); o_.location = (x, y - 2.0, 3.5); sc.collection.objects.link(o_)
    for (t, e) in [(0, 0), (286.0, 0), (290.0, 1400)]:
        L_.energy = e; L_.keyframe_insert('energy', frame=int(round((t - T0) * FPS)) + 1)
for (t, e) in [(0, 0.09), (286.0, 0.09), (296.0, 0.6)]:
    moon.energy = e; moon.keyframe_insert('energy', frame=int(round((t - T0) * FPS)) + 1)
# ======================================================================
# LEAD CHARACTER
# ======================================================================
def lead(loc, face, pose, t0, t1, name):
    root, arm = char.add_lead(sc, loc, face, pose, name=name)
    meshes = [o for o in root.children_recursive if o.type == 'MESH']
    for o in meshes:
        for (t, h) in [(-1, True), (t0, False), (t1, True)]:
            o.hide_render = h; o.keyframe_insert('hide_render', frame=max(1, int(round((t - T0) * FPS)) + 1))
        if o.animation_data:
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    return root
lead((1.12, 7.0, -0.33), -90, 'write', -1, 30.0, 'lead_desk')
lead((-0.95, 11.62, 0.0), 0, 'rail', 30.0, 53.0, 'lead_balc')
lead((AW - 0.78, 29.75, Z0 + 0.14 - 0.36), 90, 'sit', 50.0, 81.0, 'lead_bench')
for k, (x, y) in enumerate([(-1.0, 100.6), (0.95, 101.6), (0.0, 103.2)]):
    lead((x, y, Z0), 180, 'stand', 108.0, 125.5, f'shadow{k}')
lead((-0.75, 109.55, Z0), 0, 'headdown', 125.5, 142.0, 'lead_cage')
lead((OX + 0.92, 2.55, BED_TOP2 - 0.8), 90, 'sitbed', 142.0, 188.5, 'lead_bed')
lead((OX + 3.2, 24.8, 0.0), 0, 'smoke', 188.5, 214.0, 'lead_roof')
lead((OX + 3.1, 33.35, 0.0), 0, 'rail', 214.0, 300.0, 'lead_parapet')
lead((101.9, 337.4, -3.0), 0, 'stand', 326.0, 400.0, 'lead_end')

# ======================================================================
# LYRICS
# ======================================================================
M_TXT.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.45
M_RED.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.75
G = json.load(open(ROOT + '/glyphs.json', encoding='utf-8'))
WORDS = []
def phrase(lines, times, origin, right, up, em, reds=(), gap=0.28, depth=0.13, lh=1.02, allred=False, offs=1.0):
    right, up = Vector(right).normalized(), Vector(up).normalized()
    nrm = right.cross(up)
    rot = Matrix((right, up, nrm)).transposed().to_4x4()
    ti = iter(times)
    for li, words in enumerate(lines):
        ws = [G[w]['w'] for w in words]
        W = sum(ws) + gap * (len(ws) - 1)
        cur = W / 2
        base = Vector(origin) - up * (li * lh * em)
        for w, wd in zip(words, ws):
            t = next(ti)
            cx = cur - wd / 2; cur -= wd + gap
            cu = bpy.data.curves.new('L_' + w, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
            d = depth * em
            cu.extrude = d / 2; cu.bevel_depth = 0.01 * em; cu.bevel_resolution = 1
            for p in G[w]['polys']:
                for ring in [p['ext']] + p['holes']:
                    s_ = cu.splines.new('POLY'); s_.points.add(len(ring) - 1)
                    for i, (x, y) in enumerate(ring):
                        s_.points[i].co = ((x - wd / 2) * em, (y - 0.25) * em, 0, 1)
                    s_.use_cyclic_u = True
            ob = bpy.data.objects.new('L_' + w, cu); sc.collection.objects.link(ob)
            ob.data.materials.append(M_RED if (allred or w in reds) else M_TXT)
            M = rot.copy(); M.translation = base + right * (cx * em) + up * (0.25 * em) + nrm * offs * (d / 2 + 0.012)
            ob.matrix_world = M
            WORDS.append((ob, t))

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
NX, NY, NZ = (-1, 0, 0), (0, -1, 0), (0, 0, -1)
# lines 1-5: hand-placed (v4)
phrase([['شب', 'که'], ['میشه']], [8.93, 9.21, 9.37], (0, 2.55, 0.0), X, Y, 0.62)
phrase([['من'], ['مینویسم']], [11.24, 11.46], (CW, 3.75, 1.75), NY, Z, 0.55)
phrase([['تو', 'بگیر'], ['بخواب،']], [12.78, 12.9, 13.19], (-CW, 4.55, 1.75), Y, Z, 0.52)
phrase([['گفتم', 'که']], [15.01, 15.5], (0, 5.35, 0.0), X, Y, 0.62, reds=('گفتم', 'که'))
phrase([['من', 'مالِ'], ['خواب', 'نیستم']], [16.32, 16.53, 16.85, 17.15], (1.6, 9.75, 1.2 + 1.02 * 0.42), X, Z, 0.42, reds=('خواب',))
phrase([['شماره', 'یک'], ['بیداره']], [18.67, 19.05, 19.19], (RX1, 7.95, 2.2), NY, Z, 0.46, reds=('بیداره',))
phrase([['شب', 'که', 'میشه'], ['بگو،']], [20.78, 21.27, 21.47, 22.23], (RX0, 8.6, 1.95), Y, Z, 0.52)
phrase([['با', 'کی'], ['بخوابم؟']], [23.37, 23.63, 23.97], (-0.55, 8.75, 0.012), X, Y, 0.6, reds=('کی', 'بخوابم؟'))

LINES = {l['i']: l for l in json.load(open(ROOT + '/lines.json', encoding='utf-8'))}
# kind: F floor, C ceiling, L wall facing +X, R wall facing -X, A wall facing -Y, B wall facing +Y,
#       S standing on floor facing -Y, SX standing facing -X, SKY floating facing -Y, BF flat on bed (reads from -X)
# bounds: camera box (x0,x1,y0,y1,z0,z1)
BA1 = (-2.1, 2.1, 6.3, 10.3, 0.9, 2.5)
BAL = (-3.6, 3.6, 11.0, 59.0, Z0 + 1.2, 6.0)
BTU = (-1.8, 1.8, 60.5, 111.6, Z0 + 0.9, Z0 + TH - 0.35)
BP = (P0 + 0.35, P1 - 0.35, PY0 + 0.35, PY1 - 0.3, 0.9, 2.45)
BR = (RFX0 + 0.6, RFX1 - 0.6, RFY0 + 0.6, RFY1 - 0.6, 1.1, 8.0)
BFLY = (60, 140, 30, 360, -2.0, 12.0)
FLY = {}
HERO = []   # (kind, centre) hero buildings carrying text in the fly-over
for k, i in enumerate(range(56, 75)):
    y = 58.0 + 12.0 * k
    pat = k % 4
    if pat == 0:
        FLY[i] = ('SKY', (OX + (-1.4 if k % 8 else 1.4), y, 2.2 + 1.0 * ((k // 2) % 2)), 5.2, 0.85, [], BFLY)
    elif pat == 1:   # facade of a left hero tower, seen from the lane
        HERO.append(('L', y)); FLY[i] = ('L', (OX - 5.0, y, 1.5), 5.0, 0.8, [], BFLY)
    elif pat == 2:   # text lying on a low hero roof below the camera
        HERO.append(('F', y)); FLY[i] = ('F', (OX + 1.0, y, -4.0 + 0.02), 5.2, 1.15, [], BFLY)
    else:            # facade of a right hero tower
        HERO.append(('R', y)); FLY[i] = ('R', (OX + 7.0, y, 1.5), 5.0, 0.8, [], BFLY)
FLY[74] = ('SKY', (OX + 1.0, 58.0 + 12.0 * 18, 2.8), 6.0, 1.0, ['سیاهی'], BFLY)
HERO = [h for h in HERO if h[1] < 58.0 + 12.0 * 18]
for kind, y in HERO:
    if kind == 'L':
        bx((OX - 9.0, y, -20.0), (8.0, 9.0, 50.0), M_CITY, 'hero')
    elif kind == 'R':
        bx((OX + 11.0, y, -20.0), (8.0, 9.0, 50.0), M_CITY, 'hero')
    else:
        bx((OX + 1.0, y, -25.0), (10.0, 10.0, 42.0), M_CONC, 'hero')
        for dx in (-4.9, 4.9):
            bx((OX + 1.0 + dx, y, -3.5), (0.25, 10.0, 1.0), M_BRICK)
        L_ = bpy.data.lights.new('herol', 'POINT'); L_.energy = 900; L_.color = (1.0, 0.7, 0.45)
        o_ = bpy.data.objects.new('herol', L_); o_.location = (OX + 3.5, y - 3.0, -1.5); sc.collection.objects.link(o_)
LAY = {
    6: ('C', (1.2, 9.25, RH), 1.8, 0.34, ['جهنم'], BA1),
    7: ('C', (-1.0, 7.9, RH), 1.9, 0.36, ['سقفمون'], BA1),
    8: ('F', (-1.0, 11.4, 0.0), 2.0, 0.40, [], (-2.0, 1.5, 9.0, 11.8, 0.9, 2.5)),
    9: ('SKY', (0.0, 24.0, -0.2), 7.4, 2.1, ['دور'], BAL, (-0.95, 11.55, 1.62)),
    10: ('L', (-AW, 16.5, -2.2), 5.0, 0.75, ['زور'], (-3.6, 3.6, 11.0, 59.0, -6, 6)),
    11: ('F', (0, 17.5, Z0), 6.0, 1.0, ['لعنتی'], BAL),
    12: ('L', (-AW, 21.5, Z0 + 2.3), 4.5, 0.7, ['اشک'], BAL),
    13: ('R', (AW, 25.5, Z0 + 2.2), 4.5, 0.75, [], BAL),
    14: ('R', (AW, 30.0, Z0 + 2.7), 4.0, 0.6, ['یکی'], BAL),
    15: ('F', (0, 35.5, Z0), 6.0, 1.0, ['عوضی'], BAL),
    16: ('L', (-AW, 40.0, Z0 + 2.3), 4.5, 0.7, ['اشک'], BAL),
    17: ('R', (AW, 44.5, Z0 + 2.2), 4.5, 0.75, [], BAL),
    18: ('A', (0, 59.98, Z0 + 4.7), 7.0, 0.85, ['یکی'], BAL),
    19: ('S', (-0.35, 65.5, Z0), 2.9, 0.48, ['معما'], BTU),
    20: ('S', (0.35, 70.0, Z0), 2.9, 0.48, ['کجایی'], BTU),
    21: ('F', (0, 74.0, Z0), 3.6, 0.5, ['چرائه'], BTU),
    22: ('C', (0, 78.0, Z0 + TH), 2.0, 0.42, ['خاموش'], BTU),
    23: ('S', (-0.35, 82.0, Z0), 2.9, 0.48, [], BTU),
    24: ('S', (0.35, 86.0, Z0), 2.9, 0.48, ['هفته'], BTU),
    25: ('F', (0, 89.5, Z0), 3.6, 0.5, ['لعنتی', 'پلیدی'], BTU),
    26: ('S', (-0.35, 93.0, Z0), 2.9, 0.48, [], BTU),
    27: ('S', (0.35, 96.5, Z0), 2.9, 0.48, ['تَوهم'], BTU),
    28: ('F', (0, 98.8, Z0), 3.6, 0.5, ['سایه'], BTU),
    29: ('L', (-TW, 102.0, Z0 + 1.7), 3.2, 0.52, ['فحش'], BTU),
    30: ('R', (TW, 104.0, Z0 + 1.7), 3.2, 0.52, [], BTU),
    31: ('L', (-TW, 106.3, Z0 + 1.7), 3.0, 0.5, ['خدا'], BTU),
    32: ('F', (0, 105.6, Z0), 3.0, 0.55, 'ALL', BTU),
    33: ('A', (0, 111.98, Z0 + 1.55), 3.6, 0.5, ['اطمینان'], BTU, (0, 107.6, Z0 + 1.55)),
    34: ('F', (0, 109.0, Z0), 2.6, 0.46, ['قفس'], BTU, (0.0, 107.2, Z0 + 2.45)),
    35: ('F', (OX - 0.6, 1.5, 0), 2.2, 0.55, [], BP),
    36: ('L', (P0, 3.2, 1.75), 2.0, 0.36, ['خستگی'], BP),
    37: ('C', (OX - 0.3, 3.4, PH), 1.8, 0.34, [], BP),
    38: ('A', (OX + 0.4, PY1 - 0.02, 1.6), 1.8, 0.34, ['زنگ'], BP),
    39: ('SX', (OX + 1.75, 2.9, 1.42), 1.6, 0.34, [], BP),
    40: ('B', (OX - 1.0, PY0 + 0.02, 1.65), 2.2, 0.34, ['دود'], BP),
    41: ('R', (P1, 1.15, 1.9), 1.7, 0.32, ['دیوونه'], BP),
    42: ('F', (OX - 0.7, 3.4, 0), 1.9, 0.36, ['خفه'], BP),
    43: ('BF', (OX + 1.75, 2.9, BED_TOP2 + 0.012), 1.5, 0.26, ['خون'], BP),
    44: ('B', (OX + 1.3, PY0 + 0.02, 1.7), 1.6, 0.30, ['بمون'], BP),
    45: ('C', (OX - 0.3, 1.6, PH), 1.8, 0.30, ['گناهِ'], BP),
    46: ('L', (P0, 1.1, 1.65), 1.4, 0.28, ['قرص'], BP),
    47: ('A', (OX + 1.75, PY1 - 0.02, 2.0), 1.1, 0.26, [], BP),
    48: ('F', (OX - 1.0, 7.5, 0), 3.0, 0.75, [], BR),
    49: ('S', (OX - 2.5, 11.5, 0), 3.4, 0.55, ['اشک'], BR),
    50: ('F', (OX + 2.5, 13.5, 0), 3.4, 0.70, [], BR),
    51: ('S', (OX + 2.5, 17.5, 0), 3.4, 0.50, ['یکی'], BR),
    52: ('F', (OX - 1.0, 20.0, 0), 3.4, 0.80, ['عوضی'], BR),
    53: ('S', (OX - 3.0, 23.5, 0), 3.4, 0.55, ['اشک'], BR),
    54: ('F', (OX + 1.0, 26.5, 0), 3.4, 0.75, [], BR),
    55: ('SKY', (OX + 1.0, 46.0, 4.0), 10.0, 1.4, ['یکی'], BR, (OX + 1.0, 31.0, 1.9)),
}
LAY.update(FLY)
for k, i in enumerate(range(75, 83)):
    x, y = LAND[k]
    LAY[i] = ('F', (x, y, -3.0), 6.5, 1.05, ['اشک', 'یکی', 'عوضی'] if i in (76, 78, 79, 80, 82) else [], BFLY)

KIND = {  # right, up
    'F': (X, Y), 'C': (X, NY), 'L': (Y, Z), 'R': (NY, Z), 'A': (X, Z), 'B': (NX, Z),
    'S': (X, Z), 'SX': (NY, Z), 'SKY': (X, Z), 'BF': (NY, X)}
NORM = {'F': Z, 'C': NZ, 'L': X, 'R': NX, 'A': NY, 'B': Y, 'S': NY, 'SX': NX, 'SKY': NY, 'BF': Z}

def wrap(words, em, wmax, gap=0.28):
    lines, cur, w = [], [], 0
    for wd in words:
        ww = G[wd]['w'] * em
        add = ww + (gap * em if cur else 0)
        if cur and w + add > wmax: lines.append(cur); cur, w = [wd], ww
        else: cur.append(wd); w += add
    if cur: lines.append(cur)
    # balance: avoid a lone short last line
    if len(lines) >= 2 and len(lines[-1]) == 1 and len(lines[-2]) > 2:
        lines[-1].insert(0, lines[-2].pop())
    width = max(sum(G[x]['w'] * em for x in l) + gap * em * (len(l) - 1) for l in lines)
    return lines, width

LINEOBJ = {}
SHOTS = []  # (line, anchor centre, normal, width, height, bounds, cam override)
for i in range(6, 83):
    l = LINES[i]; spec = LAY[i]
    kind, anc, wmax, em, reds, bnd = spec[:6]
    camo = spec[6] if len(spec) > 6 else None
    words = [w for w in l['words'] if w in G]
    times = [t - 0.08 for t in l['times']][:len(words)]
    lines, width = wrap(words, em, wmax)
    n = len(lines); lh = 1.02
    hgt = (n - 1) * lh * em + em
    right, up = KIND[kind]
    upv = Vector(up)
    centre = Vector(anc)
    if kind in ('S', 'SX'):
        centre = centre + Vector((0, 0, hgt / 2 + 0.06))
    origin = centre + upv * ((n - 1) * lh * em / 2) - upv * (0.25 * em) + upv * (0.25 * em) - upv * 0.0
    origin = centre + upv * ((n - 1) * lh * em / 2 - 0.25 * em)
    _n0 = len(WORDS)
    phrase(lines, times, origin, right, up, em, reds=() if reds == 'ALL' else tuple(reds), allred=(reds == 'ALL'), offs=1.0)
    LINEOBJ[i] = (kind, [w for w, _ in WORDS[_n0:]], centre)
    SHOTS.append((i, centre, Vector(NORM[kind]), width, hgt, bnd, camo, kind, times))

for ob, t in WORDS:
    f0 = int(round((t - T0) * FPS)) + 1
    for f, s in [(max(1, f0 - 3), 0.0), (f0 + 2, 1.12), (f0 + 5, 1.0)]:
        ob.scale = (s, s, s); ob.keyframe_insert('scale', frame=f)
    if f0 - 3 > 1:
        ob.scale = (0, 0, 0); ob.keyframe_insert('scale', frame=1)

# ---- v6: hide free-standing words once their shot is over (camera flies through them otherwise)
HIDE = {}
for i, (kind, obs, centre) in LINEOBJ.items():
    if kind in ('S', 'SKY', 'SX') and i + 1 in LINES and i not in (55, 74):
        tn = LINES[i + 1]['times'][0]
        HIDE[i] = tn - 0.75
        f1 = int(round((tn - 0.85 - T0) * FPS)) + 1; f2 = f1 + 6
        for ob in obs:
            ob.scale = (1, 1, 1); ob.keyframe_insert('scale', frame=f1)
            ob.scale = (0, 0, 0); ob.keyframe_insert('scale', frame=f2)
# ---- v6: lead stands in front of each tunnel sign, looking at it
for i in (19, 20, 23, 24, 26, 27):
    kind, obs, c = LINEOBJ[i]
    ta = LINES[i]['times'][0] - 0.6; tb = LINES[i + 1]['times'][0] - 0.7
    lead((-0.95 if c.x > 0 else 0.95, c.y - 1.2, Z0), 0, 'stand', ta, tb, f'lead_tun{i}')
# ---- v6: last line drops away, title lands on the final roof
for ob in LINEOBJ[82][1]:
    f1 = int(round((331.0 - T0) * FPS)) + 1
    ob.scale = (1, 1, 1); ob.keyframe_insert('scale', frame=f1)
    ob.scale = (0, 0, 0); ob.keyframe_insert('scale', frame=f1 + 10)
_n0 = len(WORDS)
phrase([['شب', 'که', 'میشه']], [333.2, 333.6, 334.0], (101.0, 340.6, -3.0 + 0.02), X, Y, 1.7, allred=True)
for ob, t in WORDS[_n0:]:
    f0 = int(round((t - T0) * FPS)) + 1
    for f, sc_ in [(1, 0.0), (f0 - 3, 0.0), (f0 + 3, 1.12), (f0 + 7, 1.0)]:
        ob.scale = (sc_, sc_, sc_); ob.keyframe_insert('scale', frame=max(1, f))
