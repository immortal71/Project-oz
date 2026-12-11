"""Whiteboard 1.2 x 0.9 m: aluminium frame, grey plastic corners, marker tray, 3 markers, eraser.
Run: python build.py [--render]"""
import bpy, bmesh, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/oz/project-oz/tools")

bpy.ops.wm.read_factory_settings(use_empty=True)
coll = bpy.context.scene.collection
OBJS = []

BW, BH = 1.2, 0.9          # outer size
FR_W, FR_D = 0.018, 0.016  # frame profile width/depth
Z0 = 0.0                   # origin at bottom-centre of board footprint (bottom of tray)
TRAY_H = 0.03
BOT = TRAY_H               # board bottom edge sits on top of tray zone

def mat(name, col, metal=0.0, rough=0.5, rough_noise=0.08, img=None, rough_img=None, clearcoat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Metallic"].default_value = metal
    if img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img)
        nt.links.new(t.outputs[0], p.inputs["Base Color"])
    else:
        p.inputs["Base Color"].default_value = (*col, 1)
    if rough_img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(rough_img)
        t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(t.outputs[0], p.inputs["Roughness"])
    else:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 40
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs[3].default_value = rough - rough_noise; mr.inputs[4].default_value = rough + rough_noise
        nt.links.new(n.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], p.inputs["Roughness"])
    if clearcoat:
        p.inputs["Coat Weight"].default_value = clearcoat
        p.inputs["Coat Roughness"].default_value = 0.08
    return m

def box(name, size, loc, m, bevel=0.0008, segs=2, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segs, affect="EDGES", profile=0.5)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    o.data.materials.append(m)
    for pl in me.polygons: pl.use_smooth = True
    OBJS.append(o); return o

