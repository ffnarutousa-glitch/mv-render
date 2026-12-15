# v4 rebuild: Blender "game level" lyric walk. Run:
#  blender -b --factory-startup -P scene.py -- still 9.8 12.0
#  blender -b --factory-startup -P scene.py -- anim F0 F1
import bpy, bmesh, json, math, os, sys
import numpy as np
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.abspath(__file__))
A = ROOT + '/assets'
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SAMPLES = int(os.environ.get('SAMPLES', 8))
RX, RY = int(os.environ.get('RX', 480)), int(os.environ.get('RY', 854))
FPS, T0 = 24, 6.0
T_END = float(os.environ.get('T_END', 25.0))
NF = int(round((T_END - T0) * FPS)) + 1
def t2f(t): return int(round((t - T0) * FPS)) + 1

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = os.environ.get('DENOISE') == '1'
if sc.cycles.use_denoising:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 4
sc.cycles.sample_clamp_indirect = 3.0
sc.cycles.use_adaptive_sampling = False
sc.render.resolution_x, sc.render.resolution_y = RX, RY
sc.render.fps = FPS
sc.render.image_settings.file_format = 'PNG'
try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = 0.35

world = bpy.data.worlds.new('W'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.02, 0.03, 0.06, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 0.6

# ---------------- materials ----------------
def tex_mat(name, tex, scale=0.5, tint=None, tint_low=None, split_z=None, rough=0.8, bump=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bsdf = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    def img(fn, color=True):
        n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{A}/t/{tex}/{fn}.jpg')
        if not color: n.image.colorspace_settings.name = 'Non-Color'
        n.projection = 'BOX'; n.projection_blend = 0.25
        L.new(mp.outputs['Vector'], n.inputs['Vector']); return n
    d = img('Diffuse')
    hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.15
    L.new(d.outputs['Color'], hs.inputs['Color']); col = hs.outputs['Color']
    if tint is not None:
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        mix.inputs['Factor'].default_value = 1.0
        L.new(col, mix.inputs['A'])
        if split_z is not None:
            geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ')
            gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = split_z
            L.new(geo.outputs['Position'], sep.inputs[0]); L.new(sep.outputs['Z'], gt.inputs[0])
            pick = N.new('ShaderNodeMix'); pick.data_type = 'RGBA'
            pick.inputs['A'].default_value = (*tint_low, 1); pick.inputs['B'].default_value = (*tint, 1)
            L.new(gt.outputs[0], pick.inputs['Factor'])
            L.new(pick.outputs['Result'], mix.inputs['B'])
        else:
            mix.inputs['B'].default_value = (*tint, 1)
        col = mix.outputs['Result']
    L.new(col, bsdf.inputs['Base Color'])
    r = img('Rough', False)
    rm = N.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'; rm.inputs[1].default_value = rough / 0.7
    L.new(r.outputs['Color'], rm.inputs[0]); L.new(rm.outputs[0], bsdf.inputs['Roughness'])
    nm = img('nor_gl', False); nn = N.new('ShaderNodeNormalMap'); nn.inputs['Strength'].default_value = bump
    L.new(nm.outputs['Color'], nn.inputs['Color']); L.new(nn.outputs['Normal'], bsdf.inputs['Normal'])
    return m

def flat_mat(name, rgb, rough=0.5, emit=0.0, ecol=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*(ecol or rgb), 1); b.inputs['Emission Strength'].default_value = emit
    return m

def emit_mat(name, rgb, strength, image=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = strength; em.inputs['Color'].default_value = (*rgb, 1)
    if image:
        it = N.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(image)
        L.new(it.outputs['Color'], em.inputs['Color'])
    L.new(em.outputs[0], out.inputs[0]); return m

M_WALL = tex_mat('wall', 'peeling_painted_wall', 0.6, (0.92, 0.88, 0.76), (0.50, 0.68, 0.56), 1.15, bump=0.4)
M_RWALL = tex_mat('rwall', 'painted_plaster_wall', 0.6, (0.90, 0.84, 0.74), (0.46, 0.58, 0.66), 1.05, bump=0.4)
M_FLOOR = tex_mat('terrazzo', 'terrazzo_tiles', 0.7, (0.80, 0.76, 0.68), rough=0.75)
M_WOOD = tex_mat('wood', 'old_wood_floor', 0.5, (0.8, 0.7, 0.6), rough=0.7)
M_CEIL = tex_mat('ceil', 'white_plaster_rough_01', 0.6, (0.82, 0.8, 0.74))
M_FRAME = flat_mat('frame', (0.55, 0.42, 0.28), 0.5)
M_TXT = flat_mat('txt', (0.93, 0.89, 0.80), 0.5, emit=0.12)
M_RED = flat_mat('red', (0.92, 0.26, 0.22), 0.5, emit=0.2)
M_CORD = flat_mat('cord', (0.03, 0.03, 0.03), 0.6)

# ---------------- geometry helpers ----------------
def quad(name, pts, mat):
    me = bpy.data.meshes.new(name); me.from_pydata([Vector(p) for p in pts], [], [(0, 1, 2, 3)])
    me.update(); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob)
    me.materials.append(mat); return ob

def box(name, c, s, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c)
    ob = bpy.context.active_object; ob.name = name; ob.scale = s
    ob.data.materials.append(mat); return ob

def wall_y(y, x0, x1, z0, z1, mat, face_pos, holes=()):
    """wall at constant y spanning x0..x1, z0..z1; holes as (hx0,hx1,hz0,hz1). Face normal +y if face_pos."""
    xs = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]})
    zs = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]})
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i+1]) / 2, (zs[j] + zs[j+1]) / 2
            if any(h[0] < cx < h[1] and h[2] < cz < h[3] for h in holes): continue
            a, b, c_, d = (xs[i], y, zs[j]), (xs[i+1], y, zs[j]), (xs[i+1], y, zs[j+1]), (xs[i], y, zs[j+1])
            quad('w', [a, b, c_, d] if not face_pos else [a, d, c_, b], mat)

