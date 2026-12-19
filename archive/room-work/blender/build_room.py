"""Rebuild the student bedroom (layout of web/viewer/viewer.js + room.js + daylight.js) in Blender and render it with Cycles.

Run:  /home/agent/bvenv/bin/python build_room.py -- --out /path/render.png [--samples 64] [--scale 1.0] [--blend /path/room.blend] [--no-render]
Coordinates: the JS helper B(x,y,z) = Vector3(x, z, -y) is exactly the glTF Y-up <-> Blender Z-up conversion, so every
position/rotation in the web code (written in "Blender space") is used here unchanged.
"""
import bpy, sys, os, math, time
import numpy as np
from mathutils import Vector, Matrix, Euler

ROOT = '/home/agent/work/wM'
OBJ = ROOT + '/objects'
HERE = os.path.dirname(os.path.abspath(__file__))
TEXDIR = os.path.join(HERE, 'tex')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(name, default, cast=str):
    return cast(argv[argv.index(name) + 1]) if name in argv else default
SAMPLES = arg('--samples', 64, int)
SCALE = arg('--scale', 1.0, float)
OUTPNG = arg('--out', '/tmp/render.png')
BLEND = arg('--blend', '')
NO_RENDER = '--no-render' in argv
DEG = math.pi / 180
WIDEN = 0.7
RIGHT_WALL = 1.8 + WIDEN
os.makedirs(TEXDIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ----------------------------------------------------------------------------------------------- import helpers
def import_glb(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]

def place(key, path, pos, rot=0.0, scale=1.0):
    objs = import_glb(path)
    root = bpy.data.objects.new('P_' + key, None)
    bpy.context.collection.objects.link(root)
    root.location = pos
    root.rotation_euler = (0, 0, rot * DEG)
    root.scale = (scale,) * 3
    for o in objs:
        if o.parent is None:
            o.parent = root
    return root, objs

def bake_world(o):
    """Detach from parents keeping the world transform."""
    mw = o.matrix_world.copy()
    o.parent = None
    o.matrix_world = mw

# ----------------------------------------------------------------------------------------------- the shell
room_objs = import_glb(OBJ + '/room/room.glb')
for o in room_objs:
    if o.type != 'EMPTY' or o.name.startswith('ph_'):
        pass
def prune(objs, pred):
    keep = []
    for o in objs:
        if pred(o.name):
            bpy.data.objects.remove(o)
        else:
            keep.append(o)
    return keep
room_objs = prune(room_objs, lambda n: n.startswith('ph_') or n.startswith('step_prop_arcade'))
bpy.context.view_layer.update()
for o in room_objs:
    bake_world(o)
REPLACED = ('obj_room_shelf_A', 'obj_room_shelf_B', 'obj_room_shelf_books', 'obj_room_backpack', 'obj_room_calendar',
            'obj_room_bed_frame', 'obj_room_mattress', 'obj_room_duvet', 'obj_room_pillow', 'obj_room_scuff_bed',
            'obj_room_socket')
room_objs = prune(room_objs, lambda n: n.startswith(REPLACED))
# widen the shell: everything right of x = 1.05 moves out by 0.7 (stair side wall excluded, like room.js)
for o in room_objs:
    if o.type != 'MESH' or 'stair_sidewall' in o.name:
        continue
    me = o.data
    me.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    for v in me.vertices:
        if v.co.x > 1.05:
            v.co.x += WIDEN
    me.update()
for o in room_objs:
    if o.name == 'obj_room_poster_chess':
        o.location.y -= 0.96     # glTF z += 0.96  ==  Blender y -= 0.96
# a post-it of orientation: hide the arcade-less step props? (kept: bank doc + cardboard box on the stairs)

# ----------------------------------------------------------------------------------------------- the furniture
L = {'desk': ([-.95, 1.29, 0], 0), 'chair': ([-.86, .66, 0], 180), 'laptop': ([-.8, 1.24, .75], 0),
     'lamp': ([-1.45, 1.5, .75], -30), 'cube': ([-1.02, 1.42, .75], 17), 'mug': ([-.48, 1.1, .75], 35),
     'chess': ([-1.3, 1.21, .75], 8), 'whiteboard': ([-1.8, .3, .9], 90), 'telescope': ([.3, 1.1, 0], 90),
     'envelope': ([-.45, 1.3, .75], 86)}
files = {'desk': 'desk_chair/desk', 'chair': 'walnut_chair/walnut_chair', 'laptop': 'laptop/laptop', 'lamp': 'lamp/lamp',
         'cube': 'desk_props/rubiks_cube', 'mug': 'desk_props/coffee_mug', 'chess': 'chess/chess',
         'whiteboard': 'whiteboard/whiteboard', 'telescope': 'telescope/telescope', 'envelope': 'desk_props/envelope'}
roots = {}
for k, (p, r) in L.items():
    roots[k], _ = place(k, f'{OBJ}/{files[k]}.glb', p, r)
roots['pencup'], _ = place('pencup', OBJ + '/desk_props/pen_cup.glb', [-1.5, 1.2, .75])
roots['notes'], _ = place('notes', OBJ + '/desk_props/sticky_notes.glb', [-.62, 1.02, .75], -12)
shelfD = 0.227 / 2
roots['bookshelf'], _ = place('bookshelf', OBJ + '/bookshelf/bookshelf.glb', [1.45, 1.6, 0])
roots['wardrobe'], _ = place('wardrobe', OBJ + '/wardrobe/wardrobe.glb', [RIGHT_WALL - 0.275, 0.64, 0], -90)
roots['bike'], _ = place('bike', OBJ + '/road_bike/road_bike.glb', [RIGHT_WALL - 0.30, -0.74, 0], 90)
roots['shelfA'], _ = place('shelfA', OBJ + '/wall_shelf/wall_shelf.glb', [-1.0, 1.6 - shelfD, 1.328])
roots['shelfB'], _ = place('shelfB', OBJ + '/wall_shelf/wall_shelf.glb', [RIGHT_WALL - shelfD, -0.66, 1.328], -90)
roots['booksA'], _ = place('booksA', OBJ + '/shelf_books_a/shelf_books_a.glb', [-1.07, 1.515, 1.55])
roots['booksB'], _ = place('booksB', OBJ + '/shelf_books_b/shelf_books_b.glb', [RIGHT_WALL - 0.085, -0.66, 1.55], -90)
roots['bag'], _ = place('bag', OBJ + '/school_bag/school_bag.glb', [0.30, -1.02, 0], 90)
roots['calendar'], _ = place('calendar', OBJ + '/wall_calendar/wall_calendar.glb', [-1.79, 1.27, 1.12], 90)
roots['bed'], _ = place('bed', OBJ + '/platform_bed/platform_bed.glb', [-0.815, -1.055, 0])
roots['notebook'], _ = place('notebook', OBJ + '/research_notebook/research_notebook.glb', [-0.50, 1.465, 0.75], -6)
roots['avatar'], avatar_objs = place('avatar', OBJ + '/person/person.glb', [-.86, .68, 0], 180)
# the viewer plays person.glb's clip; take its first frame
scene.frame_set(1)
bpy.context.view_layer.update()

# ----------------------------------------------------------------------------------------------- noise helpers (numpy)
def lowpass_noise(shape, sigma, seed):
    rng = np.random.default_rng(seed)
    n = rng.standard_normal(shape)
    fy = np.fft.fftfreq(shape[0])[:, None]; fx = np.fft.fftfreq(shape[1])[None, :]
    k = np.exp(-(fx ** 2 + fy ** 2) * (2 * (np.pi * sigma) ** 2))
    out = np.real(np.fft.ifft2(np.fft.fft2(n) * k))
    return out / (out.std() + 1e-9)

def fbm(shape, base, seed, octaves=4):
    t = 0
    for i in range(octaves):
        t = t + lowpass_noise(shape, base / (2 ** i), seed + i) / (1.7 ** i)
    return t / t.std()

def make_image(name, arr, srgb=True):
    """arr: HxWx3 float (0..1), top row first."""
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False, float_buffer=False)
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = arr
    img.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    img.pixels.foreach_set(np.ascontiguousarray(rgba[::-1]).ravel())
    img.filepath_raw = os.path.join(TEXDIR, name + '.png')
    img.file_format = 'PNG'
    img.save()
    return img

