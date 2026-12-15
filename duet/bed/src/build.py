"""Build the photoreal double bed: oak low platform frame, mattress with fitted sheet,
cloth-simulated oat linen duvet with a turned-down fold, two inflated cotton pillows and a
sage waffle throw draped across the foot.

Run with a Python 3.11 env that has the `bpy` wheel (Blender 5.0.1):
    python src/textures.py
    python src/build.py
Writes ../bed.glb, ../bed.blend and ../stats.txt. Blender is +Z up; the glTF export turns
this into Y up with the foot of the bed facing +Z. Origin is bottom-centre of the footprint.
"""
import math
import os
import random
import sys
import time

import bpy  # noqa: E402  (must come before bmesh/mathutils)
import bmesh
from mathutils import Matrix, Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
TEX = os.path.join(ROOT, "tex")
random.seed(7)

# ---------------------------------------------------------------- dimensions (metres)
MAT_W, MAT_L, MAT_H = 1.40, 2.00, 0.20       # double mattress
FRAME_W, FRAME_L = 1.48, 2.06                  # outer frame
RAIL_BOT, RAIL_TOP = 0.10, 0.31                # rails rise 6 cm above the slats, mattress sits in the frame
MAT_BOT = 0.25                                 # mattress sits on slats
MAT_TOP = MAT_BOT + MAT_H                      # 0.45, matches the room layout
HEAD_Y = MAT_L / 2                             # head end at +Y, foot at -Y
HB_TOP = 0.95                                  # headboard top


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    s.render.fps = 24
    return s


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def activate(ob):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)


def apply_mods(ob):
    activate(ob)
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


# ---------------------------------------------------------------- materials
def img(name, noncolor=False):
    path = os.path.join(TEX, name)
    im = bpy.data.images.load(path, check_existing=True)
    if noncolor:
        im.colorspace_settings.name = "Non-Color"
    return im


