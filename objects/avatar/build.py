"""Avatar build, pass 2.
MakeHuman CC0 hm08 base + targets, photo-fitted face (work/fit.py -> work/P_fit.npy, work/cams.json),
MPFB2 game_engine rig/weights, photo-projected face albedo, curly hair ribbons, layered hoodie, joggers, slides.
Run:  python build.py [--norender] [--rebake] [--shots=a,b]
Prereq (once): work/render_base.py, work/lm.py (mpenv), work/fit.py (mpenv)  - see NOTES.md
"""
import bpy, bmesh, json, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, OUT)
import common as C
import textures as TX

WORK = os.path.join(OUT, "work"); TEX = os.path.join(OUT, "tex"); os.makedirs(TEX, exist_ok=True)
REBAKE = "--rebake" in sys.argv
random.seed(7); rng = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

D = C.load_base()
P = np.load(os.path.join(WORK, "P_fit.npy")) if os.path.exists(os.path.join(WORK, "P_fit.npy")) else D["P"]
VT, F, FG, groups, body_idx = D["VT"], D["F"], D["FG"], D["groups"], D["body_idx"]
anchor = np.load(os.path.join(WORK, "anchor.npy"))


def gcenter(g):
    return Vector(P[sorted(groups[g])].mean(0))


def link(o):
    scn.collection.objects.link(o); return o


# ------------------------------------------------------------------ body mesh
remap = {o: n for n, o in enumerate(body_idx)}
bfaces = [f for f, g in zip(F, FG) if g == "body"]
mesh = bpy.data.meshes.new("avatar_body")
mesh.from_pydata([tuple(P[i]) for i in body_idx], [], [[remap[i] for i, _ in f] for f in bfaces])
uvl = mesh.uv_layers.new(name="UVMap"); k = 0
for f in bfaces:
    for _, t in f:
        uvl.data[k].uv = VT[t]; k += 1
for p in mesh.polygons: p.use_smooth = True
body = link(bpy.data.objects.new("obj_avatar_body", mesh))
BP = P[body_idx]

# ------------------------------------------------------------------ armature
rig = json.load(open(f"{C.MP}/rigs/standard/rig.game_engine.json"))
arm = bpy.data.armatures.new("avatar_rig")
ao = link(bpy.data.objects.new("obj_avatar_rig", arm))
bpy.context.view_layer.objects.active = ao
bpy.ops.object.mode_set(mode="EDIT")


def jpos(d):
    if d["strategy"] == "CUBE" and d.get("cube_name") in groups:
        return gcenter(d["cube_name"])
    return Vector((0, 0, 0.02))


for bn, d in rig.items():
    eb = arm.edit_bones.new(bn); eb.head = jpos(d["head"]); eb.tail = jpos(d["tail"])
    if (eb.tail - eb.head).length < 1e-3: eb.tail = eb.head + Vector((0, 0, 0.05))
    eb.roll = d.get("roll", 0)
for bn, d in rig.items():
    if d.get("parent"):
        arm.edit_bones[bn].parent = arm.edit_bones[d["parent"]]
        arm.edit_bones[bn].use_connect = d.get("use_connect", False)
bpy.ops.object.mode_set(mode="OBJECT")
REST = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in arm.bones}

wts = json.load(open(f"{C.MP}/rigs/standard/weights.game_engine.json"))["weights"]
for bn, lst in wts.items():
    vg = body.vertex_groups.new(name=bn)
    for i, w in lst:
        if i in remap: vg.add([remap[i]], w, "REPLACE")
nb = len(body_idx); dom = [""] * nb; domw = np.zeros(nb)
for bn, lst in wts.items():
    for i, w in lst:
        if i in remap and w > domw[remap[i]]: domw[remap[i]] = w; dom[remap[i]] = bn


def bind(o):
    o.parent = ao
    m = o.modifiers.new("Armature", "ARMATURE"); m.object = ao