# ----------------------------------------------------------------------------------------------- oak chevron floor
FLOOR_W, FLOOR_H = 2.4, 2.04       # metres per tile  (8 columns x 12 planks)
def floor_maps():
    W, H = 1800, 1530
    x = (np.arange(W) + 0.5) / W * FLOOR_W
    y = (np.arange(H) + 0.5) / H * FLOOR_H
    X, Y = np.meshgrid(x, y)
    colw, pitch = 0.30, 0.17
    col = np.floor(X / colw).astype(int)
    xin = X - col * colw
    t = np.where(col % 2 == 0, xin, colw - xin)
    s = Y + t
    k = np.floor(s / pitch).astype(int)
    v = (s - k * pitch) / pitch                       # 0..1 across the plank
    a = xin / colw                                   # 0..1 along the plank
    plank = (col * 7919 + (k % 12) * 104729) % 100003
    rr = lambda m: ((plank * m) % 1009) / 1009.0
    tone = rr(31) - 0.5; hue = rr(17) - 0.5
    # grain: stripes running along the plank, bent by low frequency noise
    along = np.where(col % 2 == 0, 1.0, -1.0)
    n1 = fbm((H, W), 40, 3, 3)
    n2 = fbm((H, W), 6, 8, 3)
    gcoord = (v * 14 + n1 * 0.9 + rr(5) * 40)
    grain = 0.5 + 0.5 * np.sin(gcoord * 2 * np.pi * 0.9)
    grain = grain ** 1.6
    fine = fbm((H, W), 1.6, 21, 2)
    base = np.array([0.52, 0.31, 0.14])
    lum = 1.0 + tone * 0.30 + (grain - 0.4) * 0.22 + n2 * 0.03 + fine * 0.012
    col3 = base[None, None, :] * lum[..., None]
    col3[..., 0] *= 1 + hue * 0.10; col3[..., 2] *= 1 - hue * 0.16
    groove_v = np.minimum(v, 1 - v) * pitch                # metres from the plank edge (perp. to grain, in y units)
    groove_a = np.minimum(xin, colw - xin)
    groove = np.exp(-np.minimum(groove_v * 0.7071, groove_a * 0.7071) ** 2 / (2 * 0.0007 ** 2))
    groove = np.clip(np.maximum(groove, np.exp(-(groove_a) ** 2 / (2 * 0.0007 ** 2))), 0, 1)
    col3 *= (1 - 0.65 * groove)[..., None]
    rough = 0.50 + 0.12 * (1 - grain) + 0.05 * n2 / 3 + 0.35 * groove
    height = 0.5 - 0.5 * groove + 0.04 * (grain - 0.5) + 0.01 * fine
    return np.clip(col3, 0, 1) ** (1 / 2.2), np.clip(rough, 0, 1), np.clip(height, 0, 1)

