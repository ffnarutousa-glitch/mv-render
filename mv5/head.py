# v4 rebuild: Blender "game level" lyric walk. Run:
#  blender -b --factory-startup -P scene.py -- still 9.8 12.0
#  blender -b --factory-startup -P scene.py -- anim F0 F1
import bpy, bmesh, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import char
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.abspath(__file__))
A = ROOT + '/assets'
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SAMPLES = int(os.environ.get('SAMPLES', 8))
RX, RY = int(os.environ.get('RX', 480)), int(os.environ.get('RY', 854))
FPS, T0 = 24, 0.0
T_END = float(os.environ.get('T_END', 346.0))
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
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.25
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