def wall_x(x, y0, y1, z0, z1, mat, face_pos):
    a, b, c, d = (x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)
    quad('w', [a, b, c, d] if face_pos else [a, d, c, b], mat)

def horiz(z, x0, x1, y0, y1, mat, up=True):
    a, b, c, d = (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)
    quad('h', [a, b, c, d] if up else [a, d, c, b], mat)

# corridor
CW, CY0, CY1, CH = 1.0, -1.0, 6.0, 2.6
DOOR = (-0.45, 0.45, 0.0, 2.1)
horiz(0, -CW, CW, CY0, CY1, M_FLOOR, True)
horiz(CH, -CW, CW, CY0, CY1, M_CEIL, False)
wall_x(CW, CY0, CY1, 0, CH, M_WALL, False)
wall_x(-CW, CY0, CY1, 0, CH, M_WALL, True)
wall_y(CY0, -CW, CW, 0, CH, M_WALL, True)
wall_y(CY1, -CW, CW, 0, CH, M_WALL, False, [DOOR])
# door frame
for sx in (-1, 1):
    box('jamb', (sx * 0.48, 6.0, 1.06), (0.06, 0.16, 2.12), M_FRAME)
box('head', (0, 6.0, 2.13), (1.02, 0.16, 0.07), M_FRAME)
# room
RX0, RX1, RY0, RY1, RH = -2.4, 2.4, 6.0, 10.6, 2.8
WIN = (-1.6, -0.4, 1.0, 2.1)
horiz(0, RX0, RX1, RY0, RY1, M_WOOD, True)
horiz(RH, RX0, RX1, RY0, RY1, M_CEIL, False)
wall_x(RX1, RY0, RY1, 0, RH, M_RWALL, False)
wall_x(RX0, RY0, RY1, 0, RH, M_RWALL, True)
wall_y(RY0 + 0.001, RX0, RX1, 0, RH, M_RWALL, True, [DOOR])
wall_y(RY1, RX0, RX1, 0, RH, M_RWALL, False, [WIN])
# window frame + night sky
for x in (-1.6, -1.0, -0.4):
    box('wf', (x, RY1, 1.55), (0.05, 0.1, 1.15), M_FRAME)
for z in (1.0, 1.55, 2.1):
    box('wf', (-1.0, RY1, z), (1.25, 0.1, 0.05), M_FRAME)
if not os.path.exists(A + '/night.png'):
    import subprocess; subprocess.run(['python3', ROOT + '/make_night.py'], cwd=ROOT)