def transfer_weights(o, src=None):
    """Copy skin weights from the body by nearest-face interpolation (garments, hair, cards)."""
    src = src or body
    for vg in src.vertex_groups:
        if vg.name not in o.vertex_groups: o.vertex_groups.new(name=vg.name)
    m = o.modifiers.new("DT", "DATA_TRANSFER"); m.object = src
    m.use_vert_data = True; m.data_types_verts = {"VGROUP_WEIGHTS"}; m.vert_mapping = "POLYINTERP_NEAREST"
    m.layers_vgroup_select_src = "ALL"; m.layers_vgroup_select_dst = "NAME"
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier=m.name)
    bind(o)


def rigid_weight(o, bn):
    vg = o.vertex_groups.new(name=bn); vg.add(list(range(len(o.data.vertices))), 1.0, "REPLACE"); bind(o)


hipz = gcenter("joint-pelvis").z; neckz = gcenter("joint-neck").z
ankle_z = gcenter("joint-l-ankle").z
hc = gcenter("joint-head-2"); eyec = (gcenter("joint-l-eye") + gcenter("joint-r-eye")) / 2
mouth = gcenter("joint-mouth")
print("neckz", neckz, "hipz", hipz, "eyec", eyec, "head", hc)
for s in "lr":
    print(s, "hand", REST[f"hand_{s}"][0], "index01", REST[f"index_01_{s}"][0], "middle01", REST[f"middle_01_{s}"][0], "thumb01", REST[f"thumb_01_{s}"][0])


def bone_t(co, bn):
    h, t = REST[bn]; ax = t - h
    return (Vector(co) - h).dot(ax) / ax.length_squared


# ------------------------------------------------------------------ materials helpers
def img_node(nt, path, non_color=False):
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path, check_existing=True)
    if non_color: n.image.colorspace_settings.name = "Non-Color"
    return n


def pbr(name, albedo=None, normal=None, rough=0.5, rough_map=None, color=(0.5, 0.5, 0.5), alpha_from_albedo=False,
        sss=0.0, sheen=0.0, sheen_tint=(0.5, 0.5, 0.5), coat=0.0, metallic=0.0, nstrength=1.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metallic
    p.inputs["Specular IOR Level"].default_value = spec
    if albedo:
        t = img_node(nt, albedo); nt.links.new(t.outputs[0], p.inputs["Base Color"])
        if alpha_from_albedo:
            nt.links.new(t.outputs[1], p.inputs["Alpha"]); m.blend_method = "HASHED" if hasattr(m, "blend_method") else None
    else:
        p.inputs["Base Color"].default_value = (*color, 1)
    if rough_map:
        r = img_node(nt, rough_map, True); nt.links.new(r.outputs[0], p.inputs["Roughness"])
    if normal:
        t = img_node(nt, normal, True); nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs[0].default_value = nstrength
        nt.links.new(t.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], p.inputs["Normal"])
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (1.0, 0.38, 0.2); p.inputs["Subsurface Scale"].default_value = 0.008
    if sheen:
        p.inputs["Sheen Weight"].default_value = sheen; p.inputs["Sheen Tint"].default_value = (*sheen_tint, 1)
        p.inputs["Sheen Roughness"].default_value = 0.5
    if coat:
        p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = 0.03
    return m


def bake(obj, mat_builder, out_path, size, kind="EMIT", samples=1, margin=8):
    """Bake a procedural material (built by mat_builder(nt, out_socket_link)) into an image on obj's active UV."""
    if os.path.exists(out_path) and not REBAKE:
        return out_path
    img = bpy.data.images.new(os.path.basename(out_path), size, size, alpha=True, float_buffer=False)
    if kind == "NORMAL": img.colorspace_settings.name = "Non-Color"
    m = bpy.data.materials.new("BAKE_" + os.path.basename(out_path)); m.use_nodes = True
    mat_builder(m.node_tree)
    tn = m.node_tree.nodes.new("ShaderNodeTexImage"); tn.image = img
    m.node_tree.nodes.active = tn
    old = list(obj.data.materials); obj.data.materials.clear(); obj.data.materials.append(m)
    scn.render.engine = "CYCLES"; scn.cycles.samples = samples; scn.cycles.device = "CPU"
    scn.render.threads_mode = "FIXED"; scn.render.threads = 2
    for o in scn.objects: o.select_set(False)
    obj.select_set(True); bpy.context.view_layer.objects.active = obj
    scn.render.bake.margin = margin
    if kind == "NORMAL":
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT")
    else:
        bpy.ops.object.bake(type="EMIT")
    img.filepath_raw = out_path; img.file_format = "PNG"; img.save()
    obj.data.materials.clear()
    for mm in old: obj.data.materials.append(mm)
    print("baked", out_path)
    return out_path


