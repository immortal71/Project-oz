"""Rebuild the laptop from scratch: python build.py [--norender]
Lid pivot: obj_laptop_lid origin = hinge axis; rotation_euler.x = -110 deg is open, 0 is closed."""
import json, math, os, subprocess, sys
import bpy, bmesh
from mathutils import Vector, Matrix

D = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(D, "tex")
subprocess.run(["python3", os.path.join(D, "gen_textures.py")], check=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
MM = 0.001

# ------------------------------------------------------------ materials
def img(name, colorspace="sRGB"):
    i = bpy.data.images.load(os.path.join(T, name)); i.colorspace_settings.name = colorspace; return i

def mat(name, color=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, base_img=None, orm=None, emis_img=None, emis=0.0, aniso=0.0, coat=0.0, uvscale=None):
    m = bpy.data.materials.new("M_laptop_" + name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if aniso: p.inputs["Anisotropic"].default_value = aniso
    if coat: p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = 0.12
    if base_img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(base_img); nt.links.new(t.outputs[0], p.inputs["Base Color"])
    if orm:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(orm, "Non-Color"); s = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(t.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], p.inputs["Roughness"]); nt.links.new(s.outputs[2], p.inputs["Metallic"])
    if emis_img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(emis_img); nt.links.new(t.outputs[0], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = emis
    return m

ALU = (0.80, 0.80, 0.81)
M = dict(
    base=mat("alu_base", ALU, orm="alu_base_orm.png", aniso=0.2),
    lid=mat("alu_lid", ALU, orm="alu_lid_orm.png", aniso=0.2),
    keys=mat("keycaps", rough=0.42, base_img="keys.png"),
    well=mat("keyboard_well", (0.03, 0.03, 0.032), 0.6),
    pad=mat("trackpad", (0.60, 0.61, 0.62), orm="sticker_orm.png"),
    grille=mat("speaker_grille", metal=1.0, rough=0.4, base_img="grille.png"),
    feet=mat("rubber_feet", (0.035, 0.035, 0.035), 0.85),
    hinge=mat("hinge", (0.22, 0.22, 0.23), 0.35, 1.0),
    bezel=mat("bezel_glass", (0.02, 0.02, 0.022), orm="screen_orm.png"),
    screen=mat("screen", (0.01, 0.01, 0.01), orm="screen_orm.png", emis_img="screen.png", emis=1.3),
    cam=mat("webcam", (0.04, 0.04, 0.07), 0.05),
    stick=mat("stickers", base_img="stickers.png", orm="sticker_orm.png", coat=0.35),
)

# ------------------------------------------------------------ helpers
def rr(w, h, r, seg=8):
    pts = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90*i/seg); pts.append((cx + r*math.cos(a), cy + r*math.sin(a)))
    return pts

def new_obj(name, bm, material, parent=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    me.materials.append(material)
    if parent: o.parent = parent
    return o

def prism(pts, z0, z1, cx=0, cy=0):
    bm = bmesh.new(); vs = [bm.verts.new((cx + x, cy + y, z0)) for x, y in pts]
    f = bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in r["geom"]:
        if isinstance(v, bmesh.types.BMVert): v.co.z = z1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm

def planar_uv(o, scale=None):
    me = o.data; uv = me.uv_layers.new(name="UVMap")
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    x0, y0 = min(xs), min(ys); w, h = max(xs) - x0, max(ys) - y0
    for l in me.loops:
        c = me.vertices[l.vertex_index].co
        uv.data[l.index].uv = ((c.x - x0) / scale, (c.y - y0) / scale) if scale else ((c.x - x0) / w, (c.y - y0) / h)

def bevel(o, width, seg, angle=50):
    m = o.modifiers.new("bevel", "BEVEL"); m.width = width; m.segments = seg; m.limit_method = "ANGLE"; m.angle_limit = math.radians(angle)
    m.harden_normals = False
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier="bevel"); o.select_set(False)

def smooth(o, ang=35):
    for p in o.data.polygons: p.use_smooth = True
    try:
        bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_auto_smooth(angle=math.radians(ang)); o.select_set(False)
    except Exception:
        pass

# ------------------------------------------------------------ base
BW, BD, BZ0, BZ1 = 310*MM, 220*MM, 0.8*MM, 10.3*MM
base = new_obj("obj_laptop_base", prism(rr(BW, BD, 8*MM), BZ0, BZ1), M["base"])
bevel(base, 1.4*MM, 3); planar_uv(base); smooth(base)

K = json.load(open(os.path.join(T, "keys.json"))); KW, KH = K["W"]*MM, K["H"]*MM
kcy = 0.094 - KH/2
well = new_obj("obj_laptop_keyboard_well", prism(rr(KW + 3*MM, KH + 3*MM, 2*MM, 4), BZ1 - 0.2*MM, BZ1 + 0.05*MM, 0, kcy), M["well"])
well.parent = base
bm = bmesh.new()
for k in K["keys"]:
    w, h = k["w"]*MM, k["h"]*MM; cx = (k["x"] + k["w"]/2)*MM - KW/2; cy = kcy + KH/2 - (k["y"] + k["h"]/2)*MM
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((cx, cy, BZ1 + 0.35*MM)) @ Matrix.Diagonal((w, h, 0.6*MM, 1)))
    edges = list({e for v in r["verts"] for e in v.link_edges})
    bmesh.ops.bevel(bm, geom=edges + r["verts"], offset=0.45*MM, segments=2, profile=0.5, affect="EDGES")