# ----------------------------------------------------------------------------------------------- shader helpers
def nodes_of(mat):
    mat.use_nodes = True
    return mat.node_tree.nodes, mat.node_tree.links

def principled(mat):
    nodes, links = nodes_of(mat)
    for n in nodes:
        if n.type == 'BSDF_PRINCIPLED':
            return n
    return None

def clear(mat):
    nodes, links = nodes_of(mat)
    nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial')
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    links.new(bsdf.outputs[0], out.inputs[0])
    return nodes, links, bsdf, out

def set_in(bsdf, name, val):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = val

def add_bump(mat, strength=0.2, scale=300.0, distance=0.002, coord='Object', stretch=(1, 1, 1), detail=6.0):
    nodes, links = nodes_of(mat)
    b = principled(mat)
    tc = nodes.new('ShaderNodeTexCoord')
    mp = nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch
    nz = nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
    bp = nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = distance
    links.new(tc.outputs[coord], mp.inputs[0]); links.new(mp.outputs[0], nz.inputs['Vector'])
    links.new(nz.outputs['Fac'], bp.inputs['Height'])
    if b.inputs['Normal'].is_linked:
        links.new(b.inputs['Normal'].links[0].from_socket, bp.inputs['Normal'])
    links.new(bp.outputs['Normal'], b.inputs['Normal'])

def tint(mat, rgb, rough=None, bump=None):
    """Multiply the base colour by rgb (linear) the way the JS palette pass does."""
    nodes, links = nodes_of(mat)
    b = principled(mat)
    if b is None:
        return
    mix = nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    mix.inputs['B'].default_value = (rgb[0], rgb[1], rgb[2], 1)
    inp = b.inputs['Base Color']
    if inp.is_linked:
        links.new(inp.links[0].from_socket, mix.inputs['A'])
    else:
        mix.inputs['A'].default_value = inp.default_value
    links.new(mix.outputs['Result'], inp)
    if rough is not None:
        for l in list(b.inputs['Roughness'].links):
            links.remove(l)
        b.inputs['Roughness'].default_value = rough