ns = quad('night', [(-2.2, 11.4, 0.3), (0.2, 11.4, 0.3), (0.2, 11.4, 2.8), (-2.2, 11.4, 2.8)], emit_mat('sky', (1, 1, 1), 1.6, A + '/night.png'))
ns.data.uv_layers.new(); uv = ns.data.uv_layers[0].data
for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv[i].uv = c

# rug (real Bijar photo)
RUGIMG = A + '/bijar_rug.jpg'
rm_ = bpy.data.materials.new('rug'); rm_.use_nodes = True
it = rm_.node_tree.nodes.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(RUGIMG)
rm_.node_tree.links.new(it.outputs['Color'], rm_.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
rm_.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.95
iw, ih = it.image.size
RUG_C, RUG_L = Vector((-0.55, 8.35)), 2.6
rw = RUG_L * min(iw, ih) / max(iw, ih)
rug = quad('rug', [(RUG_C.x - rw/2, RUG_C.y - RUG_L/2, 0.008), (RUG_C.x + rw/2, RUG_C.y - RUG_L/2, 0.008),
                   (RUG_C.x + rw/2, RUG_C.y + RUG_L/2, 0.008), (RUG_C.x - rw/2, RUG_C.y + RUG_L/2, 0.008)], rm_)
rug.data.uv_layers.new(); uv = rug.data.uv_layers[0].data
corn = [(0, 0), (1, 0), (1, 1), (0, 1)] if ih >= iw else [(1, 0), (1, 1), (0, 1), (0, 0)]
for i, c in enumerate(corn): uv[i].uv = c

# ---------------- props ----------------
def load_model(name, center, rotz=0.0, length=None, height=None, zfloor=0.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{A}/m/{name}/{name}.gltf')
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name + '_root', None); sc.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    def bb():
        pts = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]
        return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
    lo, hi = bb(); dim = hi - lo
    s = 1.0
    if length: s = length / max(dim.x, dim.y)
    if height: s = height / dim.z
    root.scale = (s, s, s); root.rotation_euler = (0, 0, rotz)
    bpy.context.view_layer.update(); lo, hi = bb()
    root.location += Vector((center[0] - (lo.x + hi.x) / 2, center[1] - (lo.y + hi.y) / 2, zfloor - lo.z))
    bpy.context.view_layer.update(); return root, bb()

def dims(name):
    r, (lo, hi) = load_model(name, (50, 50))
    d = hi - lo
    for o in [r] + list(r.children_recursive): bpy.data.objects.remove(o, do_unlink=True)
    return d
bd = dims('GothicBed_01')
bed_rot = 0.0 if bd.y >= bd.x else math.pi / 2
bed, (blo, bhi) = load_model('GothicBed_01', (1.6, 9.55), bed_rot, length=2.1)
table, (tlo, thi) = load_model('WoodenTable_01', (1.85, 6.95), math.pi / 2, length=1.1)
chair, _ = load_model('WoodenChair_01', (1.2, 7.0), -math.pi / 2, height=0.95)
lamp, _ = load_model('desk_lamp_arm_01', (2.05, 7.25), math.pi, height=0.45, zfloor=thi.z)
note, _ = load_model('binder_notebook', (1.75, 6.85), 0.3, length=0.3, zfloor=thi.z)
night, (nlo, nhi) = load_model('ClassicNightstand_01', (0.45, 10.32), math.pi, height=0.6)

# mattress height from a ray cast
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
hit, loc, *_ = sc.ray_cast(dg, Vector((1.6, 9.4, 1.2)), Vector((0, 0, -1)))
BED_TOP = loc.z if hit else 0.6
print('BED_TOP', BED_TOP, 'bed bb', blo, bhi)

# ---------------- lights ----------------
def bulb(name, pos, energy, color=(1.0, 0.78, 0.5), cord_top=None):
    L = bpy.data.lights.new(name, 'POINT'); L.energy = energy; L.color = color; L.shadow_soft_size = 0.06
    ob = bpy.data.objects.new(name, L); ob.location = pos; sc.collection.objects.link(ob)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=pos, segments=16, ring_count=8)
    g = bpy.context.active_object; g.data.materials.append(emit_mat(name + 'g', color, 6.0))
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
moon = bpy.data.lights.new('moon', 'AREA'); moon.energy = 90; moon.size = 1.2; moon.color = (0.55, 0.68, 1.0)
mo = bpy.data.objects.new('moon', moon); mo.location = (-1.0, 11.2, 1.6); sc.collection.objects.link(mo)
mo.rotation_euler = (math.radians(-75), 0, 0)
fill = bpy.data.lights.new('fill', 'AREA'); fill.energy = 25; fill.size = 3; fill.color = (0.7, 0.75, 0.9)
fo = bpy.data.objects.new('fill', fill); fo.location = (0, 1.0, 2.5); sc.collection.objects.link(fo)
# flicker on corridor bulb 2
for f in range(1, NF + 1, 2):
    t = T0 + (f - 1) / FPS
    k = 1.0 if (math.sin(t * 7.3) + math.sin(t * 13.1)) > -1.4 else 0.25
    b2.data.energy = 35 * k; b2.data.keyframe_insert('energy', frame=f)

