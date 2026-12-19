"""Shared helpers for the furniture build (Blender 5.x as a Python module)."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.normpath(os.path.join(HERE, '..', '_tex'))


# ------------------------------------------------------------------ materials
_imgs = {}
def img(name, noncolor=False):
    key = (name, noncolor)
    if key in _imgs: return _imgs[key]
    im = bpy.data.images.load(os.path.join(TEX, name), check_existing=False)
    im.colorspace_settings.name = 'Non-Color' if noncolor else 'sRGB'
    _imgs[key] = im
    return im


def mat(name, color=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, albedo=None, rough_tex=None, normal=None, nstr=1.0,
        coat=0.0, coat_rough=0.03, emit=None, emit_str=0.0, alpha_tex=None, sheen=0.0, spec=0.5):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; Ln = nt.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
    b = N.new('ShaderNodeBsdfPrincipled'); b.location = (0, 0)
    Ln.new(b.outputs[0], out.inputs[0])
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = spec
    uv = None
    def tex(im, x, y):
        t = N.new('ShaderNodeTexImage'); t.image = im; t.location = (x, y)
        return t
    if albedo:
        t = tex(img(albedo), -600, 300); Ln.new(t.outputs['Color'], b.inputs['Base Color'])
    if rough_tex:
        t = tex(img(rough_tex, True), -600, 0); Ln.new(t.outputs['Color'], b.inputs['Roughness'])
    if normal:
        t = tex(img(normal, True), -600, -300)
        nm = N.new('ShaderNodeNormalMap'); nm.location = (-250, -300); nm.inputs['Strength'].default_value = nstr
        Ln.new(t.outputs['Color'], nm.inputs['Color']); Ln.new(nm.outputs['Normal'], b.inputs['Normal'])
    if alpha_tex:
        t = tex(img(alpha_tex), -600, 500)
        r = N.new('ShaderNodeMath'); r.operation = 'ROUND'; r.location = (-250, 500)
        Ln.new(t.outputs['Alpha'], r.inputs[0]); Ln.new(r.outputs[0], b.inputs['Alpha'])
        if not albedo: Ln.new(t.outputs['Color'], b.inputs['Base Color'])
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = coat_rough
    if emit is not None:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = emit_str
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
    return m


# ------------------------------------------------------------------ mesh building
def new_obj(name, bm, material=None, coll=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(o)
    if material:
        if isinstance(material, (list, tuple)):
            for mm in material: me.materials.append(mm)
        else:
            me.materials.append(material)
    return o


def cube_bm(sx, sy, sz, center=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * sx + center[0], v.co.y * sy + center[1], v.co.z * sz + center[2]))
    return bm


def bevel_bm(bm, w, segs=3, edges=None, profile=0.5):
    e = edges if edges is not None else list(bm.edges)
    if w > 0:
        bmesh.ops.bevel(bm, geom=e, offset=w, offset_type='OFFSET', segments=segs, profile=profile, affect='EDGES', clamp_overlap=True)
    return bm


def box(name, size, center, bev=0.002, segs=3, material=None):
    bm = cube_bm(*size, center)
    bevel_bm(bm, bev, segs)
    return new_obj(name, bm, material)


def rounded_box_bm(hx, hy, hz, r, cuts=10, center=(0, 0, 0)):
    """Evenly tessellated rounded box (half sizes, corner radius r)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    h = Vector((hx, hy, hz))
    for v in bm.verts:
        p = Vector((v.co.x * hx, v.co.y * hy, v.co.z * hz))
        # push the grid toward the faces so the rounded zone gets enough rows
        q = Vector([max(-h[i] + r, min(h[i] - r, p[i])) for i in range(3)])
        d = p - q
        if d.length > 1e-9:
            p = q + d.normalized() * r
        v.co = p + Vector(center)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    return bm


def weighted(o, angle=40):
    """Mark sharp edges by angle and add face-area weighted normals (flat faces stay flat next to small bevels)."""
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle):
            e.smooth = False
    bm.to_mesh(me); bm.free()
    mod = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); mod.mode = 'FACE_AREA'; mod.weight = 100; mod.keep_sharp = True
    return o