def pbr(name, tex, sheen=0.0, sheen_tint=(1, 1, 1), sheen_rough=0.5, normal_strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = False
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    uv = nt.nodes.new("ShaderNodeTexCoord")
    bc = nt.nodes.new("ShaderNodeTexImage")
    bc.image = img(f"{tex}_basecolor.jpg")
    rg = nt.nodes.new("ShaderNodeTexImage")
    rg.image = img(f"{tex}_rough.jpg", True)
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nm = nt.nodes.new("ShaderNodeTexImage")
    nm.image = img(f"{tex}_normal.png", True)
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = normal_strength
    for n in (bc, rg, nm):
        nt.links.new(uv.outputs["UV"], n.inputs["Vector"])
    nt.links.new(bc.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(rg.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], p.inputs["Roughness"])
    nt.links.new(nm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Metallic"].default_value = 0.0
    p.inputs["Specular IOR Level"].default_value = 0.35 if sheen else 0.5
    if sheen:
        p.inputs["Sheen Weight"].default_value = sheen
        p.inputs["Sheen Tint"].default_value = (*sheen_tint, 1)
        p.inputs["Sheen Roughness"].default_value = sheen_rough
    return m


def scale_uv(ob, su, sv=None, rot=0.0):
    """Turn the mesh's 0..1 UVs (or metric UVs) into repeats of a tile of su x sv metres."""
    sv = sv or su
    me = ob.data
    uvl = me.uv_layers.active.data
    c, s = math.cos(rot), math.sin(rot)
    for d in uvl:
        u, v = d.uv
        d.uv = ((u * c - v * s) / su, (u * s + v * c) / sv)


# ---------------------------------------------------------------- frame
def box(name, size, loc, bevel=0.003, segs=2):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    ob.location = loc
    if bevel:
        b = ob.modifiers.new("bevel", "BEVEL")
        b.width = bevel
        b.segments = segs
        b.limit_method = "ANGLE"
    return ob


def metric_box_uv(ob, grain_axis):
    """Box-project UVs in metres so wood grain runs along grain_axis ('x', 'y' or 'z')."""
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uvl = me.uv_layers.active.data
    mw = ob.matrix_world
    off = Vector((random.random(), random.random(), random.random()))
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = mw @ me.vertices[me.loops[li].vertex_index].co + off
            plane = [i for i in range(3) if i != ax]
            g = "xyz".index(grain_axis)
            if g in plane:
                other = plane[0] if plane[1] == g else plane[1]
                u, v = co[other], co[g]
            else:
                u, v = co[plane[0]], co[plane[1]]
            uvl[li].uv = (u / 0.6, v / 0.6)  # one oak tile covers 0.6 m


def build_frame(m_oak):
    parts = []
    t = 0.032  # board thickness
    rail_h = RAIL_TOP - RAIL_BOT
    zc = (RAIL_BOT + RAIL_TOP) / 2
    # side rails run along Y
    for sx in (-1, 1):
        r = box("obj_bed_frame_rail_side", (t, FRAME_L, rail_h), (sx * (FRAME_W / 2 - t / 2), 0, zc))
        metric_box_uv(r, "y")
        parts.append(r)
    # foot rail
    r = box("obj_bed_frame_rail_foot", (FRAME_W - 2 * t, t, rail_h), (0, -FRAME_L / 2 + t / 2, zc))
    metric_box_uv(r, "x")
    parts.append(r)
    # recessed legs / plinth blocks (set back so the bed looks like it floats)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lg = box("obj_bed_frame_leg", (0.07, 0.07, RAIL_BOT + 0.005),
                     (sx * (FRAME_W / 2 - 0.16), sy * (FRAME_L / 2 - 0.20), (RAIL_BOT + 0.005) / 2), bevel=0.002)
            metric_box_uv(lg, "z")
            parts.append(lg)
    # centre beam and slats under the mattress (visible only in the gap)
    beam = box("obj_bed_frame_beam", (0.05, FRAME_L - 0.1, 0.08), (0, 0, MAT_BOT - 0.04 - 0.02), bevel=0.002)
    metric_box_uv(beam, "y")
    parts.append(beam)
    n = 13
    for i in range(n):
        y = -FRAME_L / 2 + 0.12 + i * (FRAME_L - 0.24) / (n - 1)
        sl = box("obj_bed_frame_slat", (FRAME_W - 2 * t - 0.01, 0.07, 0.018), (0, y, MAT_BOT - 0.009), bevel=0.0015, segs=1)
        metric_box_uv(sl, "x")
        parts.append(sl)
    # headboard: two thick horizontal oak boards on posts, slight shadow gap between them
    hb_y = HEAD_Y + 0.045
    for sx in (-1, 1):
        post = box("obj_bed_frame_post", (0.05, 0.05, HB_TOP),
                   (sx * (FRAME_W / 2 - 0.025), hb_y, HB_TOP / 2), bevel=0.003)
        metric_box_uv(post, "z")
        parts.append(post)
    for z0, z1 in ((RAIL_BOT, 0.60), (0.612, HB_TOP - 0.012)):
        pnl = box("obj_bed_frame_headboard", (FRAME_W - 0.10, 0.028, z1 - z0),
                  (0, hb_y - 0.004, (z0 + z1) / 2), bevel=0.003)
        metric_box_uv(pnl, "x")
        parts.append(pnl)
    cap = box("obj_bed_frame_cap", (FRAME_W + 0.01, 0.07, 0.024), (0, hb_y, HB_TOP + 0.012), bevel=0.004, segs=3)
    metric_box_uv(cap, "x")
    parts.append(cap)
    for p in parts:
        p.data.materials.append(m_oak)
        apply_mods(p)
    activate(parts[0])
    for p in parts:
        p.select_set(True)
    bpy.ops.object.join()
    frame = bpy.context.object
    frame.name = frame.data.name = "obj_bed_frame"
    return frame


# ---------------------------------------------------------------- mattress
def build_mattress(m_sheet):
    ob = box("obj_bed_mattress", (MAT_W, MAT_L, MAT_H), (0, 0, MAT_BOT + MAT_H / 2), bevel=0.045, segs=4)
    apply_mods(ob)
    # soften: slight crown on top, sag at the edges, tiny lumps
    me = ob.data
    for v in me.vertices:
        if v.co.z > 0:
            ex = 1 - (abs(v.co.x) / (MAT_W / 2)) ** 6
            ey = 1 - (abs(v.co.y) / (MAT_L / 2)) ** 6
            v.co.z += 0.008 * ex * ey
    metric_box_uv(ob, "y")
    scale_uv(ob, 0.25 / 0.6)
    ob.data.materials.append(m_sheet)
    return ob


# ---------------------------------------------------------------- cloth helpers
def grid(name, nx, ny, sx, sy):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=nx, y_segments=ny, size=0.5, calc_uvs=True)
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    return link(bpy.data.objects.new(name, me))