# ---------------- lyrics ----------------
G = json.load(open(ROOT + '/glyphs.json', encoding='utf-8'))
WORDS = []
def phrase(lines, times, origin, right, up, em, reds=(), gap=0.28, depth=0.13, lh=1.02):
    """lines: list of word lists (RTL); origin = baseline centre of the first line."""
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
            ob.data.materials.append(M_RED if w in reds else M_TXT)
            M = rot.copy(); M.translation = base + right * (cx * em) + up * (0.25 * em) + nrm * (d / 2 + 0.003)
            ob.matrix_world = M
            WORDS.append((ob, t))

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
NX, NY = (-1, 0, 0), (0, -1, 0)
phrase([['شب', 'که'], ['میشه']], [8.4, 9.22, 9.42], (0, 2.55, 0.0), X, Y, 0.62)
phrase([['من'], ['مینویسم']], [10.3, 10.8], (CW, 3.75, 1.75), NY, Z, 0.55)
phrase([['تو', 'بگیر'], ['بخواب،']], [12.26, 12.88, 13.48], (-CW, 4.55, 1.75), Y, Z, 0.52)
phrase([['گفتم', 'که']], [14.46, 15.4], (0, 5.35, 0.0), X, Y, 0.62, reds=('گفتم', 'که'))
phrase([['من', 'مالِ'], ['خواب', 'نیستم']], [16.16, 16.52, 16.76, 17.12], (1.6, 9.75, 1.2 + 1.02 * 0.42), X, Z, 0.42, reds=('خواب',))
phrase([['شماره', 'یک'], ['بیداره']], [18.3, 19.06, 19.24], (RX1, 7.95, 2.2), NY, Z, 0.46, reds=('بیداره',))
phrase([['شب', 'که', 'میشه'], ['بگو،']], [20.4, 21.24, 21.56, 22.16], (RX0, 8.6, 1.95), Y, Z, 0.52)
phrase([['با', 'کی'], ['بخوابم؟']], [23.3, 23.62, 23.94], (-0.55, 8.75, 0.012), X, Y, 0.6, reds=('کی', 'بخوابم؟'))

for ob, t in WORDS:
    f0 = t2f(t)
    for f, s in [(max(1, f0 - 3), 0.0), (f0 + 2, 1.12), (f0 + 5, 1.0)]:
        ob.scale = (s, s, s); ob.keyframe_insert('scale', frame=f)
    if f0 - 3 > 1:
        ob.scale = (0, 0, 0); ob.keyframe_insert('scale', frame=1)

