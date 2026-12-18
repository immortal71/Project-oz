# Hero desk prop detail pass: rebuilds laptop, lamp, mug from the repo GLBs with
# more detail, and models a phone and a mouse. Run with a Python that has bpy 5.x.
import bpy, bmesh, math, os, sys, json
import numpy as np
from mathutils import Vector
REPO = sys.argv[-2]; OUT = sys.argv[-1]
OBJ = os.path.join(REPO, 'objects')
rng = np.random.default_rng(7)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def tris(objs):
    n = 0
    for o in objs:
        if o.type == 'MESH':
            dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg)
            m = e.to_mesh(); n += sum(len(p.vertices) - 2 for p in m.polygons); e.to_mesh_clear()
    return n

def img(name, arr):
    """arr HxWx4 float 0..1, top row first"""
    h, w = arr.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(arr[::-1]).astype(np.float32).ravel())
    im.file_format = 'PNG'; im.pack()
    return im

def blur(a, r):
    # cheap separable box blur, 3 passes
    for _ in range(3):
        k = np.ones(2 * r + 1) / (2 * r + 1)
        a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode='wrap'), k, 'valid'), 0, a)
        a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, mode='wrap'), k, 'valid'), 1, a)
    return a

def noise(n, r):
    return blur(rng.random((n, n)), r)

def norm(a):
    return (a - a.min()) / (a.max() - a.min() + 1e-9)

def smudges(n, count, size):
    """fingerprint-like smudge mask: elliptical ridged blobs"""
    yy, xx = np.mgrid[0:n, 0:n] / n
    m = np.zeros((n, n))
    for _ in range(count):
        cx, cy = rng.random(2); a = rng.uniform(.6, 1.4) * size; b = a * rng.uniform(.6, .9)
        t = rng.uniform(0, math.pi)
        dx, dy = xx - cx, yy - cy
        u = (dx * math.cos(t) + dy * math.sin(t)) / a; v = (-dx * math.sin(t) + dy * math.cos(t)) / b
        d = np.sqrt(u * u + v * v)
        ridges = 0.55 + 0.45 * np.sin(d * rng.uniform(55, 75))
        m = np.maximum(m, np.clip(1 - d, 0, 1) ** 0.6 * ridges * rng.uniform(.4, 1))
    return blur(m, 1)

def orm_image(name, rough, metal, n):
    a = np.ones((n, n, 4)); a[..., 0] = 1; a[..., 1] = rough; a[..., 2] = metal
    return img(name, a)

def set_tex(mat, socket, im, noncolor=True):
    nt = mat.node_tree; P = nt.nodes.get('Principled BSDF')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im
    if noncolor: im.colorspace_settings.name = 'Non-Color'
    if socket in ('Roughness', 'Metallic'):
        sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], sep.inputs[0])
        nt.links.new(sep.outputs['Green'], P.inputs['Roughness'])
        nt.links.new(sep.outputs['Blue'], P.inputs['Metallic'])
    else:
        nt.links.new(t.outputs[0], P.inputs[socket])
    return t

def find_img(mat, socket):
    P = mat.node_tree.nodes.get('Principled BSDF')
    def walk(s):
        for l in s.links:
            nd = l.from_node
            if nd.type == 'TEX_IMAGE': return nd
            for i in nd.inputs:
                r = walk(i)
                if r: return r
    return walk(P.inputs[socket])

def mod_orm(mat, f, name):
    """read the material's ORM image, apply f(rough, metal)->(rough, metal), write a new one"""
    t = find_img(mat, 'Roughness')
    P = mat.node_tree.nodes.get('Principled BSDF')
    if t is None:
        n = 512; r = np.full((n, n), P.inputs['Roughness'].default_value); m = np.full((n, n), P.inputs['Metallic'].default_value)
    else:
        im = t.image; w, h = im.size
        a = np.array(im.pixels[:]).reshape(h, w, 4)[::-1]
        r, m = a[..., 1], a[..., 2]
    r, m = f(r, m)
    new = orm_image(name, np.clip(r, 0.03, 1), np.clip(m, 0, 1), r.shape[0])
    if t is not None:
        t.image = new; new.colorspace_settings.name = 'Non-Color'
    else:
        set_tex(mat, 'Roughness', new)

def mat(name, col, rough, metal=0.0, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    P = m.node_tree.nodes['Principled BSDF']
    P.inputs['Base Color'].default_value = (*col, 1); P.inputs['Roughness'].default_value = rough
    P.inputs['Metallic'].default_value = metal
    for k, v in kw.items(): P.inputs[k].default_value = v
    return m

def apply_mods(o):
    bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)

def export(path, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                              export_image_format='WEBP', export_image_quality=88,
                              export_apply=True, export_yup=True)

stats = {}