def coord_noise(nt, scale, detail=6, coord="Object", stretch=None):
    tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
    src = tc.outputs[coord]
    if stretch:
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
        nt.links.new(src, mp.inputs[0]); src = mp.outputs[0]
    nt.links.new(src, n.inputs["Vector"])
    return n


def bump_normal_builder(height_fn, strength=1.0, dist=0.002):
    def b(nt):
        p = nt.nodes["Principled BSDF"]
        h = height_fn(nt)
        bn = nt.nodes.new("ShaderNodeBump"); bn.inputs["Strength"].default_value = strength; bn.inputs["Distance"].default_value = dist
        nt.links.new(h, bn.inputs["Height"]); nt.links.new(bn.outputs[0], p.inputs["Normal"])
    return b


def emit_builder(color_fn):
    def b(nt):
        out = nt.nodes["Material Output"]; e = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(color_fn(nt), e.inputs[0]); nt.links.new(e.outputs[0], out.inputs[0])
    return b


# ------------------------------------------------------------------ split head from body (seam under the hoodie collar)
SPLIT_Z = neckz + 0.005
bm = bmesh.new(); bm.from_mesh(body.data)
headfaces = [f for f in bm.faces if min(v.co.z for v in f.verts) > SPLIT_Z - 0.0001 and all(v.co.z > SPLIT_Z for v in f.verts)]
head_me = body.data.copy(); head = link(bpy.data.objects.new("obj_avatar_head", head_me))
for vg in body.vertex_groups:
    head.vertex_groups.new(name=vg.name)
hb = bmesh.new(); hb.from_mesh(head_me)
hb.faces.ensure_lookup_table()
hidx = {f.index for f in headfaces}
bmesh.ops.delete(hb, geom=[f for f in hb.faces if f.index not in hidx], context="FACES")
bmesh.ops.delete(hb, geom=[v for v in hb.verts if not v.link_faces], context="VERTS")
hb.to_mesh(head_me); hb.free()
bmesh.ops.delete(bm, geom=headfaces, context="FACES_ONLY")
bm.to_mesh(body.data); bm.free()
# head vertex groups (copy by nearest identical position)
kd = KDTree(len(BP))
for i, p in enumerate(BP): kd.insert(p, i)
kd.balance()
hvmap = []
for v in head.data.vertices:
    _, i, _ = kd.find(v.co); hvmap.append(i)
inv = {}
for bn, lst in wts.items():
    for i, w in lst:
        if i in remap: inv.setdefault(remap[i], []).append((bn, w))
for vi, bi in enumerate(hvmap):
    for bn, w in inv.get(bi, []):
        head.vertex_groups[bn].add([vi], w, "REPLACE")

# head UVs: fresh unwrap (MakeHuman atlas spreads the head thinly)
bpy.context.view_layer.objects.active = head
for o in scn.objects: o.select_set(False)
head.select_set(True)
hm = head.data
huv = hm.uv_layers.new(name="HeadUV"); hm.uv_layers.active = huv
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=0.004, area_weight=1.0)
bpy.ops.object.mode_set(mode="OBJECT")
hm.uv_layers.remove(hm.uv_layers["UVMap"]); hm.uv_layers["HeadUV"].name = "UVMap"

# ------------------------------------------------------------------ hairline (shared by albedo + hair)
def hair_rel(c):
    """signed distance-like value: >0 inside the hair region (metres, approx)."""
    x, y, z = c; rel_z = z - eyec.z
    if y < hc.y - 0.035:
        return rel_z - (0.052 + 0.012 * min(abs(x) / 0.05, 1))
    if abs(x) > 0.055 and y < hc.y + 0.035:
        return rel_z - (0.012 if y > eyec.y + 0.045 else 0.035)
    return rel_z - (-0.055 + 0.25 * max(0, abs(x) - 0.03))


def ear_like(c, n):
    x, y, z = c
    return abs(x) > 0.068 and -0.05 < z - eyec.z < 0.035 and abs(n[0]) < 0.6