def add_collision(ob, outer=0.004, friction=40.0):
    m = ob.modifiers.new("collision", "COLLISION")
    ob.collision.thickness_outer = outer
    ob.collision.cloth_friction = friction
    ob.collision.damping = 0.6
    return m


def cloth(ob, mass=0.3, bend=0.5, tension=15, quality=8, self_col=True, gravity=1.0, pressure=0.0, air=1.0, grow=0.0):
    m = ob.modifiers.new("cloth", "CLOTH")
    s = m.settings
    s.shrink_min = -grow  # negative shrink = cloth wants to be slightly larger, so it buckles into folds
    s.quality = quality
    s.mass = mass
    s.air_damping = air
    s.tension_stiffness = tension
    s.compression_stiffness = tension
    s.shear_stiffness = tension * 0.5
    s.bending_stiffness = bend
    s.effector_weights.gravity = gravity
    if pressure:
        s.use_pressure = True
        s.uniform_pressure_force = pressure
    c = m.collision_settings
    c.collision_quality = 6
    c.distance_min = 0.004
    c.use_self_collision = self_col
    c.self_distance_min = 0.006
    c.self_friction = 8
    return m


def run_sim(ob, frames):
    s = bpy.context.scene
    m = ob.modifiers["cloth"]
    m.point_cache.frame_start = 1
    m.point_cache.frame_end = frames
    s.frame_start, s.frame_end = 1, frames
    t = time.time()
    for f in range(1, frames + 1):
        s.frame_set(f)
    print(f"  sim {ob.name}: {frames} frames in {time.time() - t:.1f}s", flush=True)
    activate(ob)
    bpy.ops.object.modifier_apply(modifier="cloth")
    s.frame_set(1)


def remove_collision(ob):
    for m in list(ob.modifiers):
        if m.type == "COLLISION":
            ob.modifiers.remove(m)


# ---------------------------------------------------------------- duvet
def build_duvet(m_linen):
    L, W = 2.18, 2.02         # duvet 200 x 220 cm style, slightly generous for a double
    nx, ny = 96, 104
    ob = grid("obj_bed_duvet", nx, ny, W, L)
    foot = -MAT_L / 2 - 0.28  # hangs ~28 cm over the foot
    y_fold = 0.40             # hinge of the turned-down fold
    r = 0.03
    z0 = MAT_TOP + 0.03
    me = ob.data
    # metric UVs before reshaping: u across, v along the duvet
    uvl = me.uv_layers.active.data
    for li, loop in enumerate(me.loops):
        co = me.vertices[loop.vertex_index].co
        uvl[li].uv = (co.x + W / 2, co.y + L / 2)
    g_fold = ob.vertex_groups.new(name="fold")
    g_edge = ob.vertex_groups.new(name="free_edge")
    head_end = foot + L
    for v in me.vertices:
        yy = v.co.y + L / 2 + foot
        if yy > y_fold:
            g_fold.add([v.index], 1.0, "REPLACE")
        d = head_end - yy
        if d < 0.07:
            g_edge.add([v.index], 1.0 - d / 0.07, "REPLACE")
    for v in me.vertices:
        x, y = v.co.x, v.co.y + L / 2 + foot   # y now runs foot .. foot+L
        s = y - y_fold
        if s <= 0:
            nz = z0
            ny_ = y
        elif s < math.pi * r:
            a = s / r
            ny_ = y_fold + r * math.sin(a)
            nz = z0 + r * (1 - math.cos(a))
        else:
            ny_ = y_fold - (s - math.pi * r)
            nz = z0 + 2 * r
        # lived-in rumple: soft lumps plus a couple of long diagonal ridges
        lump = noise.noise(Vector((x * 2.2, ny_ * 2.2, 3.7))) * 0.035 + noise.noise(Vector((x * 6.0, ny_ * 6.0, 1.3))) * 0.012
        ridge = 0.015 * math.sin((x * 0.8 + ny_ * 1.6) * 4.2) * max(0, 1 - abs(x) / 0.7)
        k = 1.0 if s <= 0 else 0.25   # keep the turned-down band calm so it stays folded
        v.co = Vector((x * 0.985, ny_, nz + (lump + ridge) * k + (0.004 if s > 0 else 0)))
    scale_uv(ob, 0.30)  # one linen tile = 30 cm, weave ~1.2 mm per thread
    cloth(ob, mass=0.35, bend=1.5, tension=12, quality=7, self_col=True, grow=0.03)
    return ob