def flat_color(mat, srgb, rough=0.9, **kw):
    nodes, links, b, out = clear(mat)
    lin = [c ** 2.2 for c in srgb]
    b.inputs['Base Color'].default_value = (*lin, 1)
    b.inputs['Roughness'].default_value = rough
    for k, v in kw.items():
        set_in(b, k.replace('_', ' '), v)
    return b

def glass_shader(mat, tint_rgb=(0.95, 1.0, 1.0)):
    """Transparent to shadow rays (so sunlight enters), a faint fresnel reflection to camera rays."""
    nodes, links = nodes_of(mat)
    nodes.clear()
    out = nodes.new('ShaderNodeOutputMaterial')
    tr = nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*tint_rgb, 1)
    gl = nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.02
    fr = nodes.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.5
    m1 = nodes.new('ShaderNodeMixShader')
    lp = nodes.new('ShaderNodeLightPath')
    m2 = nodes.new('ShaderNodeMixShader')
    tr2 = nodes.new('ShaderNodeBsdfTransparent')
    links.new(fr.outputs[0], m1.inputs[0]); links.new(tr.outputs[0], m1.inputs[1]); links.new(gl.outputs[0], m1.inputs[2])
    links.new(lp.outputs['Is Shadow Ray'], m2.inputs[0]); links.new(m1.outputs[0], m2.inputs[1]); links.new(tr2.outputs[0], m2.inputs[2])
    links.new(m2.outputs[0], out.inputs[0])

# ----------------------------------------------------------------------------------------------- materials pass
mats = {m.name: m for m in bpy.data.materials}
def M(name):
    for k, v in bpy.data.materials.items():
        if k == name or k.startswith(name + '.'):
            return v
    return None

# oak floor ------------------------------------------------------------------------
fc, fr_, fh = floor_maps()
img_c = make_image('floor_color', fc)
img_r = make_image('floor_rough', np.repeat(fr_[..., None], 3, 2), srgb=False)
img_h = make_image('floor_height', np.repeat(fh[..., None], 3, 2), srgb=False)
floor_mat = bpy.data.materials.new('OakChevron')
nodes, links, b, out = clear(floor_mat)
uvn = nodes.new('ShaderNodeUVMap')
def imgnode(img):
    n = nodes.new('ShaderNodeTexImage'); n.image = img; n.interpolation = 'Cubic'; n.extension = 'REPEAT'
    links.new(uvn.outputs[0], n.inputs[0]); return n
nc, nr, nh = imgnode(img_c), imgnode(img_r), imgnode(img_h)
links.new(nc.outputs['Color'], b.inputs['Base Color'])
links.new(nr.outputs['Color'], b.inputs['Roughness'])
bp = nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.003
links.new(nh.outputs['Color'], bp.inputs['Height']); links.new(bp.outputs['Normal'], b.inputs['Normal'])
set_in(b, 'Specular IOR Level', 0.5)
set_in(b, 'Coat Weight', 0.15); set_in(b, 'Coat Roughness', 0.25)   # satin lacquer
for o in room_objs:
    if o.name == 'obj_room_floor':
        o.data.materials.clear(); o.data.materials.append(floor_mat)
        uv = o.data.uv_layers.active or o.data.uv_layers.new(name='UVMap')
        for loop in o.data.loops:
            co = o.data.vertices[loop.vertex_index].co
            uv.data[loop.index].uv = (co.x / FLOOR_W + 0.37, co.y / FLOOR_H + 0.11)