sc_attr = head.data.color_attributes.new("scalp", "FLOAT_COLOR", "POINT")
for v in head.data.vertices:
    s_ = 0.0 if ear_like(v.co, v.normal) else float(np.clip((hair_rel(v.co) + 0.002) / 0.008, 0, 1))
    sc_attr.data[v.index].color = (s_, s_, s_, 1)

# ------------------------------------------------------------------ photo projection onto the head (albedo)
cams = json.load(open(os.path.join(WORK, "cams.json")))
TX.prepare_photos(cams, TEX)  # de-lit, masked photos -> tex/photo_0.png, photo_1.png, skin_ref.json
skin_ref = json.load(open(os.path.join(TEX, "skin_ref.json")))
SKIN = tuple(skin_ref["skin_lin"])
hm = head.data
for ci, cm in enumerate(cams):
    Kc = np.array(cm["K"]); Rc = np.array(cm["R"]); tc = np.array(cm["t"])
    camc = -Rc.T @ tc  # camera centre in model space
    pl = hm.uv_layers.new(name=f"proj{ci}")
    co = np.array([v.co for v in hm.vertices])
    Xc = co @ Rc.T + tc
    uvp = np.stack([(Kc[0, 0] * Xc[:, 0] / Xc[:, 2] + Kc[0, 2]) / cm["w"], 1 - (Kc[1, 1] * Xc[:, 1] / Xc[:, 2] + Kc[1, 2]) / cm["h"]], 1)
    nrm = np.array([v.normal for v in hm.vertices]); vd = camc - co; vd /= np.linalg.norm(vd, axis=1)[:, None]
    facing = np.clip((nrm * vd).sum(1), 0, 1)
    facing = np.clip((facing - (0.3 if ci == 0 else 0.5)) / 0.5, 0, 1) ** 1.5 * (1.0 if ci == 0 else 0.55)
    attr = hm.color_attributes.new(f"face{ci}", "FLOAT_COLOR", "POINT")
    for i, f_ in enumerate(facing): attr.data[i].color = (f_, f_, f_, 1)
    for l in hm.loops: pl.data[l.index].uv = uvp[l.vertex_index]
hm.uv_layers.active = hm.uv_layers["UVMap"]
for u in hm.uv_layers: u.active_render = (u.name == "UVMap")


def head_albedo(nt):
    acc = None; wsum = None
    outs = []
    for ci in range(len(cams)):
        uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = f"proj{ci}"
        t = img_node(nt, os.path.join(TEX, f"photo_{ci}.png")); t.extension = "CLIP"
        nt.links.new(uvn.outputs[0], t.inputs[0])
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = f"face{ci}"
        w = nt.nodes.new("ShaderNodeMath"); w.operation = "MULTIPLY"
        nt.links.new(at.outputs["Fac"], w.inputs[0]); nt.links.new(t.outputs["Alpha"], w.inputs[1])
        outs.append((t.outputs["Color"], w.outputs[0]))
    # weighted blend: c = (c0 w0 + c1 w1 + skin*eps) / (w0 + w1 + eps)
    (c0, w0), (c1, w1) = outs
    def mul(a, b):
        m = nt.nodes.new("ShaderNodeVectorMath"); m.operation = "SCALE"; nt.links.new(a, m.inputs[0]); nt.links.new(b, m.inputs["Scale"]); return m.outputs[0]
    def add(a, b, vec=True):
        m = nt.nodes.new("ShaderNodeVectorMath" if vec else "ShaderNodeMath"); m.operation = "ADD"
        nt.links.new(a, m.inputs[0]); nt.links.new(b, m.inputs[1]); return m.outputs[0]
    sk = nt.nodes.new("ShaderNodeRGB"); sk.outputs[0].default_value = (*SKIN, 1)
    # subtle procedural variation in the fallback skin (scalp, ears, neck back)
    nz = coord_noise(nt, 60, 4); mixn = nt.nodes.new("ShaderNodeMix"); mixn.data_type = "RGBA"
    mixn.inputs[0].default_value = 0.12; nt.links.new(sk.outputs[0], mixn.inputs[6]); nt.links.new(nz.outputs["Color"], mixn.inputs[7])
    eps = nt.nodes.new("ShaderNodeValue"); eps.outputs[0].default_value = 0.08
    num = add(add(mul(c0, w0), mul(c1, w1)), mul(mixn.outputs[2], eps.outputs[0]))
    den = add(add(w0, w1, False), eps.outputs[0], False)
    dv = nt.nodes.new("ShaderNodeVectorMath"); dv.operation = "DIVIDE"; nt.links.new(num, dv.inputs[0])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    for i in range(3): nt.links.new(den, cmb.inputs[i])
    nt.links.new(cmb.outputs[0], dv.inputs[1])
    # scalp under the hair: dark hair colour with a soft natural hairline
    sa = nt.nodes.new("ShaderNodeAttribute"); sa.attribute_name = "scalp"
    hn_ = coord_noise(nt, 900, 3)
    hcol = nt.nodes.new("ShaderNodeMix"); hcol.data_type = "RGBA"; hcol.inputs[0].default_value = 0.35
    hcol.inputs[6].default_value = (0.012, 0.009, 0.007, 1); nt.links.new(hn_.outputs["Color"], hcol.inputs[7])
    hd = nt.nodes.new("ShaderNodeVectorMath"); hd.operation = "SCALE"; nt.links.new(hcol.outputs[2], hd.inputs[0]); hd.inputs["Scale"].default_value = 0.35
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(sa.outputs["Fac"], mx.inputs[0]); nt.links.new(dv.outputs[0], mx.inputs[6]); nt.links.new(hd.outputs[0], mx.inputs[7])
    return mx.outputs[2]