# ---------------- laptop body ----------------
reset(); bpy.ops.import_scene.gltf(filepath=os.path.join(OBJ, 'laptop/laptop.glb'))
L = {o.name: o for o in bpy.data.objects}
before = tris(bpy.data.objects)
for n in ('obj_laptop_base', 'obj_laptop_lid'):
    o = L[n]; bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(o.data); bm.free()
    b = o.modifiers.new('bev', 'BEVEL'); b.width = 0.0011; b.segments = 2; b.limit_method = 'ANGLE'
    b.angle_limit = math.radians(40); b.harden_normals = True
    apply_mods(o)
    for p in o.data.polygons: p.use_smooth = True
k = L['obj_laptop_keyboard']; d = k.modifiers.new('dec', 'DECIMATE'); d.ratio = 0.48; d.use_collapse_triangulate = True
apply_mods(k)
g = L['obj_laptop_sticker_gitforce']; d = g.modifiers.new('dec', 'DECIMATE'); d.ratio = 0.5; apply_mods(g)
# fingerprint smudges and finer bead-blast variation on the aluminium
def alu(r, m):
    n = r.shape[0]
    return r * (0.92 + 0.16 * norm(noise(n, 1))) + 0.10 * smudges(n, 9, 0.05) , m
for mn in ('M_laptop_alu_lid', 'M_laptop_alu_base'):
    mod_orm(bpy.data.materials[mn], alu, mn + '_orm2')
def pad(r, m):
    n = r.shape[0]; return r * 0.8 + 0.25 * smudges(n, 6, 0.08), m
mod_orm(bpy.data.materials['M_laptop_trackpad'], pad, 'trackpad_orm2')
objs = [o for o in bpy.data.objects]
stats['laptop'] = (before, tris(objs)); export(os.path.join(OUT, 'laptop_body.glb'), objs)

# ---------------- desk lamp ----------------
reset(); bpy.ops.import_scene.gltf(filepath=os.path.join(OBJ, 'lamp/lamp.glb'))
before = tris(bpy.data.objects)
L = {o.name: o for o in bpy.data.objects}
def brass(r, m):
    n = r.shape[0]; fine = norm(noise(n, 1)); broad = norm(noise(n, 12))
    return r * (0.85 + 0.2 * fine) + 0.12 * broad ** 2 + 0.08 * smudges(n, 5, 0.06), m
