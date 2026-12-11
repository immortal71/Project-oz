"""Desk props: Rubik's cube, two-headed planarian jar, coffee mug, sticky notes, pen cup.
Run: python build.py [render]
Builds everything at the origin, exports one GLB per item, writes scramble.json, saves desk_props.blend.
With 'render': per-item previews (shared lighting, 480x270/24spp) + scrambled cube + preview_group.png.
"""
import sys, os, math, json, random
ARGV = list(sys.argv)
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, "/home/oz/project-oz/tools")
import textures as T

TEX = os.path.join(HERE, "tex")
MM = 0.001


def srgb(c):
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1,)


def img(name, color=True):
    p = os.path.join(TEX, name)
    im = bpy.data.images.load(p, check_existing=True)
    if not color:
        im.colorspace_settings.name = "Non-Color"
    return im


def mat(name, base=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, base_tex=None, rough_tex=None, **kw):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = base if len(base) == 4 else tuple(base) + (1,)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    for k, v in kw.items():
        p.inputs[k].default_value = v
    if base_tex:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(base_tex)
        nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    if rough_tex:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(rough_tex, False)
        nt.links.new(t.outputs["Color"], p.inputs["Roughness"])
    return m


def new_obj(name, bm, coll, parent=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    if parent:
        o.parent = parent
    return o


def revolve(profile, segs, uv_v=None):
    """profile: list of (r,z). r==0 endpoints become poles. Returns bmesh with UV (u=angle, v=index frac or uv_v)."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    n = len(profile)
    if uv_v is None:
        L = [0.0]
        for i in range(1, n):
            L.append(L[-1] + math.dist(profile[i], profile[i - 1]))
        uv_v = [l / L[-1] for l in L]
    rings = []
    for (r, z) in profile:
        if r < 1e-9:
            rings.append([bm.verts.new((0, 0, z))] * segs)
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs), z)) for k in range(segs)])
    for i in range(n - 1):
        A, B = rings[i], rings[i + 1]
        for k in range(segs):
            k2 = (k + 1) % segs
            vs = [A[k], A[k2], B[k2], B[k]]
            us = [k / segs, (k + 1) / segs, (k + 1) / segs, k / segs]
            vv = [uv_v[i], uv_v[i], uv_v[i + 1], uv_v[i + 1]]
            keep = [j for j in range(4) if not (j > 0 and vs[j] is vs[j - 1]) and not (j == 3 and vs[3] is vs[0])]
            if len(set(vs[j] for j in keep)) < 3:
                continue
            f = bm.faces.new([vs[j] for j in keep])
            for lo, j in zip(f.loops, keep):
                lo[uvl].uv = (us[j], vv[j])
    bm.normal_update()
    return bm


def arc(cx, cz, r, a0, a1, n):
    return [(cx + r * math.cos(a0 + (a1 - a0) * t / n), cz + r * math.sin(a0 + (a1 - a0) * t / n)) for t in range(n + 1)]


def collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def root(name, coll):
    e = bpy.data.objects.new(name, None)
    coll.objects.link(e)
    return e


# =================================================================== Rubik's cube
CUBE = 0.057
PITCH = CUBE / 3
CUBE_C = Vector((0, 0, CUBE / 2))
# Logical axes are three.js (glTF) axes: x right, y up, z front.  Blender: X=x, Z=y, -Y=z.
FACE_COL = {  # official western scheme, white top, green front
    "U": (0.86, 0.86, 0.83), "D": (0.93, 0.80, 0.05), "F": (0.03, 0.58, 0.27),
    "B": (0.03, 0.25, 0.66), "R": (0.74, 0.05, 0.08), "L": (0.95, 0.40, 0.03)}
FACE_NRM = {"U": Vector((0, 0, 1)), "D": Vector((0, 0, -1)), "F": Vector((0, -1, 0)),
            "B": Vector((0, 1, 0)), "R": Vector((1, 0, 0)), "L": Vector((-1, 0, 0))}


def rounded_square(bm, center, nrm, size, rad, n=3):
    """Flat rounded square ngon facing nrm."""
    up = Vector((0, 0, 1)) if abs(nrm.z) < 0.9 else Vector((0, 1, 0))
    u = up.cross(nrm).normalized(); v = nrm.cross(u)
    h = size / 2 - rad
    pts = []
    for cx, cy, a0 in ((h, h, 0), (-h, h, 90), (-h, -h, 180), (h, -h, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append(center + u * (cx + rad * math.cos(a)) + v * (cy + rad * math.sin(a)))
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs)
    if f.normal.dot(nrm) < 0:
        f.normal_flip()
    return f, u, v


def build_cube():
    coll = collection("rubiks_cube")
    r = root("obj_rubikscube_root", coll)
    body = mat("M_rubikscube_body", srgb((0.07, 0.07, 0.075)), 0.3, rough_tex="cube_body_rough.png", **{"Coat Weight": 0.0})
    stick = {k: mat(f"M_rubikscube_sticker_{k}", srgb(c), 0.2, rough_tex="cube_sticker_rough.png") for k, c in FACE_COL.items()}
    rng = random.Random(7)
    cubies = []
    s = PITCH - 0.15 * MM
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):        # three.js y = up
            for z in (-1, 0, 1):    # three.js z = front
                if x == y == z == 0:
                    continue
                c = Vector((x * PITCH, -z * PITCH, y * PITCH))  # Blender coords relative to cube centre
                bm = bmesh.new()
                bmesh.ops.create_cube(bm, size=s, matrix=Matrix.Translation(c))
                bmesh.ops.bevel(bm, geom=list(bm.edges), offset=1.5 * MM, segments=3, profile=0.5, affect="EDGES")
                for f in bm.faces:
                    f.material_index = 0
                faces = []
                if y == 1: faces.append("U")
                if y == -1: faces.append("D")
                if z == 1: faces.append("F")
                if z == -1: faces.append("B")
                if x == 1: faces.append("R")
                if x == -1: faces.append("L")
                uvl = bm.loops.layers.uv.new("UVMap")
                for f in bm.faces:  # box-ish UVs for the body roughness
                    for lo in f.loops:
                        p = lo.vert.co
                        lo[uvl].uv = ((p.x + p.y) * 9 + 0.5, (p.z - p.y) * 9 + 0.5)
                mats_idx = {}
                for fn in faces:
                    nrm = FACE_NRM[fn]
                    f, u, v = rounded_square(bm, c + nrm * (s / 2 + 0.08 * MM), nrm, 15.6 * MM, 2.2 * MM, 3)
                    mats_idx.setdefault(fn, len(mats_idx) + 1)
                    f.material_index = mats_idx[fn]
                    ou, ov = rng.random() * 0.7, rng.random() * 0.7  # random window of the scuff map
                    for lo in f.loops:
                        d = lo.vert.co - (c + nrm * s / 2)
                        lo[uvl].uv = (ou + d.dot(u) / (16 * MM) * 0.3 + 0.15, ov + d.dot(v) / (16 * MM) * 0.3 + 0.15)
                # move origin to cube centre: mesh coords already relative to centre
                o = new_obj(f"cubie_{x}_{y}_{z}", bm, coll, r)
                o.location = CUBE_C
                o.data.materials.append(body)
                for fn, i in sorted(mats_idx.items(), key=lambda t: t[1]):
                    o.data.materials.append(stick[fn])
                # flat-shade the sticker faces
                for p in o.data.polygons:
                    if p.material_index > 0:
                        p.use_smooth = False
                o["home"] = (x, y, z)
                cubies.append(o)
    # slight off-axis placement on the desk
    r.rotation_euler.z = math.radians(-14)
    return coll, r, cubies


MOVE_AXIS = {"R": ("x", 1), "L": ("x", -1), "U": ("y", 1), "D": ("y", -1), "F": ("z", 1), "B": ("z", -1)}


def make_scramble(seed=2026):
    rng = random.Random(seed)
    faces = "RLUDFB"
    axis = {f: MOVE_AXIS[f][0] for f in faces}
    seq = []
    while len(seq) < 20:
        f = rng.choice(faces)
        if seq and seq[-1][0] == f:
            continue
        if len(seq) >= 2 and axis[seq[-1][0]] == axis[f] == axis[seq[-2][0]]:
            continue
        seq.append(f + rng.choice(["", "'", "2"]))
    return seq


def apply_moves(cubies, seq):
    """Rotate cubies about the cube centre. Clockwise as seen looking at that face."""
    bl_axis = {"x": Vector((1, 0, 0)), "y": Vector((0, 0, 1)), "z": Vector((0, -1, 0))}
    for mv in seq:
        f = mv[0]
        ax, side = MOVE_AXIS[f]
        turns = 2 if mv.endswith("2") else 1
        ang = -math.pi / 2 * turns * side * (-1 if mv.endswith("'") else 1)
        R = Matrix.Rotation(ang, 4, bl_axis[ax] )
        for o in cubies:
            hx, hy, hz = o["home"]
            p = o.matrix_basis.to_3x3() @ Vector((hx, -hz, hy))  # current logical pos in Blender axes
            lp = {"x": p.x, "y": p.z, "z": -p.y}[ax]
            if round(lp) == side:
                rot = (R.to_3x3() @ o.matrix_basis.to_3x3()).to_4x4()
                o.matrix_basis = Matrix.Translation(o.location) @ rot


def reset_cube(cubies):
    for o in cubies:
        o.rotation_euler = (0, 0, 0)


# =================================================================== jar + planarian
JAR_R = 0.034
JAR_H = 0.100
GLASS_T = 0.0022
WATER_TOP = 0.072


def worm_mesh_flat():
    """Flat-ish two-headed worm, mm coords, x along body. Returns verts (N,3) mm, faces, uv."""
    poly = T.worm_outline()
    x0, x1, y0, y1 = T.WORM_BOUNDS
    step = 0.32
    xs = np.arange(-0.4, 15.6, step); ys = np.arange(-4.6, 4.6, step)
    G = np.array([(x, y) for y in ys for x in xs])
    sdf = T.poly_sdf(G, poly)
    nx = len(xs)
    def idx(i, j): return j * nx + i
    faces = []
    used = set()
    for j in range(len(ys) - 1):
        for i in range(nx - 1):
            q = [idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)]
            cx = G[q].mean(0)
            if T.poly_sdf(cx[None], poly)[0] < 0:
                faces.append(q); used.update(q)
    used = sorted(used)
    P = G[used].copy()
    # project boundary-ish verts (outside) onto the outline along gradient
    for _ in range(6):
        d = T.poly_sdf(P, poly)
        e = 0.01
        gx = (T.poly_sdf(P + [e, 0], poly) - d) / e
        gy = (T.poly_sdf(P + [0, e], poly) - d) / e
        g = np.stack([gx, gy], 1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
        mv = d > 0
        P[mv] -= g[mv] * d[mv, None]
    d = T.poly_sdf(P, poly)
    inner = np.clip(-d / 0.9, 0, 1)
    thick = 0.42 * np.sqrt(inner) + 0.03
    remap = {u: k for k, u in enumerate(used)}
    top = np.column_stack([P, thick])
    bot = np.column_stack([P, -0.05 * np.sqrt(inner)])
    nv = len(P)
    F = [[remap[a] for a in q] for q in faces]
    F += [[remap[a] + nv for a in reversed(q)] for q in faces]
    V = np.vstack([top, bot])
    # side wall along boundary edges
    from collections import Counter
    ec = Counter()
    for q in F[:len(faces)]:
        for a, b in zip(q, q[1:] + q[:1]):
            ec[(min(a, b), max(a, b))] += 1
    for q in F[:len(faces)]:
        for a, b in zip(q, q[1:] + q[:1]):
            if ec[(min(a, b), max(a, b))] == 1:
                F.append([b, a, a + nv, b + nv])
    UV = np.column_stack([(V[:, 0] - x0) / (x1 - x0), (V[:, 1] - y0) / (y1 - y0)])
    return V, F, UV


def build_jar():
    coll = collection("specimen_jar")
    r = root("obj_jar_root", coll)
    glass = mat("M_jar_glass", srgb((0.92, 0.95, 0.94)), 0.02, rough_tex="jar_glass_rough.png",
                **{"Transmission Weight": 1.0, "IOR": 1.5})
    # mason-style jar profile: outer up, lip, inner down.
    R, t = JAR_R, GLASS_T
    prof = [(0, 0.0), (R - 0.004, 0.0)] + arc(R - 0.004, 0.004, 0.004, -math.pi / 2, 0, 3)[1:]
    prof += [(R, 0.074)] + arc(R - 0.007, 0.074, 0.007, 0, math.pi / 2 * 0.9, 3)[1:]
    neck = 0.028
    prof += [(neck + 0.001, 0.086), (neck + 0.0015, 0.088), (neck + 0.0024, 0.0895), (neck + 0.0015, 0.091), (neck + 0.0011, 0.093),
             (neck + 0.0024, 0.0945), (neck + 0.0015, 0.096), (neck + 0.001, 0.0975), (neck + 0.0008, JAR_H - 0.0008)]
    prof += arc(neck - 0.0006, JAR_H - 0.0008, 0.0014, 0, math.pi, 3)[1:]
    ni = neck - 0.0020
    prof += [(ni, 0.086), (R - t - 0.006, 0.0745)] + [(R - t, 0.068), (R - t, 0.010)]
    prof += arc(R - t - 0.003, 0.010, 0.003, 0, -math.pi / 2, 2)[1:]
    prof += [(0, 0.007)]
    bm = revolve(prof, 40)
    jar = new_obj("obj_jar_glass", bm, coll, r)
    jar.data.materials.append(glass)
    # water: slightly inside the glass, with a small meniscus
    wr = R - t - 0.00008
    wprof = [(0, 0.00708)] + [(wr - 0.003, 0.00708)] + arc(wr - 0.003, 0.0101, 0.003, -math.pi / 2, 0, 2)[1:]
    wprof += [(wr, WATER_TOP + 0.0012), (wr - 0.0012, WATER_TOP + 0.0002), (wr - 0.004, WATER_TOP), (0, WATER_TOP)]
    water = new_obj("obj_jar_water", revolve(wprof, 40), coll, r)
    wm = mat("M_jar_water", srgb((0.9, 0.95, 0.92)), 0.0, **{"Transmission Weight": 1.0, "IOR": 1.33})
    va = wm.node_tree.nodes.new("ShaderNodeVolumeAbsorption")
    va.inputs["Color"].default_value = (0.82, 0.92, 0.78, 1); va.inputs["Density"].default_value = 1.2
    wm.node_tree.links.new(va.outputs[0], wm.node_tree.nodes["Material Output"].inputs["Volume"])
    water.data.materials.append(wm)
    # planarian gliding up the inside wall, facing the front-right (where cameras are)
    V, F, UV = worm_mesh_flat()
    theta0 = math.radians(-58)   # azimuth on the jar (Blender XY); cameras sit around -53 deg
    tilt = math.radians(68)      # body nearly vertical, heads up
    Rin = R - t - 0.00012
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    vs = []
    for (x, y, w) in V:
        # local: x along body, y across, w thickness. -> arc a, height h (mm)
        a = (x - 7.5) * math.cos(tilt) - y * math.sin(tilt)
        h = (x - 7.5) * math.sin(tilt) + y * math.cos(tilt)
        th = theta0 + a * MM / Rin
        rr = Rin - (w + 0.06) * MM
        vs.append(bm.verts.new((rr * math.cos(th), rr * math.sin(th), 0.052 + h * MM)))
    for q, in zip(F):
        try:
            f = bm.faces.new([vs[i] for i in q])
        except ValueError:
            continue
        for lo, i in zip(f.loops, q):
            lo[uvl].uv = UV[i]
    bm.normal_update()
    worm = new_obj("obj_jar_planarian", bm, coll, r)
    wmat = mat("M_jar_planarian", (0.3, 0.2, 0.1), 0.3, base_tex="worm_albedo.png",
               **{"Subsurface Weight": 0.25, "Subsurface Scale": 0.0006})
    worm.data.materials.append(wmat)
    # masking tape label on the outside, curved, torn ends
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    lw, lh = 0.040, 0.016
    th0 = math.radians(-150)
    nu, nv = 14, 3
    rng = random.Random(4)
    tear = [rng.uniform(-0.0012, 0.0012) for _ in range(nv + 1)], [rng.uniform(-0.0012, 0.0012) for _ in range(nv + 1)]
    grid = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            s = (i / nu - 0.5) * lw
            if i == 0: s += tear[0][j]
            if i == nu: s += tear[1][j]
            th = th0 + s / (R + 0.0002)
            z = 0.046 + (j / nv - 0.5) * lh + 0.0015 * math.sin(i / nu * 2)  # slightly crooked
            rr = R + 0.00015
            v = bm.verts.new((rr * math.cos(th), rr * math.sin(th), z))
            row.append((v, (s / lw + 0.5, j / nv)))
        grid.append(row)
    for j in range(nv):
        for i in range(nu):
            q = [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]]
            f = bm.faces.new([a[0] for a in q])
            for lo, a in zip(f.loops, q):
                lo[uvl].uv = a[1]
    bm.normal_update()
    lab = new_obj("obj_jar_label", bm, coll, r)
    for p in lab.data.polygons:
        if Vector(p.normal).dot(Vector(p.center).normalized()) < 0:
            pass
    lab.data.flip_normals() if lab.data.polygons[0].normal.dot(lab.data.polygons[0].center.normalized()) < 0 else None
    lab.data.materials.append(mat("M_jar_label", (0.7, 0.6, 0.4), 0.75, base_tex="label_albedo.png",
                                  **{"Subsurface Weight": 0.15, "Subsurface Scale": 0.0005}))
    r.rotation_euler.z = math.radians(8)
    return coll, r


# =================================================================== mug
def build_mug():
    coll = collection("coffee_mug")
    r = root("obj_mug_root", coll)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath="/home/oz/project-oz/assets_cache/threejs/examples/models/gltf/coffeeMug.glb")
    o = [x for x in bpy.data.objects if x not in before][0]
    for c in o.users_collection:
        c.objects.unlink(o)
    coll.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(o.data)
    # delete ground box, baked coffee disc and the short inner wall (we rebuild the interior)
    seen, comps = set(), []
    bm.faces.ensure_lookup_table()
    for f in bm.faces:
        if f.index in seen: continue
        st, comp = [f], []
        while st:
            g = st.pop()
            if g.index in seen: continue
            seen.add(g.index); comp.append(g)
            for e in g.edges:
                st += [h for h in e.link_faces if h.index not in seen]
        comps.append(comp)
    kill = []
    for comp in comps:
        vs = [v.co for g in comp for v in g.verts]
        rmax = max(math.hypot(v.x, v.y) for v in vs)
        rmin = min(math.hypot(v.x, v.y) for v in vs)
        zmin = min(v.z for v in vs)
        if rmax > 5 or (len(comp) < 20) or (rmax < 0.9 and zmin > -0.2):
            kill += comp
    bmesh.ops.delete(bm, geom=list(set(kill)), context="FACES")
    bm.to_mesh(o.data); bm.free()
    o.data.materials.clear()
    # rescale to 95 mm tall, origin at bottom centre (mesh is offset +1.826 in z)
    zs = [(o.matrix_world @ v.co).z for v in o.data.vertices]
    zmin, zmax = min(zs), max(zs)
    sc = 0.095 / (zmax - zmin)
    o.data.transform(Matrix.Translation((0, 0, o.location.z - zmin)))
    o.location = (0, 0, 0)
    o.data.transform(Matrix.Scale(sc, 4))
    o.name = "obj_mug_body"; o.data.name = "obj_mug_body"
    o.parent = r
    outer = mat("M_mug_glaze", (0.7, 0.7, 0.65), 0.08, base_tex="mug_outer_albedo.png", rough_tex="mug_glaze_rough.png",
                **{"Coat Weight": 0.3, "Coat Roughness": 0.05})
    o.data.materials.append(outer)
    for p in o.data.polygons:
        p.use_smooth = True
    # inner wall + floor (rim inner edge r=0.866 at local z 0.34 -> 0.095 m at top)
    rin = 0.866 * sc; top = 0.095; floor = 0.0075
    prof = [(rin, top), (rin, top - 0.004)]
    prof += [(rin - 0.0003, floor + 0.006)] + arc(rin - 0.0063, floor + 0.006, 0.006, 0, -math.pi / 2, 3)[1:] + [(0, floor)]
    vv = [(z - floor) / (top - floor) for (_, z) in prof]
    inner = new_obj("obj_mug_inner", revolve(prof, 48, vv), coll, r)
    # normals point inward (towards the axis)
    inner.data.flip_normals() if inner.data.polygons[0].normal.dot(Vector((inner.data.polygons[0].center.x, inner.data.polygons[0].center.y, 0))) > 0 else None
    inner.data.materials.append(mat("M_mug_inner", (0.8, 0.78, 0.72), 0.08, base_tex="mug_inner_albedo.png",
                                    rough_tex="mug_glaze_rough.png"))
    # coffee at 2/3 height with a tiny meniscus
    cz = 2 / 3 * 0.095
    cr = rin - 0.0004
    cprof = [(0, cz)] + [(cr * k / 4, cz) for k in (1, 2, 3)] + [(cr - 0.0008, cz + 0.0001), (cr, cz + 0.0007)]
    bm = revolve(cprof, 48)
    uvl = bm.loops.layers.uv.active
    for f in bm.faces:
        for lo in f.loops:
            lo[uvl].uv = (lo.vert.co.x / (2 * cr) + 0.5, lo.vert.co.y / (2 * cr) + 0.5)
    cof = new_obj("obj_mug_coffee", bm, coll, r)
    if cof.data.polygons[0].normal.z < 0:
        cof.data.flip_normals()
    cof.data.materials.append(mat("M_mug_coffee", (0.05, 0.02, 0.01), 0.03, base_tex="coffee_albedo.png"))
    r.rotation_euler.z = math.radians(-35)
    return coll, r


# =================================================================== sticky notes
NOTE = 0.076


def build_notes():
    coll = collection("sticky_notes")
    r = root("obj_notes_root", coll)
    layout = [((-0.045, 0.0, 0.0), 6, 0), ((0.035, 0.02, 0.0), -9, 1), ((0.0, -0.05, 0.0), 2, 2)]
    for i, (pos, rot, curl_seed) in enumerate(layout):
        nu, nv = 8, 14
        rng = random.Random(curl_seed + 3)
        curl = 0.12 + 0.05 * rng.random()
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
        grid = []
        T_ = 0.0001
        for side in (0, 1):
            rows = []
            for j in range(nv + 1):
                row = []
                v = j / nv  # 0 = free (bottom) edge, 1 = sticky top edge
                for k in range(nu + 1):
                    u = k / nu
                    x = (u - 0.5) * NOTE
                    # free edge lifts; adhesive strip (v>0.8) lies flat; slight diagonal twist
                    lift = max(0.0, 0.8 - v) ** 2.2 * curl * NOTE * (1 + 0.25 * (u - 0.5))
                    y = (v - 0.5) * NOTE
                    z = lift + (T_ if side == 0 else 0.0)
                    row.append(bm.verts.new((x, y, z)))
                rows.append(row)
            grid.append(rows)
        for side in (0, 1):
            for j in range(nv):
                for k in range(nu):
                    q = [grid[side][j][k], grid[side][j][k + 1], grid[side][j + 1][k + 1], grid[side][j + 1][k]]
                    if side == 1: q = q[::-1]
                    f = bm.faces.new(q)
                    for lo in f.loops:
                        co = lo.vert.co
                        lo[uvl].uv = (co.x / NOTE + 0.5, co.y / NOTE + 0.5)
        # edges
        def ring(side):
            g = grid[side]
            return [g[0][k] for k in range(nu + 1)] + [g[j][nu] for j in range(1, nv + 1)] + \
                   [g[nv][k] for k in range(nu - 1, -1, -1)] + [g[j][0] for j in range(nv - 1, 0, -1)]
        a, b = ring(0), ring(1)
        for k in range(len(a)):
            f = bm.faces.new([a[k], b[k], b[(k + 1) % len(a)], a[(k + 1) % len(a)]])
            for lo in f.loops:
                co = lo.vert.co
                lo[uvl].uv = (co.x / NOTE + 0.5, co.y / NOTE + 0.5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = new_obj(f"obj_notes_note{i}", bm, coll, r)
        o.location = pos
        o.rotation_euler.z = math.radians(rot)
        o.data.materials.append(mat(f"M_notes_paper{i}", (0.9, 0.8, 0.4), 0.85, base_tex=f"note{i}_albedo.png",
                                    **{"Subsurface Weight": 0.35, "Subsurface Scale": 0.0004, "Sheen Weight": 0.2}))
    # stack the pink note over the yellow one: lift so it rests on it
    bpy.data.objects["obj_notes_note1"].location.z = 0.00012
    return coll, r


# =================================================================== pen cup
def build_pencup():
    coll = collection("pen_cup")
    r = root("obj_pencup_root", coll)
    R, H, t = 0.036, 0.098, 0.005
    prof = [(0, 0.0), (R - 0.002, 0.0)] + arc(R - 0.002, 0.002, 0.002, -math.pi / 2, 0, 2)[1:]
    prof += [(R, H - 0.0015)] + arc(R - 0.0015, H - 0.0015, 0.0015, 0, math.pi / 2, 2)[1:]
    prof += [(R - t + 0.0015, H)] + arc(R - t + 0.0015, H - 0.0015, 0.0015, math.pi / 2, math.pi, 2)[1:]
    prof += [(R - t, 0.012), (R - t - 0.002, 0.010), (0, 0.010)]
    cup = new_obj("obj_pencup_cup", revolve(prof, 32), coll, r)
    cup.data.materials.append(mat("M_pencup_wood", (0.3, 0.2, 0.1), 0.5, base_tex="pencup_wood_albedo.png",
                                  rough_tex="pencup_wood_rough.png"))
    rin = R - t
    def place(o, az, length, rad):
        # bottom end on the floor against the wall at azimuth az, leaning on the opposite rim
        b = Vector((-(rin - rad) * math.cos(az), -(rin - rad) * math.sin(az), 0.010 + rad))
        rim = Vector(((rin - rad * 1.1) * math.cos(az + 0.25), (rin - rad * 1.1) * math.sin(az + 0.25), H + rad))
        d = (rim - b).normalized()
        o.matrix_world = Matrix.Translation(b) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    # pencil (hex, natural cedar sharpened, yellow lacquer)
    def pencil(name, col, az, L=0.175):
        rad = 0.0036
        bm = revolve([(0, -0.0003), (0.0030, -0.0003), (0.0030, 0.0)] , 12)  # eraser cap
        # body hex
        hb = revolve([(0.0031, 0.0), (rad, 0.0), (rad, L - 0.02), (0.0028, L - 0.014), (0.0009, L - 0.0025), (0, L)], 6)
        o = new_obj(name, hb, coll, r, smooth=False)
        # material split: tip region wood/graphite via vertex z
        m1 = mat(f"M_pencup_{name[11:]}_paint", srgb(col), 0.35)
        m2 = mat(f"M_pencup_{name[11:]}_wood", srgb((0.78, 0.6, 0.42)), 0.7)
        m3 = mat(f"M_pencup_{name[11:]}_graphite", srgb((0.12, 0.12, 0.13)), 0.35, 0.3)
        for m in (m1, m2, m3): o.data.materials.append(m)
        for p in o.data.polygons:
            z = p.center.z
            p.material_index = 0 if z < L - 0.019 else (2 if z > L - 0.0045 else 1)
        place(o, az, L, rad)
        bm.free()
        return o
    pencil("obj_pencup_pencil1", (0.92, 0.70, 0.08), math.radians(30))
    pencil("obj_pencup_pencil2", (0.20, 0.35, 0.22), math.radians(150), 0.165)
    # ballpoint pen (pink barrel, steel tip) like the concept shot
    L = 0.142
    prof = [(0, 0.0), (0.0042, 0.0005), (0.0045, 0.004), (0.0047, 0.085), (0.0045, 0.115), (0.0040, 0.118), (0.0038, 0.130),
            (0.0022, 0.138), (0.0006, L), (0, L)]
    pen = new_obj("obj_pencup_pen", revolve(prof, 14), coll, r)
    pen.data.materials.append(mat("M_pencup_pen_barrel", srgb((0.85, 0.52, 0.62)), 0.3))
    pen.data.materials.append(mat("M_pencup_pen_steel", srgb((0.8, 0.8, 0.8)), 0.25, 1.0))
    for p in pen.data.polygons:
        p.material_index = 1 if p.center.z > 0.117 else 0
    place(pen, math.radians(265), L, 0.0047)
    r.rotation_euler.z = math.radians(12)
    return coll, r


# =================================================================== sealed envelope (C5)
EW, EH = 0.229, 0.162          # C5
ET = 0.00028                   # paper thickness
FOLD_Y = EH / 2                # fold line on the body's local y (flap side up, flap hinged on the top edge)
FLAP_L = 0.0755


def env_bend(x, y):
    """Resting, slightly bent paper: cupped across x, saddle twist, one lifted corner. Min over grid is shifted to 0."""
    u, v = x / (EW / 2), y / (EH / 2)
    return 0.0030 * u * u + 0.0022 * u * v + 0.0016 * max(0.0, -u - v - 0.6) ** 2 * 2.2 - 0.0007 * v * v


def build_envelope():
    coll = collection("envelope")
    nx, ny = 28, 20
    xs = [(-0.5 + i / nx) * EW for i in range(nx + 1)]
    ys = [(-0.5 + j / ny) * EH for j in range(ny + 1)]
    zmin = min(env_bend(x, y) for x in xs for y in ys)
    bz = lambda x, y: env_bend(x, y) - zmin
    # ---- body: two sheets + side walls
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    top = [[bm.verts.new((x, y, bz(x, y) + ET)) for x in xs] for y in ys]
    bot = [[bm.verts.new((x, y, bz(x, y))) for x in xs] for y in ys]
    uv = lambda co: ((co.x + EW / 2) / EW, (co.y + EH / 2) / EH)
    def quad(vs, flip=False):
        f = bm.faces.new(vs[::-1] if flip else vs)
        for lo in f.loops: lo[uvl].uv = uv(lo.vert.co)
    for j in range(ny):
        for i in range(nx):
            quad([top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]])
            quad([bot[j][i], bot[j][i + 1], bot[j + 1][i + 1], bot[j + 1][i]], True)
    for i in range(nx):
        quad([bot[0][i], bot[0][i + 1], top[0][i + 1], top[0][i]])
        quad([bot[ny][i], bot[ny][i + 1], top[ny][i + 1], top[ny][i]], True)
    for j in range(ny):
        quad([bot[j][0], bot[j + 1][0], top[j + 1][0], top[j][0]], True)
        quad([bot[j][nx], bot[j + 1][nx], top[j + 1][nx], top[j][nx]])
    body = new_obj("obj_envelope_body", bm, coll)
    body.data.materials.append(mat("M_envelope_paper_body", (0.7, 0.62, 0.46), 0.8, base_tex="envelope_body_albedo.png",
                                   rough_tex="envelope_rough.png", **{"Sheen Weight": 0.12}))
    # ---- flap: own object, origin = pivot on the fold line, top of the body paper
    z0 = bz(0, FOLD_Y) + ET
    ts = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.88, 0.93, 0.965, 0.99, 1.0]
    nu = 24
    def halfw(t):
        if t <= 0.93: return 0.1145 - (0.1145 - 0.034) * t / 0.93
        return 0.034 * math.sqrt(max(0.0, 1 - ((t - 0.93) / 0.07) ** 2))
    def fz(x, yl, t):
        return bz(x, FOLD_Y + yl) + ET - z0 + 0.0002 + 0.0028 * t ** 3   # tip lifts a little off the body
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    rows_t, rows_b = [], []
    for t in ts:
        w = halfw(t); yl = -t * FLAP_L
        rt_, rb_ = [], []
        for k in range(nu + 1):
            x = (-1 + 2 * k / nu) * w
            z = fz(x, yl, t)
            rt_.append(bm.verts.new((x, yl, z + ET))); rb_.append(bm.verts.new((x, yl, z)))
        rows_t.append(rt_); rows_b.append(rb_)
    fuv = lambda co: ((co.x + EW / 2) / EW, 1 + co.y / FLAP_L)
    def fq(vs, flip=False):
        vs2 = []
        for v in vs:
            if v not in vs2: vs2.append(v)
        if len(vs2) < 3: return
        f = bm.faces.new(vs2[::-1] if flip else vs2)
        for lo in f.loops: lo[uvl].uv = fuv(lo.vert.co)
    nr = len(ts)
    for r in range(nr - 1):
        for k in range(nu):
            fq([rows_t[r][k], rows_t[r][k + 1], rows_t[r + 1][k + 1], rows_t[r + 1][k]])
            fq([rows_b[r][k], rows_b[r][k + 1], rows_b[r + 1][k + 1], rows_b[r + 1][k]], True)
    for r in range(nr - 1):
        fq([rows_b[r][0], rows_b[r + 1][0], rows_t[r + 1][0], rows_t[r][0]], True)
        fq([rows_b[r][nu], rows_b[r + 1][nu], rows_t[r + 1][nu], rows_t[r][nu]])
    for k in range(nu):
        fq([rows_b[0][k], rows_b[0][k + 1], rows_t[0][k + 1], rows_t[0][k]])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    flap = new_obj("obj_envelope_flap", bm, coll, body)
    flap.location = (0, FOLD_Y, z0)
    flap.data.materials.append(mat("M_envelope_paper_flap", (0.7, 0.62, 0.46), 0.8, base_tex="envelope_flap_albedo.png",
                                   rough_tex="envelope_rough.png", **{"Sheen Weight": 0.12}))
    # ---- wax seal (child of the flap so it opens with it)
    prof = [(0.0, 0.0022), (0.0035, 0.0022), (0.0055, 0.0021), (0.0060, 0.0027), (0.0070, 0.0027), (0.0075, 0.0021),
            (0.0090, 0.0021), (0.0099, 0.0029), (0.0112, 0.0027), (0.0124, 0.0017), (0.0131, 0.0007), (0.0127, -0.0003)]
    sb = revolve(prof, 40)
    rng = random.Random(8)
    ph = [rng.uniform(0, 6.28) for _ in range(3)]
    for v in sb.verts:
        r = math.hypot(v.co.x, v.co.y)
        if r > 0.0118:
            a = math.atan2(v.co.y, v.co.x)
            k = 1 + 0.07 * math.sin(3 * a + ph[0]) + 0.04 * math.sin(5 * a + ph[1]) + 0.025 * math.sin(9 * a + ph[2])
            v.co.x *= k; v.co.y *= k
    # tiny star emboss in the middle
    zt = -0.0 + 0.0
    tl = -0.0665
    seal = new_obj("obj_envelope_seal", sb, coll, flap)
    t = 0.88
    seal.location = (0, tl, fz(0, tl, 0.88) + 0.0004)
    seal.rotation_euler = (math.radians(-1.5), 0, math.radians(12))
    sm = mat("M_envelope_wax", (0.06, 0.0015, 0.003), 0.5, **{"Coat Weight": 0.2, "Coat Roughness": 0.12,
                                                             "Subsurface Weight": 0.06, "Subsurface Scale": 0.002})
    sm.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value = (1.0, 0.12, 0.06)
    seal.data.materials.append(sm)
    # a drop of wax trail on one side
    bpy.context.view_layer.update()
    return coll, body


# =================================================================== render helpers
def setup_render(res=(480, 270), samples=24):
    import preview
    s = preview._setup_scene(samples, res)
    return s


def solo(coll_keep, all_colls):
    for o in bpy.data.objects:
        if not o.name.startswith("PV_"):
            o.hide_render = coll_keep.name not in [c.name for c in o.users_collection]


def render_item(coll, out_dir):
    """Shared preview lighting/framing (tools/preview.py) at the coordinator's reduced 480x270 / 24 spp."""
    import preview
    orig = preview._setup_scene
    preview._setup_scene = lambda samples=48, res=(640, 360): orig(24, (480, 270))
    try:
        preview.render_previews([o for o in bpy.data.objects if o.type == "MESH" and coll.name in [c.name for c in o.users_collection]], out_dir, samples=24)
    finally:
        preview._setup_scene = orig


def tri_count(objs):
    n = 0
    for o in objs:
        if o.type == "MESH":
            n += sum(len(p.vertices) - 2 for p in o.data.polygons)
    return n


def main(render=False, only=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    items = {}
    if "envonly" in ARGV or "envonly" in os.environ.get("DP_ARGS", ""):
        coll, rt = build_envelope()
        objs = list(coll.all_objects)
        tc = json.load(open(os.path.join(HERE, "tricounts.json"))); tc["envelope"] = tri_count(objs)
        json.dump(tc, open(os.path.join(HERE, "tricounts.json"), "w"))
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs: o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "envelope.glb"), export_format="GLB", use_selection=True,
                                  export_apply=True, export_yup=True)
        print("TRIS envelope", tc["envelope"])
        if render:
            render_item(bpy.data.collections["envelope"], os.path.join(HERE, "envelope"))
            render_closeup()
        return None, None
    items["rubiks_cube"] = build_cube()
    items["specimen_jar"] = build_jar()
    items["coffee_mug"] = build_mug()
    items["sticky_notes"] = build_notes()
    items["pen_cup"] = build_pencup()
    items["envelope"] = build_envelope()
    scr = make_scramble()
    with open(os.path.join(HERE, "scramble.json"), "w") as f:
        json.dump({"scramble": " ".join(scr), "moves": scr, "notation": "WCA, clockwise as seen facing that face",
                   "axes": "cubie_x_y_z uses three.js/glTF axes: +x = R (red), +y = U (white), +z = F (green)",
                   "pivot": "rotate a layer about the cube centre = each cubie's own origin",
                   "layer_rule": "R:x=1 L:x=-1 U:y=1 D:y=-1 F:z=1 B:z=-1 (current positions, not home indices)",
                   "angles": "R,U,F = -90deg about +x,+y,+z; L,D,B = +90deg about +x,+y,+z; prime inverts; 2 = 180"}, f, indent=1)
    counts = {}
    for name, (coll, rt, *rest) in items.items():
        objs = list(coll.all_objects)
        counts[name] = tri_count(objs)
        # export at origin with root un-rotated so web gets canonical placement
        rz = rt.rotation_euler.z; rt.rotation_euler.z = 0
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs: o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, name + ".glb"), export_format="GLB", use_selection=True,
                                  export_apply=True, export_yup=True)
        rt.rotation_euler.z = rz
    print("TRIS", counts)
    with open(os.path.join(HERE, "tricounts.json"), "w") as f:
        json.dump(counts, f)
    # operator calls (glTF import/export) can invalidate python refs: re-fetch by name
    names = {"rubiks_cube": "obj_rubikscube_root", "specimen_jar": "obj_jar_root", "coffee_mug": "obj_mug_root",
             "sticky_notes": "obj_notes_root", "pen_cup": "obj_pencup_root", "envelope": "obj_envelope_body"}
    items = {k: (bpy.data.collections[k], bpy.data.objects[v],
                 [o for o in bpy.data.objects if o.name.startswith("cubie_")]) for k, v in names.items()}
    colls = [v[0] for v in items.values()]
    if render:
        targets = only or list(items)
        for name in targets:
            coll = items[name][0]
            solo(coll, colls)
            render_item(coll, os.path.join(HERE, name))
            if name == "rubiks_cube":
                cubies = items[name][2]
                apply_moves(cubies, scr)
                import preview
                s = preview._setup_scene(24, (480, 270))
                render_custom(coll, os.path.join(HERE, name, "preview_scrambled.png"))
                reset_cube(cubies)
        if "group" in (only or ["group"]):
            pass
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "desk_props.blend"))
    return items, colls