head_alb = bake(head, emit_builder(head_albedo), os.path.join(TEX, "head_albedo.png"), 2048, samples=4)
TX.postprocess_head(head_alb, SKIN)
pore = lambda nt: (lambda v: v.outputs["Distance"])(_vor(nt))


def _vor(nt):
    tc = nt.nodes.new("ShaderNodeTexCoord"); v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 2200; nt.links.new(tc.outputs["Object"], v.inputs["Vector"]); return v


def skin_height(nt):
    v = _vor(nt); n = coord_noise(nt, 300, 8)
    a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"
    nt.links.new(v.outputs["Distance"], a.inputs[0]); a.inputs[1].default_value = 0.7; nt.links.new(n.outputs[0], a.inputs[2])
    return a.outputs[0]


head_nrm = bake(head, bump_normal_builder(skin_height, 0.25, 0.0004), os.path.join(TEX, "head_normal.png"), 2048, kind="NORMAL")
TX.skin_rough(os.path.join(TEX, "head_rough.png"), head_alb)
M_head = pbr("M_avatar_head_skin", albedo=head_alb, normal=head_nrm, rough_map=os.path.join(TEX, "head_rough.png"), sss=0.12, nstrength=0.6, spec=0.38)
head.data.materials.append(M_head)

# body skin (hands, wrists, ankles): matching tone, nails from the MPFB CC0 nail mask
TX.body_albedo(os.path.join(TEX, "body_albedo.png"), SKIN, f"{C.MP}/textures/mpfb_fingernails.jpg", f"{C.MP}/textures/mpfb_toenails.jpg")
body_nrm = bake(body, bump_normal_builder(skin_height, 0.3, 0.0004), os.path.join(TEX, "body_normal.png"), 2048, kind="NORMAL")
M_skin = pbr("M_avatar_body_skin", albedo=os.path.join(TEX, "body_albedo.png"), normal=body_nrm, rough=0.55, sss=0.12, nstrength=0.7, spec=0.38)
body.data.materials.append(M_skin)
bind(body); bind(head)

