"""Road bike on a wheel-on indoor trainer. Rebuilds everything from scratch (idempotent).
Run: python build.py [--render]
Units m, +Z up, floor z=0. Drive side faces -Y (towards the front camera).
"""
import math, os, sys, subprocess
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
if not os.path.exists(os.path.join(TEX, "carbon_col.png")):
    subprocess.run(["python3", "-I", os.path.join(HERE, "textures.py")], check=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene

# ------------------------------------------------------------------ geometry
R_WHEEL = 0.336          # 700x25c: 622 BSD + 2 x 25 mm
LIFT = 0.035             # trainer lifts rear tyre 35 mm; riser block matches
AZ = R_WHEEL + LIFT      # axle height
REAR = Vector((0, 0, AZ))
BB = Vector((0.404, 0, AZ - 0.07))
ST_DIR = Vector((-math.cos(math.radians(73.5)), 0, math.sin(math.radians(73.5))))
SEAT_CL = BB + ST_DIR * 0.53
HT_TOP = BB + Vector((0.385, 0, 0.565))
HA = math.radians(73)
AX_DIR = Vector((math.cos(HA), 0, -math.sin(HA)))   # steering axis, downwards
HT_BOT = HT_TOP + AX_DIR * 0.16
t = (HT_BOT.z - AZ) / math.sin(HA)
FRONT = HT_BOT + AX_DIR * t + Vector((0.045 / math.sin(HA), 0, 0))
FRONT.z = AZ


def obj_from(name, verts, faces, uvs=None, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if uvs is not None:
        uvl = me.uv_layers.new(name="UVMap")
        i = 0
        for f in me.polygons:
            for li in f.loop_indices:
                uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    me.validate()
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    SC.collection.objects.link(o)
    if mat:
        me.materials.append(mat)
    return o


def frames(pts):
    """parallel-transport frames along a polyline"""
    tans = []
    for i in range(len(pts)):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]
        tans.append((b - a).normalized())
    up = Vector((0, 1, 0)) if abs(tans[0].y) < 0.9 else Vector((0, 0, 1))
    n = tans[0].cross(up).normalized()
    out = []
    for i, tg in enumerate(tans):
        if i:
            n = (n - tg * n.dot(tg)).normalized()
        out.append((tg, n, tg.cross(n)))
    return out


def sweep(name, pts, rad, seg=12, mat=None, closed=False, uv_scale=0.1, prof=None):
    """tube along pts. rad: float, list, or (a,b) ellipse per point via prof list of (a,b)."""
    pts = [Vector(p) for p in pts]
    fr = frames(pts)
    verts, uvs, faces = [], [], []
    L = 0.0
    for i, p in enumerate(pts):
        if i:
            L += (p - pts[i - 1]).length
        tg, n, b = fr[i]
        if prof:
            ra, rb = prof[i]
        else:
            ra = rb = rad[i] if isinstance(rad, (list, tuple)) else rad
        circ = 2 * math.pi * max(ra, rb)
        for j in range(seg + 1):
            a = 2 * math.pi * j / seg
            verts.append(p + n * math.cos(a) * ra + b * math.sin(a) * rb)
            uvs.append((j / seg * circ / uv_scale, L / uv_scale))
    rows = len(pts)
    for i in range(rows - 1 + (1 if closed else 0)):
        i2 = (i + 1) % rows
        for j in range(seg):
            faces.append((i * (seg + 1) + j, i * (seg + 1) + j + 1, i2 * (seg + 1) + j + 1, i2 * (seg + 1) + j))
    if not closed:  # caps
        for i, rev in ((0, True), (rows - 1, False)):
            c = list(range(i * (seg + 1), i * (seg + 1) + seg))
            faces.append(tuple(reversed(c)) if rev else tuple(c))
    return obj_from(name, verts, faces, uvs, mat)


def lathe(name, prof, seg=32, mat=None, axis="Y", center=(0, 0, 0), uv_scale=0.1):
    """prof: list of (r, h). Revolved around local axis, placed at center."""
    verts, uvs, faces = [], [], []
    L = [0.0]
    for i in range(1, len(prof)):
        L.append(L[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
    for j in range(seg + 1):
        a = 2 * math.pi * j / seg
        for i, (r, h) in enumerate(prof):
            x, z = r * math.cos(a), r * math.sin(a)
            if axis == "Y":
                v = (x, h, z)
            elif axis == "Z":
                v = (x, z, h)
            else:
                v = (h, x, z)
            verts.append(Vector(v) + Vector(center))
            uvs.append((j / seg, L[i] / uv_scale))
    n = len(prof)
    for j in range(seg):
        for i in range(n - 1):
            faces.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
    o = obj_from(name, verts, faces, uvs, mat)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(o.data); bm.free()
    return o


def box(name, size, loc, mat=None, bevel=0.002, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        m = o.modifiers.new("bev", "BEVEL"); m.width = bevel; m.segments = 2
        m.limit_method = "ANGLE"
    if mat:
        o.data.materials.append(mat)
    bpy.ops.uv.smart_project() if False else None
    return o


def join(name, objs, origin=None):
    for o in objs:
        for m in list(o.modifiers):
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name; o.data.name = name
    if origin is not None:
        SC.cursor.location = origin
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    return o


# ------------------------------------------------------------------ materials
def img(n, non_color=False):
    p = os.path.join(TEX, n)
    im = bpy.data.images.load(p, check_existing=True)
    if non_color:
        im.colorspace_settings.name = "Non-Color"
    return im


def mat(name, col=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, tex=None, coat=0.0, sheen=0.0,
        alpha=False, trans=0.0, rough_tex="grunge.png", rough_amt=0.15):
    m = bpy.data.materials.new("M_bike_" + name)
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; Lk = nt.links
    p = N["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if coat:
        p.inputs["Coat Weight"].default_value = coat
        p.inputs["Coat Roughness"].default_value = 0.08
    if sheen:
        p.inputs["Sheen Weight"].default_value = sheen
        p.inputs["Sheen Roughness"].default_value = 0.6
    if trans:
        p.inputs["Transmission Weight"].default_value = trans
    tex = tex or {}
    if "col" in tex:
        t = N.new("ShaderNodeTexImage"); t.image = img(tex["col"])
        Lk.new(t.outputs["Color"], p.inputs["Base Color"])
        if alpha:
            Lk.new(t.outputs["Alpha"], p.inputs["Alpha"])
            m.blend_method = "CLIP" if hasattr(m, "blend_method") else None
    if "rgh" in tex:
        t = N.new("ShaderNodeTexImage"); t.image = img(tex["rgh"], True)
        s = N.new("ShaderNodeSeparateColor")
        Lk.new(t.outputs["Color"], s.inputs[0]); Lk.new(s.outputs[1], p.inputs["Roughness"])
    elif rough_tex:
        # roughness never flat: grunge map scaled around the base value (exported baked as image
        # on glTF side we keep it simple: the image drives roughness directly via a ramp-free mix)
        t = N.new("ShaderNodeTexImage"); t.image = img(rough_tex, True)
        mr = N.new("ShaderNodeMath"); mr.operation = "MULTIPLY_ADD"
        Lk.new(t.outputs["Color"], mr.inputs[0])
        mr.inputs[1].default_value = rough_amt * 2
        mr.inputs[2].default_value = rough - rough_amt
        Lk.new(mr.outputs[0], p.inputs["Roughness"])
    if "nrm" in tex:
        t = N.new("ShaderNodeTexImage"); t.image = img(tex["nrm"], True)
        nm = N.new("ShaderNodeNormalMap")
        Lk.new(t.outputs["Color"], nm.inputs["Color"]); Lk.new(nm.outputs[0], p.inputs["Normal"])
    return m


M = {
    "carbon": mat("carbon", tex={"col": "carbon_col.png", "nrm": "carbon_nrm.png", "rgh": "carbon_rgh.png"}, coat=1.0),
    "blue": mat("paint_blue", (0.03, 0.12, 0.42), 0.3, coat=1.0),
    "tyre": mat("tyre", tex={"col": "tyre_col.png", "nrm": "tyre_nrm.png", "rgh": "tyre_rgh.png"}),
    "rim": mat("rim_carbon", tex={"col": "carbon_col.png", "nrm": "carbon_nrm.png", "rgh": "carbon_rgh.png"}),
    "brake_track": mat("brake_track", (0.09, 0.09, 0.09), 0.55),
    "spoke": mat("spoke", (0.05, 0.05, 0.055), 0.35, 1.0),
    "alu": mat("alu", (0.75, 0.75, 0.76), 0.3, 1.0),
    "alu_black": mat("alu_anod_black", (0.04, 0.04, 0.045), 0.35, 1.0),
    "steel": mat("steel", (0.62, 0.62, 0.62), 0.25, 1.0),
    "tape": mat("bartape", tex={"col": "bartape_col.png", "nrm": "bartape_nrm.png", "rgh": "bartape_rgh.png"}),
    "rubber": mat("rubber", (0.035, 0.035, 0.035), 0.75),
    "chain": mat("chain", (0.3, 0.3, 0.3), 0.35, 1.0, tex={"col": "chain_col.png", "nrm": "chain_nrm.png"}, alpha=True),
    "saddle": mat("saddle", tex={"col": "saddle_col.png", "nrm": "saddle_nrm.png", "rgh": "saddle_rgh.png"}),
    "powder": mat("trainer_powdercoat", (0.035, 0.036, 0.038), 0.5, 0.0, rough_amt=0.12),
    "plastic": mat("plastic_dark", (0.05, 0.05, 0.055), 0.45),
    "riser": mat("riser_plastic", (0.06, 0.06, 0.065), 0.6),
    "towel": mat("towel", tex={"col": "towel_col.png", "nrm": "towel_nrm.png"}, rough=0.9, sheen=0.6, rough_tex=None),
    "bottle": mat("bottle", tex={"col": "bottle_col.png"}, rough=0.35),
    "cage": mat("cage_alu", (0.05, 0.05, 0.06), 0.35, 1.0),
}

made = {}

# ------------------------------------------------------------------ frame
def ell(a, b, n):
    return [(a, b)] * n


def tube(name, a, b, ra, rb=None, n=8, m=None, y=0.0, bow=0.0):
    a, b = Vector(a), Vector(b)
    pts = []
    for i in range(n):
        s = i / (n - 1)
        p = a.lerp(b, s); p.y += y if isinstance(y, float) else 0
        p.z += math.sin(math.pi * s) * bow
        pts.append(p)
    rb = rb if rb is not None else ra
    return sweep(name, pts, None, 16, m or M["carbon"], prof=[(ra, rb)] * n)


fr = []
fr.append(tube("tt", SEAT_CL + Vector((0, 0, -0.02)), HT_TOP + Vector((0, 0, -0.025)), 0.016, 0.019))
fr.append(tube("dt", HT_BOT + Vector((-0.01, 0, 0.03)), BB, 0.022, 0.024))
fr.append(tube("st", BB, SEAT_CL + ST_DIR * 0.02, 0.016, 0.017))
fr.append(lathe("ht", [(0.0001, 0), (0.025, 0), (0.026, 0.004), (0.022, 0.18), (0.021, 0.184), (0.0001, 0.184)], 24, M["carbon"], "X"))
ht = fr[-1]
ht.matrix_world = Matrix.Translation(HT_BOT - AX_DIR * 0.012) @ Vector((-1, 0, 0)).rotation_difference(-AX_DIR).to_matrix().to_4x4()
fr.append(lathe("bb", [(0.0001, -0.043), (0.022, -0.043), (0.023, 0.043), (0.0001, 0.043)], 24, M["carbon"], "Y", BB))
for s in (-1, 1):
    drop = REAR + Vector((0.0, s * 0.065, 0))
    fr.append(sweep("cs%d" % s, [BB + Vector((-0.01, s * 0.03, -0.01)), BB.lerp(drop, 0.3) + Vector((0, s * 0.028, 0)), BB.lerp(drop, 0.75) + Vector((0, s * 0.008, 0)), drop + Vector((0.01, 0, 0))], None, 12, M["carbon"], prof=[(0.012, 0.010), (0.011, 0.009), (0.009, 0.008), (0.007, 0.006)]))
    fr.append(sweep("ss%d" % s, [SEAT_CL + Vector((0, s * 0.012, -0.05)), SEAT_CL.lerp(drop, 0.3) + Vector((0, s * 0.025, 0)), drop + Vector((0.008, 0, 0.012))], None, 12, M["carbon"], prof=[(0.010, 0.008), (0.008, 0.007), (0.007, 0.006)]))
    fr.append(box("dropout%d" % s, (0.035, 0.006, 0.028), drop + Vector((0.01, s * 0.0, 0.004)), M["alu_black"], 0.001))
    # fork legs
    ftop = HT_BOT - AX_DIR * 0.01 + Vector((0, s * 0.032, 0))
    fend = FRONT + Vector((0, s * 0.05, 0))
    mid = ftop.lerp(fend, 0.5) + Vector((0.012, s * 0.006, 0))
    fr.append(sweep("fork%d" % s, [ftop, ftop.lerp(mid, 0.5), mid, mid.lerp(fend, 0.6), fend + Vector((0, 0, 0.004))], None, 12, M["carbon"], prof=[(0.017, 0.012), (0.016, 0.011), (0.014, 0.009), (0.011, 0.008), (0.006, 0.005)]))
# blue accent band on the seat-tube top and fork crown
fr.append(lathe("crown", [(0.0001, -0.04), (0.02, -0.042), (0.024, 0), (0.02, 0.042), (0.0001, 0.04)], 20, M["blue"], "Y", HT_BOT + AX_DIR * 0.012))
fr.append(tube("stband", SEAT_CL - ST_DIR * 0.06, SEAT_CL - ST_DIR * 0.02, 0.0172, n=2, m=M["blue"]))
# seatpost + saddle clamp
SP_TOP = BB + ST_DIR * 0.70
fr.append(tube("seatpost", SEAT_CL - ST_DIR * 0.03, SP_TOP, 0.0136, n=2, m=M["carbon"]))
fr.append(tube("seatclamp", SEAT_CL - ST_DIR * 0.002, SEAT_CL + ST_DIR * 0.016, 0.019, n=2, m=M["alu_black"]))
# rear QR skewer: static, the trainer cups clamp its nuts
fr.append(lathe("skewer", [(0.0001, -0.088), (0.011, -0.088), (0.011, -0.072), (0.0045, -0.072), (0.0045, 0.072), (0.011, 0.072), (0.011, 0.088), (0.0001, 0.088)], 16, M["steel"], "Y", REAR))
fr.append(lathe("fskewer", [(0.0001, -0.07), (0.010, -0.07), (0.010, -0.052), (0.0045, -0.052), (0.0045, 0.052), (0.010, 0.052), (0.010, 0.07), (0.0001, 0.07)], 16, M["steel"], "Y", FRONT))
frame = join("obj_bike_frame", fr)

# ------------------------------------------------------------------ cockpit
STEER_TOP = HT_TOP - AX_DIR * 0.035
cp = [tube("spacers", HT_TOP - AX_DIR * 0.0, STEER_TOP, 0.0165, n=2, m=M["carbon"])]
stem_dir = Vector((math.cos(math.radians(-6 + 17)), 0, math.sin(math.radians(-6 + 17)) * 0.3)).normalized()
stem_dir = Vector((1, 0, -0.1)).normalized()
CLAMP = STEER_TOP - AX_DIR * 0.02 + stem_dir * 0.10
cp.append(tube("stem", STEER_TOP - AX_DIR * 0.02 - stem_dir * 0.02, CLAMP, 0.017, 0.015, n=2, m=M["alu_black"]))
cp.append(tube("stemcap", STEER_TOP - AX_DIR * 0.04, STEER_TOP + AX_DIR * 0.0, 0.019, n=2, m=M["alu_black"]))
drop_prof = [(0, 0), (0.035, -0.004), (0.068, -0.025), (0.082, -0.06), (0.074, -0.098), (0.045, -0.122), (0.0, -0.128), (-0.05, -0.126)]
def side_pts(s):
    return [CLAMP + Vector((dx, s * 0.21, dz)) for dx, dz in drop_prof]
cp.append(sweep("bar_top", [CLAMP + Vector((0, -0.2, 0)), CLAMP + Vector((0, 0.2, 0))], 0.0125, 16, M["alu_black"]))
for s in (-1, 1):
    pts = [CLAMP + Vector((0, s * 0.10, 0)), CLAMP + Vector((0, s * 0.18, 0)), CLAMP + Vector((0.006, s * 0.205, -0.001))] + side_pts(s)[1:]
    cp.append(sweep("tape%d" % s, pts, 0.0138, 16, M["tape"], uv_scale=0.25))
    # hood + lever (rubber hood over lever body)
    hp = CLAMP + Vector((0.083, s * 0.21, -0.045))
    hood = sweep("hood%d" % s, [hp + Vector((-0.03, 0, -0.012)), hp + Vector((0.0, 0, 0.012)), hp + Vector((0.035, 0, 0.022)), hp + Vector((0.05, 0, 0.018))], None, 12, M["rubber"], prof=[(0.016, 0.014), (0.019, 0.015), (0.017, 0.013), (0.009, 0.009)])
    cp.append(hood)
    lev = sweep("lever%d" % s, [hp + Vector((0.048, 0, 0.012)), hp + Vector((0.055, 0, -0.04)), hp + Vector((0.045, 0, -0.09)), hp + Vector((0.03, 0, -0.12))], None, 8, M["alu_black"], prof=[(0.006, 0.004)] * 4)
    cp.append(lev)
    # bar-end plug
    cp.append(tube("plug%d" % s, side_pts(s)[-1] + Vector((-0.004, 0, 0)), side_pts(s)[-1] + Vector((0.002, 0, 0)), 0.0142, n=2, m=M["rubber"]))
    # gear/brake housing from hood into the tape
    cp.append(sweep("housing%d" % s, [hp + Vector((-0.02, -s * 0.004, -0.01)), hp + Vector((-0.06, -s * 0.03, -0.0)), CLAMP + Vector((-0.02, s * 0.12, -0.04)), HT_TOP + Vector((0.02, s * 0.03, -0.05)), HT_TOP + Vector((0.0, s * 0.024, -0.10))], 0.0025, 8, M["rubber"]))
cockpit = join("obj_bike_cockpit", cp)

# ------------------------------------------------------------------ saddle (worn)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=14, location=(0, 0, 0))
sd = bpy.context.object
for v in sd.data.vertices:
    x, y, z = v.co
    xx = x * 0.135
    k = 1.0 - max(0, (x + 0.1)) * 0.36  # narrow nose (+x)
    k = max(0.22, k) if x > -0.2 else k
    yy = y * 0.072 * k
    zz = z * 0.018 + (0.012 if z > 0 else 0) * (1 - abs(y) ** 2) - 0.008 * x * x
    if z < 0:
        zz = z * 0.012
    v.co = (xx, yy, zz)
sd.data.shade_smooth()
uvl = sd.data.uv_layers[0]
for f in sd.data.polygons:
    for li in f.loop_indices:
        co = sd.data.vertices[sd.data.loops[li].vertex_index].co
        uvl.data[li].uv = (co.y / 0.15 + 0.5, co.x / 0.27 + 0.5)
sd.data.materials.append(M["saddle"])
SADDLE_C = SP_TOP + Vector((0.015, 0, 0.045))
sd.location = SADDLE_C
sd.rotation_euler = (0, math.radians(-2), 0)
rails = []
for s in (-1, 1):
    rails.append(sweep("rail%d" % s, [SADDLE_C + Vector((-0.10, s * 0.035, -0.008)), SADDLE_C + Vector((-0.06, s * 0.025, -0.026)), SADDLE_C + Vector((0.04, s * 0.022, -0.026)), SADDLE_C + Vector((0.09, s * 0.008, -0.01))], 0.0035, 8, M["steel"]))
rails.append(box("sp_clamp", (0.04, 0.05, 0.012), SADDLE_C + Vector((-0.012, 0, -0.03)), M["alu_black"]))
rails.append(tube("sp_head", SP_TOP - ST_DIR * 0.01, SADDLE_C + Vector((-0.012, 0, -0.034)), 0.014, n=2, m=M["alu_black"]))
saddle = join("obj_bike_saddle", [sd] + rails)

# ------------------------------------------------------------------ wheels (separate, origin at hub)
def wheel(name, center, rear):
    parts = []
    c = Vector(center)
    # tyre: torus, uv u repeats 4x around the wheel, v around the section
    seg, sseg, rr, rt = 144, 16, R_WHEEL - 0.0125, 0.0125
    verts, uvs, faces = [], [], []
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg
        for j in range(sseg + 1):
            b = 2 * math.pi * j / sseg  # j=0 inner(bead) going around
            bb = b - math.pi
            r = rr + math.cos(bb) * rt * -1
            # flatten the bead side into the rim
            y = math.sin(bb) * rt * 0.92
            verts.append(c + Vector((r * math.cos(a), y, r * math.sin(a))))
            uvs.append((i / seg * 4, j / sseg))
    for i in range(seg):
        for j in range(sseg):
            n = sseg + 1
            faces.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j))
    parts.append(obj_from("tyre", verts, faces, uvs, M["tyre"]))
    rim = lathe("rim", [(0.3118, -0.0095), (0.305, -0.0105), (0.300, -0.0110), (0.29, -0.011), (0.280, -0.0085), (0.276, -0.004), (0.275, 0.0), (0.276, 0.004), (0.280, 0.0085), (0.29, 0.011), (0.300, 0.0110), (0.305, 0.0105), (0.3118, 0.0095)], 96, M["rim"], "Y", c)
    rim.data.materials.append(M["brake_track"])
    for f in rim.data.polygons:
        if all(rim.data.vertices[v].co.y - c.y and math.hypot(rim.data.vertices[v].co.x - c.x, rim.data.vertices[v].co.z - c.z) > 0.2995 for v in f.vertices):
            f.material_index = 1
    parts.append(rim)
    # hub
    hw = 0.065 if rear else 0.05
    parts.append(lathe("hub", [(0.0055, -hw + 0.004), (0.012, -hw + 0.006), (0.024, -hw + 0.02), (0.026, -hw + 0.024), (0.013, -hw + 0.03), (0.012, 0), (0.013, hw - 0.03), (0.026, hw - 0.024), (0.024, hw - 0.02), (0.012, hw - 0.006), (0.0055, hw - 0.004)], 24, M["alu_black"], "Y", c))
    # spokes: 20 front radial, 24 rear (2-cross approximated as tangential)
    ns = 24 if rear else 20
    for k in range(ns):
        side = 1 if k % 2 else -1
        a = 2 * math.pi * k / ns
        ha = a + (0.35 * side if rear else 0)
        p0 = c + Vector((0.024 * math.cos(ha), side * (hw - 0.022), 0.024 * math.sin(ha)))
        p1 = c + Vector((0.276 * math.cos(a), side * 0.002, 0.276 * math.sin(a)))
        parts.append(sweep("spk", [p0, p1], 0.0011, 4, M["spoke"]))
    if rear:  # 11-28 cassette, drive side (-Y)
        teeth = [11, 12, 13, 14, 15, 17, 19, 21, 23, 25, 28]
        for i, tz in enumerate(teeth):
            r = tz * 0.0127 / (2 * math.pi) + 0.001
            y = -0.020 - (10 - i) * 0.0039
            parts.append(lathe("cog", [(0.012, y - 0.0009), (r, y - 0.0009), (r + 0.0012, y), (r, y + 0.0009), (0.012, y + 0.0009)], max(24, tz * 2), M["steel"], "Y", c))
    w = join(name, parts, origin=c)
    return w


wf = wheel("obj_bike_wheel_front", FRONT, False)
wr = wheel("obj_bike_wheel_rear", REAR, True)

# ------------------------------------------------------------------ crank (origin at BB axle)
cr = []
CHY = -0.045
for tz, y in ((50, CHY), (34, CHY + 0.006)):
    r = tz * 0.0127 / (2 * math.pi)
    cr.append(lathe("ring%d" % tz, [(r - 0.012, y - 0.002), (r, y - 0.002), (r + 0.003, y), (r, y + 0.002), (r - 0.012, y + 0.002)], tz * 2, M["alu_black"], "Y", BB))
cr.append(lathe("spindle", [(0.0001, -0.07), (0.012, -0.07), (0.012, 0.07), (0.0001, 0.07)], 16, M["steel"], "Y", BB))
ang = math.radians(-35)
for s in (-1, 1):
    d = Vector((math.cos(ang), 0, math.sin(ang))) * (1 if s < 0 else -1)
    y = CHY - 0.01 if s < 0 else 0.055
    a0 = BB + Vector((0, y, 0)); a1 = a0 + d * 0.172
    cr.append(sweep("arm%d" % s, [a0, a0.lerp(a1, 0.5), a1], None, 10, M["alu_black"], prof=[(0.018, 0.009), (0.013, 0.008), (0.011, 0.008)]))
    # road pedal (clipless body) + spindle
    py = a1.y + s * 0.012
    cr.append(tube("pspindle%d" % s, a1, a1 + Vector((0, s * 0.055, 0)), 0.0055, n=2, m=M["steel"]))
    cr.append(box("pedal%d" % s, (0.075, 0.06, 0.014), a1 + Vector((0.004, s * 0.042, 0)), M["plastic"], 0.003))
    cr.append(box("cleat%d" % s, (0.035, 0.03, 0.004), a1 + Vector((0.004, s * 0.042, 0.009)), M["steel"], 0.001))
for k in range(4):  # spider arms
    a = math.radians(45 + 90 * k)
    cr.append(sweep("spider", [BB + Vector((0.015 * math.cos(a), CHY - 0.004, 0.015 * math.sin(a))), BB + Vector((0.068 * math.cos(a), CHY - 0.003, 0.068 * math.sin(a)))], None, 8, M["alu_black"], prof=[(0.007, 0.004)] * 2))
crank = join("obj_bike_crank", cr, origin=BB)

# ------------------------------------------------------------------ chain (static strip, link texture)
def belt(c1, r1, c2, r2, n=180):
    # chain around big ring (c1) and 17t cog (c2) in XZ plane; open strip path
    d = (c2 - c1); L = d.length; u = d.normalized()
    phi = math.asin((r1 - r2) / L)
    perp = Vector((-u.z, 0, u.x))  # up
    pts = []
    base = math.atan2(u.z, u.x)
    # around ring front from top tangent to bottom tangent
    a0 = base + math.pi / 2 + phi
    a1 = base + 3 * math.pi / 2 - phi
    for i in range(40):
        a = a0 + (a1 - a0) * i / 39
        pts.append(c1 + Vector((r1 * math.cos(a), 0, r1 * math.sin(a))))
    b0 = base - math.pi / 2 - phi + 2 * math.pi
    b1 = base + math.pi / 2 + phi
    # around cog rear: from bottom tangent to top tangent
    bb0 = base + 3 * math.pi / 2 - phi; bb1 = base + 5 * math.pi / 2 + phi
    for i in range(20):
        a = bb0 + (bb1 - bb0) * i / 19 - math.pi
        pts.append(c2 + Vector((r2 * math.cos(a + math.pi), 0, r2 * math.sin(a + math.pi))))
    return pts

r_ring = 50 * 0.0127 / (2 * math.pi)
r_cog = 17 * 0.0127 / (2 * math.pi)
cog_y = -0.020 - (10 - 5) * 0.0039
pts = belt(Vector((BB.x, 0, BB.z)), r_ring, Vector((REAR.x, 0, REAR.z)), r_cog)
pts = [p + Vector((0, (CHY + cog_y) / 2, 0)) for p in pts]
ch = sweep("obj_bike_chain", pts, None, 4, M["chain"], closed=True, uv_scale=0.1016, prof=[(0.0045, 0.0036)] * len(pts))
# remap uv: u along chain (8 links per tile), v across the strip height
me = ch.data
ch.name = "obj_bike_chain"

# derailleurs (simplified)
rd = []
rdp = REAR + Vector((-0.005, -0.05, -0.065))
rd.append(box("rd_body", (0.03, 0.018, 0.05), REAR + Vector((0.0, -0.065, -0.03)), M["alu_black"], 0.004, (0.3, 0, 0)))
rd.append(box("rd_cage", (0.035, 0.004, 0.075), rdp + Vector((0.01, 0, -0.02)), M["alu_black"], 0.002, (0, 0.25, 0)))
for z in (0.0, -0.055):
    rd.append(lathe("jockey", [(0.0001, -0.003), (0.019, -0.003), (0.02, 0), (0.019, 0.003), (0.0001, 0.003)], 22, M["plastic"], "Y", rdp + Vector((0.012 + z * -0.25, -0.004, z))))
fd = SEAT_CL.lerp(BB, 0.78)
rd.append(box("fd_cage", (0.06, 0.012, 0.022), BB + ST_DIR * 0.14 + Vector((0.02, CHY - 0.006, 0)), M["alu_black"], 0.002))
der = join("obj_bike_derailleurs", rd)

# brakes (dual-pivot rim calipers, simplified)
bk = []
for c, top in ((FRONT, HT_BOT + AX_DIR * 0.03), (REAR, SEAT_CL.lerp(REAR, 0.47))):
    zc = c.z + R_WHEEL + 0.018
    xc = c.x if c is FRONT else top.x
    for s in (-1, 1):
        bk.append(sweep("arm", [Vector((xc, 0, zc + 0.012)), Vector((xc, s * 0.03, zc)), Vector((xc, s * 0.026, c.z + 0.30))], None, 8, M["alu_black"], prof=[(0.006, 0.004)] * 3))
        bk.append(box("pad", (0.04, 0.006, 0.012), Vector((xc, s * 0.017, c.z + 0.293)), M["rubber"], 0.001))
brakes = join("obj_bike_brakes", bk)

# bottle cage + bottle on the down tube
dt_dir = (HT_BOT - BB).normalized()
nrm = Vector((-dt_dir.z, 0, dt_dir.x))
if nrm.z < 0:
    nrm = -nrm
BC = BB + dt_dir * 0.28 + nrm * (0.023 + 0.006 + 0.037)
rot = Vector((0, 0, 1)).rotation_difference(dt_dir).to_matrix().to_4x4()
bot = lathe("bottle", [(0.0001, -0.11), (0.033, -0.11), (0.037, -0.104), (0.037, -0.03), (0.034, -0.01), (0.034, 0.01), (0.037, 0.03), (0.037, 0.07), (0.033, 0.085), (0.02, 0.095), (0.016, 0.11), (0.0145, 0.125), (0.006, 0.135), (0.0001, 0.137)], 28, M["bottle"], "Z")
bot.data.materials.append(M["plastic"])
for f in bot.data.polygons:
    if f.center.z > 0.093:
        f.material_index = 1
bot.matrix_world = Matrix.Translation(BC) @ rot
bot.name = "obj_bike_bottle"
cg = []
for h in (-0.06, 0.04):
    pts = []
    for k in range(17):
        a = math.radians(-120 + 240 * k / 16)
        pts.append(Vector((0.0385 * math.cos(a + math.pi / 2 + math.pi), 0.0385 * math.sin(a + math.pi / 2 + math.pi), h)))
    cg.append(sweep("cagering", pts, 0.0025, 6, M["cage"]))
for s in (-1, 1):
    cg.append(sweep("cagerail", [Vector((-0.0385 + 0.004, s * 0.008, -0.105)), Vector((-0.04, s * 0.012, -0.06)), Vector((-0.04, s * 0.012, 0.04)), Vector((-0.036, s * 0.008, 0.075))], 0.0025, 6, M["cage"]))
cage = join("obj_bike_cage", cg)
# cage local -X points to the tube; align
cage.matrix_world = Matrix.Translation(BC) @ rot @ Matrix.Rotation(0, 4, "Z")
# make local -X face the down tube: find rotation about bottle axis
xw = (rot.to_3x3() @ Vector((-1, 0, 0)))
want = -nrm
ang_z = math.atan2(xw.cross(want).dot(dt_dir), xw.dot(want))
cage.matrix_world = Matrix.Translation(BC) @ rot @ Matrix.Rotation(ang_z, 4, "Z")

# ------------------------------------------------------------------ trainer
tr = []
TR_R = 0.016
FOOT_Z = 0.012 + TR_R
CUP_Y = 0.088
for s in (-1, 1):
    cup = lathe("cup%d" % s, [(0.0001, 0), (0.008, 0), (0.014, 0.006), (0.015, 0.030), (0.0001, 0.030)], 20, M["alu"], "Y")
    if s < 0:
        cup.scale.y = -1
    cup.location = REAR + Vector((0, s * CUP_Y, 0))
    bpy.context.view_layer.objects.active = cup
    tr.append(cup)
    tr.append(tube("knob%d" % s, REAR + Vector((0, s * (CUP_Y + 0.03), 0)), REAR + Vector((0, s * (CUP_Y + 0.07), 0)), 0.006, n=2, m=M["steel"]))
    top = REAR + Vector((0, s * (CUP_Y + 0.045), 0))
    tr.append(sweep("leg_f%d" % s, [top + Vector((0.02, 0, -0.02)), Vector((0.16, s * 0.24, 0.12)), Vector((0.26, s * 0.30, FOOT_Z))], TR_R, 12, M["powder"]))
    tr.append(sweep("leg_r%d" % s, [top + Vector((-0.02, 0, -0.02)), Vector((-0.20, s * 0.24, 0.12)), Vector((-0.30, s * 0.30, FOOT_Z))], TR_R, 12, M["powder"]))
    tr.append(box("sleeve%d" % s, (0.05, 0.05, 0.05), top + Vector((0, 0, -0.02)), M["powder"], 0.004))
    for fx in (0.26, -0.30):
        tr.append(box("foot", (0.07, 0.05, 0.012), Vector((fx, s * 0.30, 0.006)), M["rubber"], 0.003))
tr.append(sweep("rearbar", [Vector((-0.30, -0.30, FOOT_Z)), Vector((-0.30, 0.30, FOOT_Z))], TR_R, 12, M["powder"]))
# resistance roller tangent to the tyre, behind the contact patch
d = Vector((-0.6, 0, -0.8)).normalized()
ROLL_R = 0.016
RC = REAR + d * (R_WHEEL + ROLL_R)
tr.append(lathe("roller", [(0.004, -0.035), (ROLL_R, -0.035), (ROLL_R, 0.035), (0.004, 0.035)], 24, M["alu"], "Y", RC))
tr.append(lathe("flywheel", [(0.006, 0.04), (0.07, 0.04), (0.074, 0.046), (0.074, 0.070), (0.07, 0.076), (0.006, 0.076)], 40, M["powder"], "Y", RC))
fins = [(0.006, -0.04)]
for k in range(6):
    y0 = -0.04 - k * 0.008
    fins += [(0.055, y0), (0.055, y0 - 0.004), (0.045, y0 - 0.004), (0.045, y0 - 0.008)]
fins += [(0.045, -0.095), (0.006, -0.095)]
tr.append(lathe("unit", fins, 32, M["powder"], "Y", RC))
tr.append(sweep("unitarm", [Vector((-0.30, 0.0, FOOT_Z)), Vector((-0.27, 0.05, 0.05)), RC + Vector((-0.02, 0.05, -0.01))], 0.012, 10, M["powder"]))
tr.append(sweep("unitarm2", [Vector((-0.30, -0.10, FOOT_Z)), Vector((-0.27, -0.10, 0.05)), RC + Vector((-0.02, -0.10, -0.01))], 0.012, 10, M["powder"]))
trainer = join("obj_bike_trainer", tr)

# front riser block
riser = box("obj_bike_riser", (0.26, 0.17, LIFT), (FRONT.x, 0, LIFT / 2), M["riser"], 0.006)
for k in range(5):  # grip ribs (rounded, on top)
    rb = box("rib", (0.006, 0.12, 0.003), (FRONT.x - 0.08 + k * 0.04, 0, LIFT - 0.0015), M["riser"], 0.0012)
    riser = join("obj_bike_riser", [riser, rb])
# ribs top must not lift the tyre: tyre contact at FRONT.x, rib at k=2 is exactly there -> push ribs down into block slightly
# (rib tops sit 0.9 mm above block; tyre bottom sits on rib top) -> adjust: lower whole riser by rib height

# ------------------------------------------------------------------ towel draped over left bar top
tw_pts = []
TW_X, TW_Z = CLAMP.x - 0.004, CLAMP.z
rad = 0.0138 + 0.004
sv, tv = 36, 16
verts, uvs, faces = [], [], []
import random
random.seed(4)
for i in range(sv + 1):
    s = i / sv  # 0 = front hanging end, 1 = back hanging end
    if s < 0.35:
        q = s / 0.35
        x = TW_X + rad + 0.02 * (1 - q) ** 1.5 + 0.004
        z = TW_Z - 0.17 * (1 - q)
    elif s < 0.55:
        q = (s - 0.35) / 0.2
        a = math.pi * q
        x = TW_X + rad * math.cos(a); z = TW_Z + rad * math.sin(a) + 0.0
    else:
        q = (s - 0.55) / 0.45
        x = TW_X - rad - 0.05 * q ** 1.4
        z = TW_Z - 0.21 * q
    for j in range(tv + 1):
        tt = j / tv
        y = -0.035 - 0.15 * tt
        hang = (1 - min(1, abs(s - 0.45) / 0.1))
        wob = 0.008 * math.sin(tt * 9 + s * 4) * (1 - hang) + 0.003 * math.sin(tt * 23)
        xx = x + (wob if s < 0.35 else -wob)
        zz = z - 0.012 * math.sin(math.pi * tt) * (abs(s - 0.45) / 0.45)
        verts.append(Vector((xx, y + 0.01 * math.sin(s * 6) * (1 - hang), zz)))
        uvs.append((tt, s))
for i in range(sv):
    for j in range(tv):
        n = tv + 1
        faces.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j))
towel = obj_from("obj_bike_towel", verts, faces, uvs, M["towel"])
so = towel.modifiers.new("sol", "SOLIDIFY"); so.thickness = 0.004; so.offset = 1.0
bpy.context.view_layer.objects.active = towel
bpy.ops.object.modifier_apply(modifier="sol")

# ------------------------------------------------------------------ finish: smart UVs where missing, centre on floor
ALL = [o for o in SC.objects if o.type == "MESH"]
for o in ALL:
    if not o.data.uv_layers:
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(island_margin=0.02); bpy.ops.object.mode_set(mode="OBJECT")
for o in ALL:  # apply leftover modifiers (bevels)
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
from mathutils import Vector as V
pts = [o.matrix_world @ V(c) for o in ALL for c in o.bound_box]
cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2
cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
zmin = min(p.z for p in pts)
for o in ALL:
    o.matrix_world = Matrix.Translation((-cx, -cy, -zmin)) @ o.matrix_world
# apply rotation/scale but keep wheel/crank origins (location only stays)
for o in ALL:
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    if o.name in ("obj_bike_wheel_front", "obj_bike_wheel_rear", "obj_bike_crank"):
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    else:
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
dg = bpy.context.evaluated_depsgraph_get()
tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in ALL)
print("TRIS", tri)
for o in sorted(ALL, key=lambda o: o.name):
    print(" ", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), tuple(round(c, 4) for c in o.location))