def render_closeup():
    """Envelope on a desk plane, 3/4 top view + flap-open view; same light rig as the shared previews."""
    import preview
    s = preview._setup_scene(32, (640, 360))
    bpy.ops.mesh.primitive_plane_add(size=0.8, location=(0, 0, 0)); pl = bpy.context.object; pl.name = "PV_desk"
    pl.data.materials.append(mat("PV_desk_wood", (0.4, 0.25, 0.1), 0.4, base_tex="desk_wood_albedo.png", rough_tex="desk_wood_rough.png"))
    c = Vector((0, 0, 0.01))
    preview._light("PV_key", "AREA", Vector((0.4, -0.35, 0.45)), c, 90, (1.0, 0.72, 0.45), 0.2)
    preview._light("PV_fill", "AREA", Vector((-0.5, 0.4, 0.4)), c, 60, (0.55, 0.68, 1.0), 0.6)
    cd = bpy.data.cameras.new("PV_cam"); cd.lens = 60
    cam = bpy.data.objects.new("PV_cam", cd); s.collection.objects.link(cam); s.camera = cam
    cam.location = (0.10, -0.38, 0.30)
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = os.path.join(HERE, "envelope", "preview_detail.png"); bpy.ops.render.render(write_still=True)
    fl = bpy.data.objects["obj_envelope_flap"]; fl.rotation_euler.x = math.radians(-140)
    s.render.filepath = os.path.join(HERE, "envelope", "preview_open.png"); bpy.ops.render.render(write_still=True)
    fl.rotation_euler.x = 0