# ------------------------------------------------------------------ eyes (MakeHuman CC0 high-poly eyes, wet cornea coat)
ev, evt, ef = C.fit_mhclo(C.MH + "/eyes/high-poly/high-poly.mhclo", P, D["s"])
M_eye = pbr("M_avatar_eye", albedo=C.MH + "/eyes/materials/brown_eye.png", rough=0.05, coat=1.0, spec=0.6)
_nt = M_eye.node_tree; _hsv = _nt.nodes.new("ShaderNodeHueSaturation"); _hsv.inputs["Value"].default_value = 0.55; _hsv.inputs["Saturation"].default_value = 0.8
_tx = [n for n in _nt.nodes if n.type == "TEX_IMAGE"][0]; _nt.links.new(_tx.outputs[0], _hsv.inputs["Color"]); _nt.links.new(_hsv.outputs[0], _nt.nodes["Principled BSDF"].inputs["Base Color"])
nh = len(ev) // 2
for side, sl in (("both", slice(0, len(ev))),):
    # drop the cornea shell (mapped to the blue swatch of the texture); wetness comes from the clear-coat on the eyeball
    ef = [f for f in ef if not all(evt[t][0] > 0.8 and evt[t][1] < 0.2 for _, t in f)]
    em = bpy.data.meshes.new("eyes"); em.from_pydata([tuple(p) for p in ev], [], [[i for i, _ in f] for f in ef])
    ul = em.uv_layers.new(name="UVMap"); k = 0
    for f in ef:
        for _, t in f: ul.data[k].uv = evt[t]; k += 1
    for p in em.polygons: p.use_smooth = True
    eyes = link(bpy.data.objects.new("obj_avatar_eyes", em)); em.materials.append(M_eye)
    rigid_weight(eyes, "head")


# ------------------------------------------------------------------ helpers for landmark-driven cards
def lmk(i):
    return Vector(P[anchor[i]])


head_bvh = BVHTree.FromObject(head, bpy.context.evaluated_depsgraph_get())


def surf(p, off):
    loc, n, _, _ = head_bvh.find_nearest(Vector(p))
    return loc + n * off, n


def ribbon_mesh(name, strips, mat, uv_strips=None):
    """strips: list of (points[N], widths[N], sidevec[N]) -> quad ribbons with UV u across, v along."""
    verts, faces, uvs = [], [], []
    for si, (pts, wds, sides) in enumerate(strips):
        u0, u1 = uv_strips[si] if uv_strips else (0, 1)
        base = len(verts); n = len(pts)
        for j in range(n):
            verts.append(tuple(pts[j] - sides[j] * wds[j] * 0.5)); verts.append(tuple(pts[j] + sides[j] * wds[j] * 0.5))
        for j in range(n - 1):
            a = base + 2 * j; faces.append((a, a + 1, a + 3, a + 2))
            v0, v1 = j / (n - 1), (j + 1) / (n - 1)
            uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    ul = me.uv_layers.new(name="UVMap")
    for fi, p in enumerate(me.polygons):
        for k_, li in enumerate(p.loop_indices): ul.data[li].uv = uvs[fi][k_]
    for p in me.polygons: p.use_smooth = True
    o = link(bpy.data.objects.new(name, me)); me.materials.append(mat)
    return o


# eyebrows: cards following mediapipe brow landmarks on the fitted mesh
TX.brow_texture(os.path.join(TEX, "brow.png")); TX.lash_texture(os.path.join(TEX, "lash.png"))
M_brow = pbr("M_avatar_brows", albedo=os.path.join(TEX, "brow.png"), alpha_from_albedo=True, rough=0.5)
M_lash = pbr("M_avatar_lashes", albedo=os.path.join(TEX, "lash.png"), alpha_from_albedo=True, rough=0.5)
BROWS = [([46, 53, 52, 65, 55], [70, 63, 105, 66, 107]), ([276, 283, 282, 295, 285], [300, 293, 334, 296, 336])]
strips = []
for lo, up in BROWS:
    pts, wds, sides = [], [], []
    for a, b in zip(lo, up):
        pa, pb_ = lmk(a), lmk(b); mid = (pa + pb_) / 2
        p_, n_ = surf(mid, 0.0012); pts.append(p_); wds.append((pb_ - pa).length * 1.35); sides.append((pb_ - pa).normalized())
    # densify along the brow
    P_ = []; W_ = []; S_ = []
    for j in range(len(pts) - 1):
        for t in np.linspace(0, 1, 4, endpoint=False):
            q = pts[j].lerp(pts[j + 1], t); q, _ = surf(q, 0.0012); P_.append(q); W_.append(wds[j] * (1 - t) + wds[j + 1] * t)
            S_.append(sides[j].lerp(sides[j + 1], t).normalized())
    P_.append(pts[-1]); W_.append(wds[-1] * 0.6); S_.append(sides[-1])
    strips.append((P_, W_, S_))