# wall plaster ----------------------------------------------------------------------
wall = M('M_room_wall_plaster')
nodes, links, b, out = clear(wall)
geo = nodes.new('ShaderNodeNewGeometry')
sep = nodes.new('ShaderNodeSeparateXYZ'); links.new(geo.outputs['Position'], sep.inputs[0])
sepn = nodes.new('ShaderNodeSeparateXYZ'); links.new(geo.outputs['Normal'], sepn.inputs[0])
# accent (back wall, y > 1.45, faces +/-y)
c1 = nodes.new('ShaderNodeMath'); c1.operation = 'GREATER_THAN'; c1.inputs[1].default_value = 1.45; links.new(sep.outputs['Y'], c1.inputs[0])
ab = nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; links.new(sepn.outputs['Y'], ab.inputs[0])
c2 = nodes.new('ShaderNodeMath'); c2.operation = 'GREATER_THAN'; c2.inputs[1].default_value = 0.7; links.new(ab.outputs[0], c2.inputs[0])
mu = nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; links.new(c1.outputs[0], mu.inputs[0]); links.new(c2.outputs[0], mu.inputs[1])
# painterly low-frequency mottling so the paint is never a flat fill
tc = nodes.new('ShaderNodeTexCoord')
nzl = nodes.new('ShaderNodeTexNoise'); nzl.inputs['Scale'].default_value = 1.3; nzl.inputs['Detail'].default_value = 3
links.new(tc.outputs['Object'], nzl.inputs['Vector'])
white = (0.93 ** 2.2, 0.90 ** 2.2, 0.84 ** 2.2, 1)
sage = (0.93 ** 2.2 * 0.50, 0.90 ** 2.2 * 0.66, 0.84 ** 2.2 * 0.50, 1)
mixc = nodes.new('ShaderNodeMix'); mixc.data_type = 'RGBA'
mixc.inputs['A'].default_value = white; mixc.inputs['B'].default_value = sage
links.new(mu.outputs[0], mixc.inputs['Factor'])
mott = nodes.new('ShaderNodeMix'); mott.data_type = 'RGBA'; mott.blend_type = 'MULTIPLY'
mott.inputs['Factor'].default_value = 0.10
mr = nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.35; mr.inputs['From Max'].default_value = 0.65
mr.inputs['To Min'].default_value = 0.85; mr.inputs['To Max'].default_value = 1.1
links.new(nzl.outputs['Fac'], mr.inputs['Value'])
links.new(mixc.outputs['Result'], mott.inputs['A'])
links.new(mr.outputs['Result'], mott.inputs['B'])
links.new(mott.outputs['Result'], b.inputs['Base Color'])
b.inputs['Roughness'].default_value = 0.88
set_in(b, 'Specular IOR Level', 0.35)
add_bump(wall, strength=0.12, scale=900.0, distance=0.0012, detail=5)

# cut faces: one consistent warm off-white (the wall tops + slab edge)
cut = M('M_room_cutface')
flat_color(cut, (0.80, 0.77, 0.72), 0.85)

# wood: the palette pass of daylight.js  (palette multipliers) + satin finish
for name, m in (('M_room_wood', (1.6, 1.4, 1.2)), ('M_room_wood_dark', (1.6, 1.4, 1.2)), ('M_bookshelf_wood', (1.9, 1.6, 1.3))):
    mm = M(name)
    if mm:
        tint(mm, m, rough=0.42)
        add_bump(mm, strength=0.05, scale=500, distance=0.0008, stretch=(1, 1, 30))
w = M('Scene_-_Root')    # wardrobe + calendar share this name
if w:
    tint(w, (2.0, 1.8, 1.6), rough=0.45)
for mm in bpy.data.materials:
    if mm.name.startswith('Scene_-_Root') and mm is not w:
        tint(mm, (2.0, 1.8, 1.6), rough=0.45)

# bed upholstery: sage fabric with a woven bump
bedm = M('Material')
if bedm:
    flat_color(bedm, (0.24 ** (1 / 2.2), 0.28 ** (1 / 2.2), 0.17 ** (1 / 2.2)), 0.95, Sheen_Weight=0.5, Sheen_Roughness=0.4)
    b = principled(bedm)
    nodes, links = nodes_of(bedm)
    tc = nodes.new('ShaderNodeTexCoord')
    wv1 = nodes.new('ShaderNodeTexWave'); wv1.wave_type = 'BANDS'; wv1.bands_direction = 'X'; wv1.inputs['Scale'].default_value = 900; wv1.inputs['Distortion'].default_value = 0.5
    wv2 = nodes.new('ShaderNodeTexWave'); wv2.wave_type = 'BANDS'; wv2.bands_direction = 'Y'; wv2.inputs['Scale'].default_value = 900; wv2.inputs['Distortion'].default_value = 0.5
    ad = nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY'
    nz = nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 25; nz.inputs['Detail'].default_value = 4
    ad2 = nodes.new('ShaderNodeMath'); ad2.operation = 'ADD'
    links.new(tc.outputs['Object'], wv1.inputs['Vector']); links.new(tc.outputs['Object'], wv2.inputs['Vector']); links.new(tc.outputs['Object'], nz.inputs['Vector'])
    links.new(wv1.outputs['Fac'], ad.inputs[0]); links.new(wv2.outputs['Fac'], ad.inputs[1])
    links.new(ad.outputs[0], ad2.inputs[0]); links.new(nz.outputs['Fac'], ad2.inputs[1]); ad2.inputs[1].default_value = 0
    bp = nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.0015
    links.new(ad2.outputs[0], bp.inputs['Height']); links.new(bp.outputs['Normal'], b.inputs['Normal'])