# ---------------- camera ----------------
KEYS = [  # t, position, look target
    (5.0,  (0.0, -0.75, 1.55), (0.0, 6.0, 1.2)),
    (6.0,  (0.0, -0.65, 1.55), (0.0, 6.0, 1.2)),
    (7.8,  (0.0, -0.2, 1.55), (0.0, 2.8, 0.3)),
    (8.7,  (0.0, 0.25, 1.55), (0.0, 2.35, 0.0)),
    (9.8,  (0.0, 0.75, 1.5), (0.0, 2.3, 0.0)),
    (10.4, (-0.45, 1.3, 1.55), (CW, 3.75, 1.5)),
    (11.4, (-0.55, 1.6, 1.55), (CW, 3.75, 1.5)),
    (12.3, (0.45, 2.9, 1.55), (-CW, 4.55, 1.5)),
    (13.9, (0.55, 3.15, 1.55), (-CW, 4.55, 1.5)),
    (14.6, (0.0, 3.5, 1.55), (0.0, 5.25, 0.0)),
    (15.6, (0.0, 3.95, 1.55), (0.0, 5.3, 0.0)),
    (16.3, (0.1, 5.4, 1.6), (0.9, 8.6, 1.0)),
    (17.0, (0.3, 6.45, 1.75), (1.6, 9.75, 1.25)),
    (17.8, (0.4, 6.8, 1.75), (1.6, 9.75, 1.25)),
    (18.5, (0.2, 7.0, 1.65), (RX1, 7.95, 1.75)),
    (19.9, (0.1, 7.2, 1.65), (RX1, 7.95, 1.75)),
    (20.6, (0.4, 7.9, 1.6), (RX0, 8.6, 1.65)),
    (22.6, (0.3, 8.1, 1.6), (RX0, 8.6, 1.65)),
    (23.3, (-0.4, 6.95, 1.7), (-0.55, 8.55, 0.0)),
    (25.2, (-0.45, 6.8, 1.75), (-0.55, 8.55, 0.0)),
    (26.0, (-0.45, 6.78, 1.75), (-0.55, 8.55, 0.0)),
]
def catmull(t):
    ts = [k[0] for k in KEYS]
    i = max(1, min(len(KEYS) - 3, int(np.searchsorted(ts, t)) - 1))
    t1, t2 = ts[i], ts[i + 1]
    u = min(max((t - t1) / (t2 - t1), 0), 1)
    u = u * u * (3 - 2 * u) * 0.35 + u * 0.65  # ease
    res = []
    for j in (1, 2):
        p0, p1, p2, p3 = [Vector(KEYS[k][j]) for k in (i - 1, i, i + 1, i + 2)]
        res.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    return res
cd = bpy.data.cameras.new('cam'); cd.lens = 17; cd.sensor_width = 36; cd.clip_start = 0.03
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
rng = np.random.default_rng(7)
def smooth_noise(n, sigma):
    x = rng.normal(0, 1, n + 80); k = np.exp(-np.linspace(-3, 3, 41) ** 2); k /= k.sum()
    return np.convolve(x, k, 'same')[40:40 + n] * sigma
nx, ny, nz, nr = (smooth_noise(NF + 2, s) for s in (0.05, 0.05, 0.04, 0.10))
prev = None
for f in range(1, NF + 1):
    t = T0 + (f - 1) / FPS
    p, tg = catmull(t)
    speed = (p - prev).length * FPS if prev is not None else 0.0; prev = p.copy()
    walk = min(speed / 0.6, 1.0)
    p = p + Vector((nx[f] * 0.25 + 0.012 * walk * math.sin(t * 2 * math.pi * 0.95), ny[f] * 0.2, nz[f] * 0.25 + 0.018 * walk * abs(math.sin(t * 2 * math.pi * 0.95))))
    d = (tg - p).normalized()
    q = d.to_track_quat('-Z', 'Y').to_euler()
    q.rotate_axis('Z', nr[f] * 0.25)
    cam.location = p; cam.rotation_euler = q
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
for fc in cam.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ---------------- run ----------------
sc.frame_start, sc.frame_end = 1, NF
mode = argv[0] if argv else 'still'
if mode == 'still':
    os.makedirs(ROOT + '/stills', exist_ok=True)
    for ts in argv[1:]:
        f = t2f(float(ts)); sc.frame_set(f)
        sc.render.filepath = f'{ROOT}/stills/s_{float(ts):05.2f}.png'
        bpy.ops.render.render(write_still=True)
elif mode == 'anim':
    os.makedirs(ROOT + '/frames', exist_ok=True)
    sc.frame_start, sc.frame_end = int(argv[1]), int(argv[2])
    sc.render.filepath = ROOT + '/frames/'
    sc.render.use_overwrite = False
    bpy.ops.render.render(animation=True)
elif mode == 'save':
    bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/scene.blend')
elif mode == 'dbg':
    cd2 = bpy.data.cameras.new('top'); cd2.type = 'ORTHO'; cd2.ortho_scale = 2.0
    c2 = bpy.data.objects.new('top', cd2); sc.collection.objects.link(c2); sc.camera = c2
    c2.location = (0, 2.45, 2.0); c2.rotation_euler = (0, 0, 0)
    sc.frame_set(t2f(12)); sc.render.resolution_x, sc.render.resolution_y = 600, 400
    sc.render.filepath = ROOT + '/stills/dbg.png'; bpy.ops.render.render(write_still=True)