def render_custom(coll, path, res=(480, 270)):
    """Same light rig as preview.py, 3/4 shot."""
    import preview
    objs = [o for o in bpy.data.objects if o.type == "MESH" and coll.name in [c.name for c in o.users_collection]]
    c, size = preview._bbox(objs)
    s = bpy.context.scene
    temp = []
    bpy.ops.mesh.primitive_plane_add(size=size * 12, location=(c.x, c.y, 0))
    fl = bpy.context.object
    m = bpy.data.materials.new("PV_floor"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.12, 0.09, 1)
    fl.data.materials.append(m); temp.append(fl)
    rr = size * 1.6
    temp.append(preview._light("PV_key", "AREA", c + Vector((rr * 0.7, -rr * 0.6, rr * 0.8)), c, 60 * size ** 2 * 6, (1.0, 0.78, 0.55), size * 0.4))
    temp.append(preview._light("PV_fill", "AREA", c + Vector((-rr, rr * 0.4, rr * 0.5)), c, 40 * size ** 2 * 6, (0.55, 0.68, 1.0), size * 1.2))
    temp.append(preview._light("PV_rim", "AREA", c + Vector((0, rr, rr * 0.9)), c, 30 * size ** 2 * 6, (1, 1, 1), size * 0.6))
    cd = bpy.data.cameras.new("PV_cam"); cam = bpy.data.objects.new("PV_cam", cd); s.collection.objects.link(cam); temp.append(cam)
    s.camera = cam
    v = Vector((0.75, -0.8, 0.55)).normalized() * size * 1.9
    cam.location = c + v
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for t in temp:
        bpy.data.objects.remove(t, do_unlink=True)