# rug: plain wool, soft fibre bump
rug = M('M_room_rug')
if rug:
    flat_color(rug, (0.84, 0.75, 0.60), 1.0, Sheen_Weight=0.6, Sheen_Roughness=0.5)
    add_bump(rug, strength=0.9, scale=1800, distance=0.004, detail=4)
    nodes, links = nodes_of(rug); b = principled(rug)
    tcr = nodes.new('ShaderNodeTexCoord'); nzr = nodes.new('ShaderNodeTexNoise'); nzr.inputs['Scale'].default_value = 7; nzr.inputs['Detail'].default_value = 5
    mxr = nodes.new('ShaderNodeMix'); mxr.data_type = 'RGBA'; mxr.blend_type = 'MULTIPLY'; mxr.inputs['Factor'].default_value = 0.5
    mrr = nodes.new('ShaderNodeMapRange'); mrr.inputs['From Min'].default_value = 0.3; mrr.inputs['From Max'].default_value = 0.7; mrr.inputs['To Min'].default_value = 0.7; mrr.inputs['To Max'].default_value = 1.1
    mxr.inputs['A'].default_value = b.inputs['Base Color'].default_value
    links.new(tcr.outputs['Object'], nzr.inputs['Vector']); links.new(nzr.outputs['Fac'], mrr.inputs['Value'])
    links.new(mrr.outputs['Result'], mxr.inputs['B']); links.new(mxr.outputs['Result'], b.inputs['Base Color'])

# glass everywhere -> shadow-transparent
for mm in list(bpy.data.materials):
    if 'glass' in mm.name.lower() and 'laptop' not in mm.name.lower():
        glass_shader(mm)

# laptop screen: matte, like the JS
for mm in bpy.data.materials:
    if mm.name.startswith('M_laptop_screen') and principled(mm):
        b = principled(mm); b.inputs['Roughness'].default_value = 1.0
        set_in(b, 'Emission Strength', 1.0)

# fabric/paper/leather roughness sanity: nothing is a mirror unless it is chrome/brass/glass
for mm in bpy.data.materials:
    b = principled(mm) if mm.use_nodes else None
    if not b:
        continue
    if not any(s in mm.name.lower() for s in ('chrome', 'brass', 'alu', 'steel', 'glass', 'lens', 'spring', 'hinge', 'wax', 'glaze', 'rod', 'frame', 'telescope')):
        if not b.inputs['Roughness'].is_linked and b.inputs['Roughness'].default_value < 0.3 and b.inputs['Metallic'].default_value < 0.5:
            b.inputs['Roughness'].default_value = 0.4

# the rest of the glTF materials: avoid the glTF-importer "specular 0.5, IOR 1.5" being too shiny on plain stuff
# (left alone otherwise)

# ----------------------------------------------------------------------------------------------- outside backdrop (camera-only card)
def backdrop_image():
    W, H = 2048, 1536
    yy = np.linspace(0, 1, H)[:, None] * np.ones((1, W))   # 0 top .. 1 bottom
    xx = np.linspace(0, 1, W)[None, :] * np.ones((H, 1))
    sky_top = np.array([0.20, 0.45, 0.85]); sky_hor = np.array([0.62, 0.80, 0.95])
    t = np.clip(yy / 0.42, 0, 1)[..., None]
    img = sky_top[None, None, :] * (1 - t) + sky_hor[None, None, :] * t
    cl = fbm((H, W), 120, 4, 4)
    cloud = np.clip((cl - 0.6) * 0.5, 0, 1) * np.clip(1 - yy / 0.45, 0, 1)
    img = img * (1 - cloud[..., None] * 0.75) + cloud[..., None] * 0.75
    def ridge(base, amp, seed, col, haze):
        nonlocal img
        prof = base + amp * (fbm((1, W), 90, seed, 4)[0] * 0.33)
        mask = (yy > prof[None, :])
        mask = mask.astype(float)[..., None]
        c = np.array(col)[None, None, :] * (1 - haze) + sky_hor * haze
        img = img * (1 - mask) + c * mask
    ridge(0.50, 0.10, 11, (0.50, 0.60, 0.72), 0.45)
    ridge(0.55, 0.06, 13, (0.38, 0.52, 0.46), 0.35)
    ridge(0.62, 0.03, 17, (0.30, 0.46, 0.28), 0.18)
    # meadow + fine trees noise at the bottom
    mask = (yy > 0.70)[..., None]
    gnd = np.array([0.34, 0.50, 0.24])[None, None, :] * (1 + 0.25 * fbm((H, W), 6, 31, 3)[..., None] * 0.4)
    img = img * (1 - mask) + gnd * mask
    # rooftops
    rng = np.random.default_rng(5)
    for _ in range(26):
        x0 = rng.uniform(0, 1); w = rng.uniform(0.02, 0.05); y0 = rng.uniform(0.74, 0.97); h = rng.uniform(0.03, 0.06)
        col = [(0.78, 0.45, 0.33), (0.85, 0.80, 0.70), (0.72, 0.38, 0.28)][rng.integers(0, 3)]
        m = ((xx > x0) & (xx < x0 + w) & (yy > y0) & (yy < y0 + h))[..., None]
        img = img * (1 - m) + np.array(col)[None, None, :] * m
    return np.clip(img, 0, 1)