keys = new_obj("obj_laptop_keyboard", bm, M["keys"], base)
uv = keys.data.uv_layers.new(name="UVMap")
for l in keys.data.loops:
    c = keys.data.vertices[l.vertex_index].co
    uv.data[l.index].uv = ((c.x + KW/2)/KW, (c.y - (kcy - KH/2))/KH)
smooth(keys, 40)

pad = new_obj("obj_laptop_trackpad", prism(rr(115*MM, 72*MM, 4*MM, 5), BZ1 - 0.1*MM, BZ1 + 0.06*MM, 0, -0.061), M["pad"])
planar_uv(pad); pad.parent = base
gx = KW/2 + (BW/2 - KW/2)/2 + 0.3*MM
for s, n in ((-1, "L"), (1, "R")):
    g = new_obj(f"obj_laptop_speaker_{n}", prism(rr(8*MM, KH - 6*MM, 2*MM, 3), BZ1 - 0.1*MM, BZ1 + 0.03*MM, s*gx, kcy), M["grille"])
    planar_uv(g, scale=0.032); g.parent = base
bm = bmesh.new()
for fx in (-0.128, 0.128):
    for fy in (-0.088, 0.088):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=4.5*MM, radius2=4.0*MM, depth=1.2*MM, matrix=Matrix.Translation((fx, fy, 0.6*MM)))
feet = new_obj("obj_laptop_feet", bm, M["feet"], base); smooth(feet, 50)

HY, HZ = 0.1075, BZ1 + 0.3*MM
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=3.2*MM, radius2=3.2*MM, depth=0.262,
                                        matrix=Matrix.Translation((0, HY, HZ)) @ Matrix.Rotation(math.radians(90), 4, "Y"))
hinge = new_obj("obj_laptop_hinge", bm, M["hinge"], base); smooth(hinge, 50)

# ------------------------------------------------------------ lid (built closed, in hinge-local coordinates)
lid_empty_loc = Vector((0, HY, HZ))
LW, LD = 310*MM, 214*MM; LY0, LY1 = -0.2175, -0.0035; LYC = (LY0 + LY1)/2; LZ0, LZ1 = 0.5*MM, 5.5*MM
lid = new_obj("obj_laptop_lid", prism(rr(LW, LD, 8*MM), LZ0, LZ1, 0, LYC), M["lid"])
bevel(lid, 1.0*MM, 3); planar_uv(lid); smooth(lid)
lid.location = lid_empty_loc
bez = new_obj("obj_laptop_bezel", prism(rr(LW - 3*MM, LD - 3*MM, 7*MM), 0.3*MM, LZ0 + 0.05*MM, 0, LYC), M["bezel"], lid)
planar_uv(bez)
# screen quad facing -Z
SW, SH = 298*MM, 186*MM; STOP = LY0 + 9*MM; SBOT = STOP + SH
bm = bmesh.new(); z = 0.28*MM
vs = [bm.verts.new(p) for p in ((-SW/2, STOP, z), (SW/2, STOP, z), (SW/2, SBOT, z), (-SW/2, SBOT, z))]
bm.faces.new(vs)
scr = new_obj("obj_laptop_screen", bm, M["screen"], lid)
if scr.data.polygons[0].normal.z > 0: scr.data.flip_normals()
uv = scr.data.uv_layers.new(name="UVMap")
for l in scr.data.loops:
    c = scr.data.vertices[l.vertex_index].co
    uv.data[l.index].uv = ((c.x + SW/2)/SW, (SBOT - c.y)/SH)
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=16, radius=1.1*MM, matrix=Matrix.Translation((0, LY0 + 5*MM, 0.27*MM)))
camo = new_obj("obj_laptop_webcam", bm, M["cam"], lid)
if camo.data.polygons[0].normal.z > 0: camo.data.flip_normals()

# ------------------------------------------------------------ stickers on lid back (+Z when closed)
S = json.load(open(os.path.join(T, "stickers.json")))
# (name, a mm right, b mm up as seen from behind, rot deg, layer)
PLACE = [("openoncology", -82, 54, 4, 0), ("cornucopia", -100, -12, -8, 0), ("python", -76, -46, 11, 1), ("pymc", 78, 66, -6, 0),
         ("multiqc", 96, 14, 7, 0), ("cbioportal", 66, -42, -3, 0), ("himalaya", 98, -58, 12, 1), ("gitforce", -2, -82, -5, 0)]