def render_group(items, colls, path):
    import preview
    for o in bpy.data.objects:
        o.hide_render = False
    s = preview._setup_scene(24, (480, 270))
    lay = {"rubiks_cube": (-0.16, -0.02, -20), "specimen_jar": (-0.02, 0.07, 8), "coffee_mug": (0.10, 0.17, -35),
           "sticky_notes": (0.02, -0.10, 0), "pen_cup": (0.25, 0.20, 12)}
    for k, (x, y, rz) in lay.items():
        rt = items[k][1]; rt.location = (x, y, 0); rt.rotation_euler.z = math.radians(rz)
    # wooden desk surface
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.05, 0.03, 0))
    desk = bpy.context.object; desk.name = "PV_desk"; desk.scale = (1.2, 0.7, 1)
    desk.data.materials.append(mat("PV_desk_wood", (0.4, 0.25, 0.1), 0.4, base_tex="desk_wood_albedo.png", rough_tex="desk_wood_rough.png"))
    c = Vector((0.04, 0.03, 0.03)); size = 0.6; rr = 0.9
    L = [preview._light("PV_key", "AREA", Vector((0.55, 0.45, 0.55)), c, 160, (1.0, 0.72, 0.45), 0.25),
         preview._light("PV_fill", "AREA", Vector((-0.6, 0.7, 0.6)), c, 110, (0.55, 0.68, 1.0), 0.8),
         preview._light("PV_rim", "AREA", Vector((0.0, 0.9, 0.5)), c, 40, (1, 1, 1), 0.4)]
    cd = bpy.data.cameras.new("PV_cam"); cd.lens = 45
    cam = bpy.data.objects.new("PV_cam", cd); s.collection.objects.link(cam); s.camera = cam
    cam.location = (0.02, -0.62, 0.42)
    cam.rotation_euler = (Vector((0.04, 0.04, 0.02)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = ARGV[1:] + os.environ.get("DP_ARGS", "").split()
    render = "render" in args
    only = [a for a in args if a not in ("render", "group")] or None
    items, colls = main(render, only if render else None)
    if "group" in args:
        render_group(items, colls, os.path.join(HERE, "preview_group.png"))
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "desk_props.blend"))