bd_img = make_image('backdrop', backdrop_image() ** (1 / 2.2))
bd = bpy.data.materials.new('Backdrop')
nodes, links = nodes_of(bd); nodes.clear()
out = nodes.new('ShaderNodeOutputMaterial'); em = nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.6
ti = nodes.new('ShaderNodeTexImage'); ti.image = bd_img
links.new(ti.outputs['Color'], em.inputs['Color']); links.new(em.outputs[0], out.inputs[0])
bpy.ops.mesh.primitive_plane_add(size=1)
card = bpy.context.active_object; card.name = 'Backdrop'
card.data.materials.append(bd)
card.rotation_euler = (90 * DEG, 0, 0)          # faces -y
card.scale = (2.0, 2.2, 1)
card.location = (0.3, 2.0, 1.25)
card.visible_diffuse = card.visible_glossy = card.visible_transmission = card.visible_volume_scatter = card.visible_shadow = False

# ----------------------------------------------------------------------------------------------- invisible roof (shadow only)
bpy.ops.mesh.primitive_plane_add(size=1)
roof = bpy.context.active_object; roof.name = 'RoofOccluder'
roof.scale = (4.7, 3.4, 1); roof.location = (0.35, 0.0, 2.72)
rm = bpy.data.materials.new('roofmat'); flat_color(rm, (0.5, 0.5, 0.5))
roof.data.materials.append(rm)
roof.visible_camera = False
roof.visible_glossy = False   # keep it out of reflections too

# ----------------------------------------------------------------------------------------------- lights
# sun (JS: position (-0.9, 5.2, 6.3) -> target (-0.1, 0.1, 0))
sun_dir = Vector((-0.1, 0.1, 0)) - Vector((-0.9, 5.2, 6.3))
sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = arg('--sun', 9.0, float); sun.angle = 1.6 * DEG
sun.color = (1.0, 0.82, 0.60)
sun_ob = bpy.data.objects.new('Sun', sun); bpy.context.collection.objects.link(sun_ob)
sun_ob.rotation_euler = sun_dir.to_track_quat('-Z', 'Y').to_euler()

# window light portal (outside face of the window, pointing into the room)
port = bpy.data.lights.new('Portal', 'AREA'); port.shape = 'RECTANGLE'; port.size = 1.25; port.size_y = 1.3
port.cycles.is_portal = True
port_ob = bpy.data.objects.new('Portal', port); bpy.context.collection.objects.link(port_ob)
port_ob.location = (0.3, 1.78, 1.5); port_ob.rotation_euler = (-90 * DEG, 0, 0)

# soft fill from the open front (the room has no 4th wall: a big cool softbox where that window would be)
fill = bpy.data.lights.new('FrontFill', 'AREA'); fill.shape = 'RECTANGLE'; fill.size = 5.0; fill.size_y = 2.6
fill.energy = arg('--fill', 45, float); fill.color = (1.0, 0.96, 0.9)
fill_ob = bpy.data.objects.new('FrontFill', fill); bpy.context.collection.objects.link(fill_ob)
fill_ob.location = (0.35, -3.6, 2.3)
fill_ob.rotation_euler = (Vector((0.0, 1.0, -0.22)).to_track_quat('-Z', 'Y')).to_euler()
fill_ob.visible_camera = False if hasattr(fill_ob, 'visible_camera') else None