def build_pillow(m_cotton, name, w=0.66, d=0.46, seed=0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=14, use_grid_fill=True)
    for v in bm.verts:
        v.co = Vector((v.co.x * w, v.co.y * d, v.co.z * 0.03))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me))
    # smooth cube-projected UVs in metres
    me.uv_layers.new(name="UVMap")
    uvl = me.uv_layers.active.data
    for li, loop in enumerate(me.loops):
        co = me.vertices[loop.vertex_index].co
        uvl[li].uv = (co.x + seed * 0.17, co.y + (0.5 if co.z < 0 else 0))
    scale_uv(ob, 0.2)
    cloth(ob, mass=0.2, bend=0.4, tension=20, quality=6, self_col=False, gravity=0.0, pressure=9.0, air=4.0)
    run_sim(ob, 26)
    sm = ob.modifiers.new("smooth", "SMOOTH")  # irons out the saw-tooth the solver leaves on the seam
    sm.factor = 0.6
    sm.iterations = 4
    apply_mods(ob)
    return ob


def place_pillow(ob, x, tilt_deg, yaw_deg, mattress_top, headboard_y):
    me = ob.data
    rot = (Matrix.Rotation(math.radians(yaw_deg), 4, "Z") @ Matrix.Rotation(math.radians(-tilt_deg), 4, "X"))
    me.transform(rot)
    zs = [v.co.z for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    me.transform(Matrix.Translation((x, headboard_y - max(ys) - 0.004, mattress_top - min(zs) - 0.012)))
    # squash where it touches the mattress and the headboard (weight, contact)
    for v in me.vertices:
        if v.co.z < mattress_top + 0.01:
            v.co.z = max(v.co.z, mattress_top - 0.004)
        if v.co.y > headboard_y - 0.004:
            v.co.y = headboard_y - 0.004


def build_throw(m_waffle):
    W, L = 1.55, 0.62   # folded throw lying across the foot of the bed
    ob = grid("obj_bed_throw", 70, 28, W, L)
    me = ob.data
    uvl = me.uv_layers.active.data
    for li, loop in enumerate(me.loops):
        co = me.vertices[loop.vertex_index].co
        uvl[li].uv = (co.x + W / 2, co.y + L / 2)
    ang = math.radians(-6)
    for v in me.vertices:
        x, y = v.co.x, v.co.y
        lump = noise.noise(Vector((x * 3.0, y * 3.0, 9.1))) * 0.03
        x2 = x * math.cos(ang) - y * math.sin(ang) + 0.22
        y2 = x * math.sin(ang) + y * math.cos(ang) - 0.62
        v.co = Vector((x2, y2, MAT_TOP + 0.08 + lump))
    scale_uv(ob, 0.20)
    cloth(ob, mass=0.5, bend=1.2, tension=10, quality=10, self_col=False, grow=0.03)
    return ob


def curl_free_edge(ob, depth=0.016):
    """Roll the free edge of the turned-down band down onto the layer below so it reads
    as a soft, thick duvet edge instead of a knife-thin sheet."""
    gi = ob.vertex_groups["free_edge"].index
    for v in ob.data.vertices:
        for g in v.groups:
            if g.group == gi and g.weight > 0:
                v.co.z -= depth * g.weight ** 1.5


def finish_cloth(ob, thickness, smooth=1, rim_only=False, offset=1.0, group=None):
    me = ob.data
    me.update()
    s = ob.modifiers.new("solidify", "SOLIDIFY")
    s.thickness = thickness
    s.offset = offset
    if group:
        s.vertex_group = group
        s.invert_vertex_group = True       # no rim on the turned-down band
        s.thickness_vertex_group = 0.0
    s.use_rim_only = rim_only
    s.use_even_offset = True
    if smooth:
        ss = ob.modifiers.new("subsurf", "SUBSURF")
        ss.levels = smooth
    apply_mods(ob)
    for p in ob.data.polygons:
        p.use_smooth = True


def crease(ob, amp, zmin, seed=0.0):
    """Washed-linen creases: ridged noise along the normal, stretched along a few random
    directions so they read as soft folds rather than bumps. Only on the visible top."""
    me = ob.data
    me.update()
    dirs = [Vector((math.cos(a), math.sin(a), 0)) for a in (0.4 + seed, 1.9 + seed, 2.8 + seed)]
    for v in me.vertices:
        if v.co.z < zmin:
            continue
        p = v.co
        h = 0.0
        for k, d in enumerate(dirs):
            along = p.dot(d)
            across = p.dot(Vector((-d.y, d.x, 0)))
            q = Vector((along * 1.6, across * 7.0, k * 7.3 + seed))
            n = noise.noise(q)
            h += math.copysign(abs(n) ** 0.7, n) * (0.6 if k else 1.0)  # soft, long folds
        fade = min(1.0, (v.co.z - zmin) / 0.03)
        v.co += v.normal * h * amp * fade
    me.update()
    ob.update_tag()
    bpy.context.view_layer.update()


def lift_onto(ob, base, gap, radius=0.018):
    """Keep ob resting on top of base: each vertex is raised to the highest point of base
    within `radius` (so base's small bumps can't poke through between ob's vertices)."""
    from mathutils.bvhtree import BVHTree
    bm = base.data
    tree = BVHTree.FromPolygons([v.co.copy() for v in bm.vertices], [list(p.vertices) for p in bm.polygons])
    offs = [Vector((0, 0, 0))] + [Vector((radius * math.cos(a), radius * math.sin(a), 0))
                                  for a in (0, 1.257, 2.513, 3.770, 5.027)]
    moved = 0
    for v in ob.data.vertices:
        top = None
        for o in offs:
            hit = tree.ray_cast(v.co + o + Vector((0, 0, 0.3)), Vector((0, 0, -1)))
            if hit[0] is not None and hit[1].z > 0.4 and abs(hit[0].z - v.co.z) < 0.06:
                top = hit[0].z if top is None else max(top, hit[0].z)
        if top is not None and v.co.z < top + gap:
            v.co.z = top + gap
            moved += 1
    print(f"  lifted {moved} verts of {ob.name}")


def relax_spikes(ob, max_edge=0.08, rounds=8):
    """Pull back the odd vertex the solver flung away (edges far longer than the grid)."""
    me = ob.data
    nbr = {i: [] for i in range(len(me.vertices))}
    for e in me.edges:
        a, b = e.vertices
        nbr[a].append(b)
        nbr[b].append(a)
    total = 0
    for _ in range(rounds):
        bad = [i for i, ns in nbr.items() if ns and max((me.vertices[i].co - me.vertices[j].co).length for j in ns) > max_edge]
        if not bad:
            break
        total += len(bad)
        for i in bad:
            ns = nbr[i]
            good = [j for j in ns if j not in bad] or ns
            me.vertices[i].co = sum((me.vertices[j].co for j in good), Vector()) / len(good)
    print(f"  relaxed {total} spike verts on {ob.name}")


def decimate(ob, target_tris):
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    if tris <= target_tris:
        return
    m = ob.modifiers.new("dec", "DECIMATE")
    m.ratio = target_tris / tris
    m.use_collapse_triangulate = True
    apply_mods(ob)


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def main():
    t0 = time.time()
    reset()
    m_oak = pbr("M_bed_oak", "oak", normal_strength=0.6)
    m_linen = pbr("M_bed_duvet_linen_oat", "linen_oat", sheen=0.35, sheen_tint=(0.95, 0.9, 0.82), sheen_rough=0.35, normal_strength=1.0)
    m_cotton = pbr("M_bed_pillow_cotton_white", "cotton_white", sheen=0.25, sheen_rough=0.4, normal_strength=0.8)
    m_sheet = pbr("M_bed_sheet_cotton_white", "cotton_white", sheen=0.25, sheen_rough=0.4, normal_strength=0.8)
    m_waffle = pbr("M_bed_throw_waffle_sage", "waffle_sage", sheen=0.45, sheen_tint=(0.85, 0.95, 0.85), sheen_rough=0.5, normal_strength=1.2)

    frame = build_frame(m_oak)
    mattress = build_mattress(m_sheet)
    add_collision(mattress, outer=0.006, friction=80)
    proxy = box("proxy_frame", (FRAME_W, FRAME_L, RAIL_TOP - 0.01), (0, 0, (RAIL_TOP - 0.01) / 2), bevel=0.015, segs=3)
    apply_mods(proxy)
    add_collision(proxy, outer=0.004, friction=40)

    print("simulating duvet", flush=True)
    duvet = build_duvet(m_linen)
    run_sim(duvet, int(os.environ.get("BED_DUVET_FRAMES", 64)))
    crease(duvet, 0.006, MAT_TOP - 0.02)
    duvet.data.materials.append(m_linen)

    print("simulating pillows", flush=True)
    p1 = build_pillow(m_cotton, "obj_bed_pillow_left", seed=1)
    p2 = build_pillow(m_cotton, "obj_bed_pillow_right", w=0.65, d=0.45, seed=2)
    hb_face = HEAD_Y + 0.045 - 0.004 - 0.014
    place_pillow(p1, -0.33, 62, 3, MAT_TOP + 0.004, hb_face)
    place_pillow(p2, 0.34, 58, -4, MAT_TOP + 0.004, hb_face - 0.03)
    for p in (p1, p2):
        p.data.materials.append(m_cotton)
        for poly in p.data.polygons:
            poly.use_smooth = True

    add_collision(duvet, outer=0.012, friction=60)
    print("simulating throw", flush=True)
    throw = build_throw(m_waffle)
    run_sim(throw, int(os.environ.get("BED_THROW_FRAMES", 45)))
    crease(throw, 0.0025, MAT_TOP, seed=3.0)
    throw.data.materials.append(m_waffle)
    for o in (mattress, duvet):
        remove_collision(o)
    bpy.data.objects.remove(proxy, do_unlink=True)
    lift_onto(throw, duvet, 0.004)
    relax_spikes(duvet)
    relax_spikes(throw)
    # thickness: a puffy rim so the duvet edge reads as a filled duvet, not a sheet
    curl_free_edge(duvet)
    # rim-only with offset -1 keeps the simulated surface in place and hangs a 3 cm hem under it
    finish_cloth(duvet, 0.03, smooth=0, rim_only=True, offset=-1.0, group="fold")
    finish_cloth(throw, 0.012, smooth=0)

    for p in mattress.data.polygons:
        p.use_smooth = True
    decimate(duvet, 26000)
    decimate(throw, 9000)
    for p in (p1, p2):
        decimate(p, 4200)

    objs = [frame, mattress, duvet, p1, p2, throw]
    for o in objs:  # bake transforms so every node sits at the bottom-centre origin
        o.data.transform(o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
    for o in (duvet, throw):
        for v in o.data.vertices:
            v.co.z = max(v.co.z, 0.004)
    # sanity: footprint centred, nothing below the floor
    minz = min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices)
    print("min z", round(minz, 4))
    stats = {o.name: tri_count(o) for o in objs}
    total = sum(stats.values())
    with open(os.path.join(ROOT, "stats.txt"), "w") as f:
        for k, v in stats.items():
            f.write(f"{k}: {v} triangles\n")
        f.write(f"TOTAL: {total} triangles\n")
    print(stats, "TOTAL", total)

    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_as_mainfile(relative_remap=True, filepath=os.path.join(ROOT, "bed.blend"), compress=True, copy=True)
    activate(objs[0])
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, "bed.glb"), export_format="GLB",
                              use_selection=True, export_apply=True, export_yup=True,
                              export_image_format="AUTO")
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