print("REAR", REAR, "FRONT", FRONT, "shift", cx, cy, zmin)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "bike.blend"))
sys.path.insert(0, "/home/oz/project-oz/tools")
import preview
_orig = preview._setup_scene
def _patched(samples=24, res=(480, 270)):
    sc = _orig(samples, (480, 270))
    sc.view_settings.exposure = -2.2  # shared lights scale with bbox^2; a 1.7 m bike blows out
    return sc
preview._setup_scene = _patched
from preview import export_glb, render_previews, _setup_scene, _light
bpy.ops.file.pack_all()
export_glb(ALL, os.path.join(HERE, "bike.glb"))
if "--render" in sys.argv:
    render_previews(ALL, HERE, samples=24)
    # side-on preview
    s = SC
    s.render.resolution_x, s.render.resolution_y = 480, 270
    cam = bpy.data.objects.new("side", bpy.data.cameras.new("side")); s.collection.objects.link(cam)
    cam.location = (0, -4.2, 0.55); cam.rotation_euler = (math.radians(88), 0, 0); s.camera = cam
    bpy.ops.mesh.primitive_plane_add(size=8); fl = bpy.context.object; fl.data.materials.append(mat('pv_floor', (0.16, 0.12, 0.09), 0.6))
    s.view_settings.exposure = -1.0
    lt = _light("k", "AREA", (1.5, -2.5, 2.5), (0, 0, 0.5), 600, (1, 0.8, 0.6), 1.5)
    lt2 = _light("f", "AREA", (-2, -1, 1.5), (0, 0, 0.5), 300, (0.6, 0.7, 1), 2)
    s.render.filepath = os.path.join(HERE, "preview_side.png")
    bpy.ops.render.render(write_still=True)