for name, a0, b0, rot, layer in PLACE:
    m = S[name]; px, py, pw, ph = m["px"]; wmm, hmm = m["wmm"], m["hmm"]
    def uvf(a, b): return ((px + (a/wmm + 0.5)*pw)/2048, 1 - (py + (0.5 - b/hmm)*ph)/2048)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    if name == "gitforce":  # grid so the bottom-left corner can peel
        nx, ny, r = 22, 8, 4.0; pts = {}
        for j in range(ny + 1):
            for i in range(nx + 1):
                a = -wmm/2 + 1.8 + (wmm - 3.6)*i/nx; b = -hmm/2 + 1.8 + (hmm - 3.6)*j/ny
                hw, hh = wmm/2 - 1.8, hmm/2 - 1.8
                qx, qy = abs(a) - (hw - r), abs(b) - (hh - r)
                if qx > 0 and qy > 0 and math.hypot(qx, qy) > r:
                    s_ = r/math.hypot(qx, qy); a = math.copysign(hw - r + qx*s_, a); b = math.copysign(hh - r + qy*s_, b)
                d = ((-a) + (-b))/math.sqrt(2) - ((hw + hh)/math.sqrt(2) - 10)
                lift = 0.05*d*d if d > 0 else 0.0
                pts[i, j] = (a, b, lift)
        grid = {}
        for (i, j), (a, b, lift) in pts.items(): grid[i, j] = bm.verts.new((a, b, lift))
        faces = []
        for j in range(ny):
            for i in range(nx):
                faces.append(bm.faces.new((grid[i, j], grid[i+1, j], grid[i+1, j+1], grid[i, j+1])))
        coords = {v: (v.co.x, v.co.y) for v in bm.verts}
    else:
        poly = m["poly"]; vs = [bm.verts.new((a, b, 0)) for a, b in poly]; faces = [bm.faces.new(vs)]
        coords = {v: (v.co.x, v.co.y) for v in bm.verts}
    for f in faces:
        for l in f.loops: l[uvl].uv = uvf(*coords[l.vert])
    r_ = bmesh.ops.extrude_face_region(bm, geom=faces)
    for v in r_["geom"]:
        if isinstance(v, bmesh.types.BMVert): v.co.z += 0.2
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # mm sticker space -> lid closed space: x' = -(a), y' = LYC - b (seen from behind, lid top = -y')
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for v in bm.verts:
        a, b, zz = v.co
        ar, br = a*ca - b*sa + a0, a*sa + b*ca + b0
        v.co = (-ar*MM, LYC - br*MM, LZ1 + 0.02*MM + layer*0.22*MM + zz*MM)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = new_obj(f"obj_laptop_sticker_{name}", bm, M["stick"], lid)
    for p in o.data.polygons: p.use_smooth = name == "gitforce"

lid.rotation_euler.x = math.radians(-110)
ALL = [o for o in sc.objects]
tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in ALL if o.type == "MESH")
print("TRIANGLES", tri)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "laptop.blend"))
sys.path.insert(0, "/home/oz/project-oz/tools")
import preview
# web export: same settings as preview.export_glb, but textures written as WebP (q90) to stay <= 3 MB
bpy.ops.object.select_all(action="DESELECT")
for o in ALL: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(D, "laptop.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_image_format="WEBP", export_image_quality=90)
if "--norender" in sys.argv: sys.exit(0)
_orig = preview._setup_scene
preview._setup_scene = lambda samples=48, res=None: _orig(samples, (480, 270))
if "--lidonly" not in sys.argv:
    preview.render_previews(ALL, D, samples=24)
# lid-back reveal shot
s = _orig(32, (640, 360))
bpy.ops.mesh.primitive_plane_add(size=3, location=(0, 0, 0)); fl = bpy.context.object
fm = bpy.data.materials.new("PV_floor2"); fm.use_nodes = True; fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.12, 0.09, 1); fl.data.materials.append(fm)
tgt = Vector((0, 0.15, 0.11))
def L(name, loc, e, col, size):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = e; ld.color = col; ld.size = size
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (tgt - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
L("k", (0.45, 0.75, 0.5), 25, (1.0, 0.8, 0.6), 0.3); L("f", (-0.5, 0.6, 0.3), 12, (0.6, 0.7, 1.0), 0.6)
cd = bpy.data.cameras.new("c"); cd.lens = 42; cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); s.camera = cam
cam.location = (0.1, 0.56, 0.15); cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
s.render.filepath = os.path.join(D, "preview_lid_back.png"); bpy.ops.render.render(write_still=True)