# ----------------------------------------------------------------------------------------------- world: Nishita sky (HDRI download is blocked by the proxy)
world = bpy.data.worlds.new('Sky'); scene.world = world
world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links
wn.clear()
sky = wn.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_elevation = 50 * DEG; sky.sun_rotation = arg('--sunrot', 0.0, float) * DEG
sky.sun_disc = False; sky.air_density = 1.0; sky.aerosol_density = 1.0; sky.ozone_density = 1.0
bgn = wn.new('ShaderNodeBackground'); bgn.inputs['Strength'].default_value = arg('--sky', 0.45, float)
wo = wn.new('ShaderNodeOutputWorld')
skytint = wn.new('ShaderNodeMix'); skytint.data_type = 'RGBA'; skytint.blend_type = 'MULTIPLY'; skytint.inputs['Factor'].default_value = 1.0
skytint.inputs['B'].default_value = (1.0, 0.90, 0.78, 1)     # keep the ambient light warm so sage/oak do not go teal
wl.new(sky.outputs[0], skytint.inputs['A']); wl.new(skytint.outputs['Result'], bgn.inputs[0])
# camera rays see a quiet neutral studio backdrop (a cutaway model has no "outside"); everything else keeps the physical sky
lpn = wn.new('ShaderNodeLightPath')
bg2 = wn.new('ShaderNodeBackground'); bg2.inputs['Color'].default_value = (0.86 ** 2.2, 0.84 ** 2.2, 0.80 ** 2.2, 1); bg2.inputs['Strength'].default_value = 1.0
mx = wn.new('ShaderNodeMixShader')
wl.new(lpn.outputs['Is Camera Ray'], mx.inputs[0]); wl.new(bgn.outputs[0], mx.inputs[1]); wl.new(bg2.outputs[0], mx.inputs[2])
wl.new(mx.outputs[0], wo.inputs[0])

# ----------------------------------------------------------------------------------------------- camera (viewer.js HERO)
HERO = dict(fov=32, az=8, el=35, dist=8.6, tgt=(0.3, -0.05, 1.2))
a, e, t, d = HERO['az'] * DEG, HERO['el'] * DEG, HERO['tgt'], HERO['dist']
cam_pos = Vector((t[0] + d * math.sin(a) * math.cos(e), t[1] - d * math.cos(a) * math.cos(e), t[2] + d * math.sin(e)))
cam = bpy.data.cameras.new('Hero'); cam.sensor_fit = 'VERTICAL'; cam.angle_y = HERO['fov'] * DEG
cam.clip_start = 0.1; cam.clip_end = 100
cam.dof.use_dof = False
cam_ob = bpy.data.objects.new('Hero', cam); bpy.context.collection.objects.link(cam_ob)
cam_ob.location = cam_pos
cam_ob.rotation_euler = (Vector(t) - cam_pos).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam_ob

# ----------------------------------------------------------------------------------------------- render settings
scene.render.engine = 'CYCLES'
cy = scene.cycles
cy.device = 'CPU'
cy.samples = SAMPLES
cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02; cy.adaptive_min_samples = 16
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 8; cy.diffuse_bounces = 5; cy.glossy_bounces = 4; cy.transmission_bounces = 6; cy.transparent_max_bounces = 16
cy.sample_clamp_indirect = 8.0; cy.sample_clamp_direct = 0
cy.caustics_reflective = False; cy.caustics_refractive = False
cy.blur_glossy = 0.5
scene.render.resolution_x = int(1440 * SCALE); scene.render.resolution_y = int(900 * SCALE); scene.render.resolution_percentage = 100
scene.render.filter_size = 1.3
scene.render.threads_mode = 'AUTO'
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = arg('--look', 'AgX - Punchy')
except Exception:
    pass
scene.view_settings.exposure = arg('--exp', 0.65, float)
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = OUTPNG

if BLEND:
    for img in bpy.data.images:
        if img.filepath_raw and not img.packed_file:
            try: img.pack()
            except Exception: pass
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
if not NO_RENDER:
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print('RENDER_SECONDS', round(time.time() - t0, 1))
    # light photographic finish: gentle vignette and fine grain (8-bit sRGB output)
    img = bpy.data.images.load(OUTPNG)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4)
    yy, xx = np.mgrid[0:h, 0:w]
    r2 = ((xx / w - 0.5) ** 2 * 1.0 + (yy / h - 0.5) ** 2 * 1.3)
    vig = 1.0 - 0.55 * r2 ** 1.2
    rng = np.random.default_rng(1)
    px[..., :3] = np.clip(px[..., :3] * vig[..., None] + rng.normal(0, 0.006, (h, w, 1)), 0, 1)
    img.pixels.foreach_set(px.ravel()); img.filepath_raw = OUTPNG; img.save()