mod_orm(bpy.data.materials['M_lamp_brass'], brass, 'lamp_brass_orm2')
# cable: woven fabric roughness/normal-free detail through a tight stripe roughness
cm = bpy.data.materials['M_lamp_cable']; n = 512
yy, xx = np.mgrid[0:n, 0:n] / n
weave = 0.5 + 0.5 * np.sin((xx * 64 + yy * 64) * 2 * math.pi) * np.sin((xx * 64 - yy * 64) * 2 * math.pi)
mod_orm(cm, lambda r, m: (np.full((n, n), 0.78) + 0.18 * weave, np.zeros((n, n))), 'lamp_cable_orm2')
# spring end hooks
sp = L['obj_lamp_spring']; bb = [sp.matrix_world @ Vector(c) for c in sp.bound_box]
zs = [v.z for v in bb]; cx = sum(v.x for v in bb) / 8; cy = sum(v.y for v in bb) / 8
for z, s in ((max(zs), 1), (min(zs), -1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0045, minor_radius=0.0007, major_segments=14, minor_segments=5,
                                     location=(cx, cy, z + s * 0.004), rotation=(0, math.radians(90), 0))
    h = bpy.context.object; h.name = 'obj_lamp_spring_hook'; h.data.materials.append(sp.data.materials[0])
    mw = h.matrix_world.copy(); h.parent = sp; h.matrix_world = mw
objs = list(bpy.data.objects); stats['lamp'] = (before, tris(objs)); export(os.path.join(OUT, 'desk_lamp.glb'), objs)

# ---------------- mug ----------------
reset(); bpy.ops.import_scene.gltf(filepath=os.path.join(OBJ, 'desk_props/coffee_mug.glb'))
before = tris(bpy.data.objects)
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name != 'obj_mug_coffee':
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(o.data); bm.free()
        s = o.modifiers.new('sub', 'SUBSURF'); s.levels = 1; s.render_levels = 1; s.quality = 2
        d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = 0.62
        apply_mods(o)
        for p in o.data.polygons: p.use_smooth = True
gl = bpy.data.materials['M_mug_glaze']
def glaze(r, m):
    n = r.shape[0]; return r * 0.9 + 0.12 * norm(noise(n, 2)) ** 3 + 0.10 * smudges(n, 4, 0.07), m
mod_orm(gl, glaze, 'mug_glaze_orm2')
objs = list(bpy.data.objects); stats['mug'] = (before, tris(objs)); export(os.path.join(OUT, 'coffee_mug.glb'), objs)

# ---------------- phone (new) ----------------
reset()
W, H, T = 0.0716, 0.1476, 0.0079
def rrect(name, w, h, r, z0, t):
    """rounded rectangle slab, bottom at z0, thickness t"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, z0)); o = bpy.context.object; o.name = name
    o.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True, location=False)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bevel(bm, geom=bm.verts[:], offset=r, segments=10, affect='VERTICES', profile=0.5)
    f = bm.faces[:]; ex = bmesh.ops.extrude_face_region(bm, geom=f)
    bmesh.ops.translate(bm, verts=[v for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, t))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
    return o
body = rrect('obj_phone_body', W, H, 0.0095, 0, T)
bv = body.modifiers.new('b', 'BEVEL'); bv.width = 0.0014; bv.segments = 3; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(35)
apply_mods(body)
for p in body.data.polygons: p.use_smooth = True
wn = body.modifiers.new('wn', 'WEIGHTED_NORMAL'); wn.keep_sharp = True; apply_mods(body)
frame = mat('M_phone_frame', (0.55, 0.56, 0.57), 0.32, 1.0)
back = mat('M_phone_back_glass', (0.045, 0.06, 0.10), 0.55, 0.0)
body.data.materials.append(frame); body.data.materials.append(back)
for p in body.data.polygons:
    if p.normal.z < -0.9: p.material_index = 1
# screen: rounded glass plate on top
scr = rrect('obj_phone_screen', W - 0.0016, H - 0.0016, 0.0088, T - 0.0001, 0.00035)
bpy.context.view_layer.objects.active = scr; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.cube_project(cube_size=1.0, scale_to_bounds=True); bpy.ops.object.mode_set(mode='OBJECT')
glass = mat('M_phone_screen_glass', (0.006, 0.007, 0.009), 0.06, 0.0, **{'Coat Weight': 0.0})
n = 1024; sm = smudges(n, 14, 0.045)
yy, xx = np.mgrid[0:n, 0:n] / n
wipe = norm(blur(rng.random((n, n)), 30)) * 0.04
set_tex(glass, 'Roughness', orm_image('phone_screen_orm', 0.05 + 0.32 * sm + wipe, np.zeros((n, n)), n))
scr.data.materials.append(glass)
# camera bump on the back, top-left as seen from the back
cb = mat('M_phone_lens_ring', (0.3, 0.31, 0.32), 0.25, 1.0); lens = mat('M_phone_lens', (0.01, 0.01, 0.012), 0.04)
bpy.ops.mesh.primitive_cube_add(size=1, location=(W / 2 - 0.019, H / 2 - 0.019, -0.0007)); bump = bpy.context.object
bump.scale = (0.03, 0.03, 0.0014); bpy.ops.object.transform_apply(scale=True)
bm = bmesh.new(); bm.from_mesh(bump.data)
bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-4], offset=0.007, segments=8, affect='EDGES')
bm.to_mesh(bump.data); bm.free(); bump.data.materials.append(back); bump.name = 'obj_phone_camera_bump'
parts = [bump]
for (dx, dy) in ((-0.0075, 0.0075), (0.0075, -0.0075)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.0058, depth=0.0016, location=(W / 2 - 0.019 + dx, H / 2 - 0.019 + dy, -0.0018))
    r = bpy.context.object; r.data.materials.append(cb); parts.append(r)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.0042, depth=0.0004, location=(W / 2 - 0.019 + dx, H / 2 - 0.019 + dy, -0.0027))
    l = bpy.context.object; l.data.materials.append(lens); parts.append(l)
# side buttons
for (y, ln, x) in ((0.03, 0.022, W / 2), (0.022, 0.012, -W / 2), (0.006, 0.012, -W / 2)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, T / 2)); b = bpy.context.object
    b.scale = (0.0012, ln, 0.0026); bpy.ops.object.transform_apply(scale=True)
    bv = b.modifiers.new('b', 'BEVEL'); bv.width = 0.0005; bv.segments = 2; apply_mods(b)
    b.data.materials.append(frame); parts.append(b)
for p in parts:
    p.select_set(False)
bpy.ops.object.select_all(action='DESELECT')
for p in parts: p.select_set(True)
body.select_set(True); bpy.context.view_layer.objects.active = body; bpy.ops.object.join()
# lift so the lowest point (lens rings) sits on z=0: origin bottom-centre
mn = min((body.matrix_world @ v.co).z for v in body.data.vertices)
body.location.z -= mn; scr.location.z -= mn
mw = scr.matrix_world.copy(); scr.parent = body; scr.matrix_world = mw
objs = [body, scr]; stats['phone'] = (0, tris(objs)); export(os.path.join(OUT, 'phone.glb'), objs)

# ---------------- mouse (new) ----------------
reset()
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1); m = bpy.context.object
m.name = 'obj_mouse_shell'
L_, W_, H_ = 0.118, 0.064, 0.040
for v in m.data.vertices:
    x, y, z = v.co
    # y: -1 front (buttons, toward the screen side = glTF +Z), +1 back
    w = W_ / 2 * (0.86 + 0.14 * y)          # wider at the back
    hump = 0.62 + 0.38 * math.exp(-((y - 0.25) / 0.75) ** 2)
    v.co = Vector((x * w, y * L_ / 2, max(z, -0.05) * H_ * hump))
bm = bmesh.new(); bm.from_mesh(m.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.0035), plane_no=(0, 0, 1), clear_inner=True)
edges = [e for e in bm.edges if e.is_boundary]
bmesh.ops.edgeloop_fill(bm, edges=edges)
bm.to_mesh(m.data); bm.free()
m.location.z = -0.0035 + 0.0022
for p in m.data.polygons: p.use_smooth = p.normal.z > -0.9
bpy.context.view_layer.objects.active = m; bpy.ops.object.transform_apply(location=True)
shell = mat('M_mouse_shell', (0.035, 0.037, 0.042), 0.62)
n = 512; speck = norm(noise(n, 1))
set_tex(shell, 'Roughness', orm_image('mouse_shell_orm', 0.56 + 0.12 * speck + 0.12 * smudges(n, 5, 0.12), np.zeros((n, n)), n))
dark = mat('M_mouse_seam', (0.008, 0.008, 0.009), 0.8)
m.data.materials.append(shell); m.data.materials.append(dark)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66)); bpy.ops.object.mode_set(mode='OBJECT')
for p in m.data.polygons:
    if p.normal.z < -0.9: p.material_index = 1
# button seam: thin dark strip down the middle of the front half, plus a cross seam behind the buttons
parts = []
def strip(x0, y0, x1, y1, w):
    bpy.ops.mesh.primitive_plane_add(size=1); s = bpy.context.object
    s.scale = (max(abs(x1 - x0), w), max(abs(y1 - y0), w), 1); s.location = ((x0 + x1) / 2, (y0 + y1) / 2, 0.06)
    bpy.ops.object.transform_apply(scale=True, location=True)
    bm = bmesh.new(); bm.from_mesh(s.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=16, use_grid_fill=True); bm.to_mesh(s.data); bm.free()
    sw = s.modifiers.new('sw', 'SHRINKWRAP'); sw.target = m; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.offset = 0.00012; apply_mods(s)
    s.data.materials.append(dark); parts.append(s)
strip(0, -0.056, 0, -0.008, 0.0009)
strip(-0.03, -0.006, 0.03, -0.0052, 0.0008)
# scroll wheel in a slot
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0095, depth=0.0060, location=(0, -0.032, 0.0180), rotation=(0, math.radians(90), 0))
wh = bpy.context.object; wh.name = 'obj_mouse_wheel'
bv = wh.modifiers.new('b', 'BEVEL'); bv.width = 0.0012; bv.segments = 3; apply_mods(wh)
for p in wh.data.polygons: p.use_smooth = True
rub = mat('M_mouse_wheel_rubber', (0.02, 0.02, 0.022), 0.9)
yy, xx = np.mgrid[0:256, 0:256] / 256
set_tex(rub, 'Roughness', orm_image('mouse_wheel_orm', 0.75 + 0.2 * (np.sin(xx * 2 * math.pi * 40) > 0), np.zeros((256, 256)), 256))
wh.data.materials.append(rub)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cylinder_project(); bpy.ops.object.mode_set(mode='OBJECT')
# PTFE feet
foot = mat('M_mouse_feet', (0.6, 0.6, 0.6), 0.35)
for (y, ln) in ((-0.038, 0.012), (0.042, 0.016)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, 0.0004)); f = bpy.context.object
    f.scale = (0.018, ln, 0.0008); bpy.ops.object.transform_apply(scale=True, location=True)
    bv = f.modifiers.new('b', 'BEVEL'); bv.width = 0.003; bv.segments = 3; bv.affect = 'EDGES'; apply_mods(f)
    f.data.materials.append(foot); parts.append(f)
bpy.ops.object.select_all(action='DESELECT')
for p in parts: p.select_set(True)
m.select_set(True); bpy.context.view_layer.objects.active = m; bpy.ops.object.join()
mw = wh.matrix_world.copy(); wh.parent = m; wh.matrix_world = mw
objs = [m, wh]; stats['mouse'] = (0, tris(objs)); export(os.path.join(OUT, 'mouse.glb'), objs)

json.dump(stats, open(os.path.join(OUT, '_stats.json'), 'w'), indent=1)
print('STATS', stats)