def bake(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = o.data; o.modifiers.clear(); o.data = me
    if old.users == 0: bpy.data.meshes.remove(old)
    return o


def uv_box(o, su=1.0, sv=1.0, grain='x', off=(0, 0), rot_ends=False):
    """Planar box mapping in metres. u runs along `grain` when that axis lies in the face plane."""
    me = o.data
    bm = bmesh.new(); bm.from_mesh(me)
    uvl = bm.loops.layers.uv.verify()
    ax = 'xyz'
    for f in bm.faces:
        n = f.normal
        a = max(range(3), key=lambda i: abs(n[i]))
        others = [i for i in range(3) if i != a]
        g = ax.index(grain)
        if g in others:
            ui = g; vi = [i for i in others if i != g][0]
        else:
            ui, vi = others
        for l in f.loops:
            c = l.vert.co
            l[uvl].uv = (c[ui] * su + off[0], c[vi] * sv + off[1])
    bm.to_mesh(me); bm.free()
    return o


def join(objs, name):
    objs = [o for o in objs if o is not None]
    for o in objs:
        if o.modifiers: bake(o)
    base = objs[0]
    with bpy.context.temp_override(active_object=base, object=base, selected_editable_objects=objs, selected_objects=objs):
        bpy.ops.object.join()
    base.name = name; base.data.name = name
    return base


# ------------------------------------------------------------------ sweeps (tubes, cables, profiled bars)
def catmull(pts, n=8):
    P = [Vector(p) for p in pts]
    out = []
    for i in range(len(P) - 1):
        p0 = P[i - 1] if i > 0 else P[i] * 2 - P[i + 1]
        p1, p2 = P[i], P[i + 1]
        p3 = P[i + 2] if i + 2 < len(P) else P[i + 1] * 2 - P[i]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-1])
    return out


def sweep_bm(path, profile, up=(0, 0, 1), caps=True, bm=None, twist_up=None):
    """Sweep a closed 2D profile [(x,y)...] (x = side, y = up) along a 3D path. Parallel-transport frames."""
    bm = bm or bmesh.new()
    path = [Vector(p) for p in path]
    rings = []
    upv = Vector(up)
    prev_side = None
    for i, p in enumerate(path):
        if i == 0: t = (path[1] - path[0])
        elif i == len(path) - 1: t = (path[-1] - path[-2])
        else: t = (path[i + 1] - path[i - 1])
        t.normalize()
        if prev_side is None:
            side = t.cross(upv)
            if side.length < 1e-6: side = t.cross(Vector((1, 0, 0)))
            side.normalize()
        else:
            side = prev_side - t * prev_side.dot(t); side.normalize()
        prev_side = side
        upn = side.cross(t).normalized()
        if twist_up is not None:  # force the profile's "up" toward a fixed vector (rectangular bars)
            upn = (Vector(twist_up) - t * Vector(twist_up).dot(t)).normalized(); side = t.cross(upn).normalized()
            upn = side.cross(t).normalized()
        ring = [bm.verts.new(p + side * x + upn * y) for (x, y) in profile]
        rings.append(ring)
    n = len(profile)
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    if caps:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def circle(r, n=8):
    return [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def stadium(w, h, n=6):
    """Rounded-end rectangle (w wide, h tall), corners fully round on the short sides."""
    r = h / 2; pts = []
    for k in range(n + 1):
        a = -math.pi / 2 + math.pi * k / n
        pts.append((w / 2 - r + r * math.cos(a), r * math.sin(a)))
    for k in range(n + 1):
        a = math.pi / 2 + math.pi * k / n
        pts.append((-w / 2 + r + r * math.cos(a), r * math.sin(a)))
    return pts


def rrect(w, h, r, n=3):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def cyl(name, r, h, center, axis='z', n=24, bev=0.0, segs=2, material=None, cap_top=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r, radius2=r, depth=h)
    if bev: bevel_bm(bm, bev, segs, edges=[e for e in bm.edges if not e.is_boundary and abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-7])
    R = {'z': Matrix.Identity(3), 'x': Matrix.Rotation(math.pi / 2, 3, 'Y'), 'y': Matrix.Rotation(math.pi / 2, 3, 'X')}[axis]
    for v in bm.verts: v.co = R @ v.co + Vector(center)
    return new_obj(name, bm, material)


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def export_glb(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
        for c in o.children_recursive: c.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True,
                              export_apply=True, export_texcoords=True, export_normals=True, export_materials='EXPORT',
                              export_image_format='AUTO', export_cameras=False, export_lights=False)