# order brow strip so v runs medial->lateral consistently
brows = ribbon_mesh("obj_avatar_brows", strips, M_brow)
transfer_weights(brows, head)

# eyelashes: upper lid cards curling out and up
UPPER = [[33, 246, 161, 160, 159, 158, 157, 173, 133], [263, 466, 388, 387, 386, 385, 384, 398, 362]]
LOWER = [[33, 7, 163, 144, 145, 153, 154, 155, 133], [263, 249, 390, 373, 374, 380, 381, 382, 362]]
lash_strips = []
for lid, ln, up in [(u, 0.0062, 1) for u in UPPER]:
    pts = [lmk(i) for i in lid]
    for j in range(len(pts) - 1):
        a, b = pts[j], pts[j + 1]
        tan = (b - a).normalized()
        segs = []
        for jj, q in enumerate((a, (a + b) / 2, b)):
            pass
    # build a fan: one card per lid, rows = along length (root -> tip)
    nrow = 4; P_ = []
    rows = []
    for r in range(nrow):
        t = r / (nrow - 1)
        row = []
        for j, q in enumerate(pts):
            prof = math.sin(math.pi * (j + 0.5) / len(pts)) ** 0.6
            outw = Vector((0, -1, 0)) * ln * t * prof + Vector((0, 0, up)) * ln * (t ** 1.6) * 0.8 * prof
            row.append(q + Vector((0, -0.0012, up * 0.0006)) + outw)
        rows.append(row)
    lash_strips.append(rows)
verts, faces, uvs = [], [], []
for rows in lash_strips:
    base = len(verts); nr, nc = len(rows), len(rows[0])
    for r in range(nr):
        for c_ in range(nc): verts.append(tuple(rows[r][c_]))
    for r in range(nr - 1):
        for c_ in range(nc - 1):
            a = base + r * nc + c_; faces.append((a, a + 1, a + nc + 1, a + nc))
            uvs.append([(c_ / (nc - 1), r / (nr - 1)), ((c_ + 1) / (nc - 1), r / (nr - 1)), ((c_ + 1) / (nc - 1), (r + 1) / (nr - 1)), (c_ / (nc - 1), (r + 1) / (nr - 1))])
lm_ = bpy.data.meshes.new("lashes"); lm_.from_pydata(verts, [], faces)
ul = lm_.uv_layers.new(name="UVMap")
for fi, p in enumerate(lm_.polygons):
    for k_, li in enumerate(p.loop_indices): ul.data[li].uv = uvs[fi][k_]
lashes = link(bpy.data.objects.new("obj_avatar_lashes", lm_)); lm_.materials.append(M_lash)
rigid_weight(lashes, "head")

# ------------------------------------------------------------------ hair: procedural curly clumps -> ribbon cards
exec(open(os.path.join(OUT, "hair.py")).read())

# ------------------------------------------------------------------ clothes
exec(open(os.path.join(OUT, "clothes.py")).read())

# ------------------------------------------------------------------ pose
exec(open(os.path.join(OUT, "pose.py")).read())

# ------------------------------------------------------------------ stats, save, export
objs = [o for o in scn.objects if o.type == "MESH"]
dg = bpy.context.evaluated_depsgraph_get(); tris = 0; per = {}
for o in objs:
    me = o.evaluated_get(dg).to_mesh(); n = sum(len(p.vertices) - 2 for p in me.polygons); per[o.name] = n; tris += n
print("TRIS", tris, per)
open(os.path.join(OUT, "stats.txt"), "w").write(f"tris {tris}\nbones {len(arm.bones)}\n" + "\n".join(f"{k} {v}" for k, v in per.items()) + "\n")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "avatar.blend"))
if "--noexport" not in sys.argv:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "avatar.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_rest_position_armature=False, export_animations=True, export_image_format="WEBP")
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "avatar_rest.glb"), export_format="GLB", use_selection=True,
                              export_yup=True, export_rest_position_armature=True, export_animations=False, export_image_format="WEBP")
if "--norender" not in sys.argv:
    exec(open(os.path.join(OUT, "render_shots.py")).read())