def cyl(name, r, depth, loc, m, verts=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
    OBJS.append(o); return o

# ---------- materials
M_board = mat("M_whiteboard_surface", None, img=os.path.join(HERE, "board_written.png"),
              rough_img=os.path.join(HERE, "board_rough.png"), clearcoat=0.35)
M_alu = mat("M_whiteboard_frame", (0.78, 0.79, 0.80), metal=1.0, rough=0.32, rough_noise=0.08)
M_corner = mat("M_whiteboard_corner", (0.30, 0.31, 0.33), rough=0.55, rough_noise=0.1)
M_back = mat("M_whiteboard_back", (0.42, 0.40, 0.37), rough=0.8)
M_cap = {c: mat(f"M_whiteboard_marker_{c}", col, rough=0.35) for c, col in
         {"blue": (0.04, 0.10, 0.45), "red": (0.55, 0.04, 0.04), "black": (0.035, 0.035, 0.04)}.items()}
M_barrel = mat("M_whiteboard_marker_barrel", (0.82, 0.82, 0.80), rough=0.4)
M_felt = mat("M_whiteboard_eraser_felt", (0.10, 0.10, 0.11), rough=0.95)
M_erb = mat("M_whiteboard_eraser_body", (0.13, 0.30, 0.55), rough=0.5)

# ---------- board panel (single quad with UV) + backing
me = bpy.data.meshes.new("obj_whiteboard_surface")
iw, ih = BW - 2 * FR_W + 0.004, BH - 2 * FR_W + 0.004
zc = BOT + BH / 2
verts = [(-iw / 2, -0.004, zc - ih / 2), (iw / 2, -0.004, zc - ih / 2), (iw / 2, -0.004, zc + ih / 2), (-iw / 2, -0.004, zc + ih / 2)]
me.from_pydata(verts, [], [(0, 1, 2, 3)])
uv = me.uv_layers.new();
for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
surf = bpy.data.objects.new("obj_whiteboard_surface", me); coll.objects.link(surf)
me.materials.append(M_board); OBJS.append(surf)
box("obj_whiteboard_back", (iw, 0.008, ih), (0, 0.001, zc), M_back, bevel=0)

# ---------- aluminium frame (4 bars, slightly proud of the board)
fz = (0.0, -0.006, 0.0)
box("obj_whiteboard_frame_top", (BW - 0.04, FR_D, FR_W), (0, -0.002, BOT + BH - FR_W / 2), M_alu, bevel=0.002, segs=2)
box("obj_whiteboard_frame_bot", (BW - 0.04, FR_D, FR_W), (0, -0.002, BOT + FR_W / 2), M_alu, bevel=0.002, segs=2)
box("obj_whiteboard_frame_l", (FR_W, FR_D, BH - 0.04), (-BW / 2 + FR_W / 2, -0.002, zc), M_alu, bevel=0.002, segs=2)
box("obj_whiteboard_frame_r", (FR_W, FR_D, BH - 0.04), (BW / 2 - FR_W / 2, -0.002, zc), M_alu, bevel=0.002, segs=2)
# grey plastic corners (rounded caps)
for sx in (-1, 1):
    for top in (0, 1):
        z = BOT + (BH - 0.022 if top else 0.022)
        box(f"obj_whiteboard_corner_{'t' if top else 'b'}{'l' if sx < 0 else 'r'}", (0.046, 0.022, 0.046),
            (sx * (BW / 2 - 0.022), -0.002, z), M_corner, bevel=0.007, segs=3)

# ---------- marker tray: aluminium L profile along the bottom with end caps
TW = 0.60
box("obj_whiteboard_tray_floor", (TW, 0.06, 0.004), (0, -0.04, 0.002), M_alu, bevel=0.0012)
box("obj_whiteboard_tray_lip", (TW, 0.004, 0.016), (0, -0.069, 0.008), M_alu, bevel=0.0012)
box("obj_whiteboard_tray_wall", (TW, 0.004, BOT), (0, -0.011, BOT / 2), M_alu, bevel=0.0012)
for sx in (-1, 1):
    box(f"obj_whiteboard_tray_cap_{'l' if sx < 0 else 'r'}", (0.006, 0.062, 0.02), (sx * (TW / 2 + 0.003), -0.04, 0.01), M_corner, bevel=0.0015)

# ---------- markers (lying in tray, slightly rotated), 13.5 cm long, 18 mm dia
R = 0.009
for i, (c, x, rz) in enumerate([("blue", -0.20, 2), ("red", -0.11, -3), ("black", 0.04, 5)]):
    y = -0.04 + (i - 1) * 0.008
    ang = math.radians(rz)
    d = Vector((math.cos(ang), math.sin(ang), 0))
    z = 0.004 + R
    rot = (0, math.radians(90), ang)
    b = cyl(f"obj_whiteboard_marker_{c}_barrel", R, 0.095, Vector((x, y, z)) - d * 0.012, M_barrel, verts=12, rot=rot)
    cp = cyl(f"obj_whiteboard_marker_{c}_cap", R * 1.06, 0.05, Vector((x, y, z + 0.0005)) + d * 0.058, M_cap[c], verts=12, rot=rot)
    band = cyl(f"obj_whiteboard_marker_{c}_end", R * 0.98, 0.012, Vector((x, y, z)) - d * 0.065, M_cap[c], verts=12, rot=rot)
    # clip on cap
    box(f"obj_whiteboard_marker_{c}_clip", (0.035, 0.004, 0.003), Vector((x, y, z + R + 0.0015)) + d * 0.06, M_cap[c], bevel=0.0008, rot=(0, 0, ang))

# ---------- eraser: 14 x 5.5 x 3.5 cm, felt base, rotated
ex, ey = 0.19, -0.042
box("obj_whiteboard_eraser_felt", (0.14, 0.052, 0.008), (ex, ey, 0.004 + 0.004), M_felt, bevel=0.0015, rot=(0, 0, math.radians(-4)))
box("obj_whiteboard_eraser_body", (0.138, 0.05, 0.026), (ex, ey, 0.012 + 0.013), M_erb, bevel=0.006, segs=3, rot=(0, 0, math.radians(-4)))

# ---------- apply transforms, origin bottom centre
bpy.ops.object.select_all(action="DESELECT")
for o in OBJS: o.select_set(True)
bpy.context.view_layer.objects.active = OBJS[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in OBJS)
print("TRIS", tris)
for im in bpy.data.images: im.pack()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "whiteboard.blend"))
import preview
preview.export_glb(OBJS, os.path.join(HERE, "whiteboard.glb"))
if "--render" in sys.argv:
    bpy.context.scene.cycles.samples = 24
    _orig = preview._setup_scene
    def small(samples=24, res=(480, 270)):
        return _orig(24, (480, 270))
    preview._setup_scene = small
    preview.render_previews(OBJS, HERE, samples=24)
