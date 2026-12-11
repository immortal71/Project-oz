"""Telescope prop: white 102 mm refractor on alt-az mount + aluminium tripod.
Run: python build.py [--norender]
Objects: obj_telescope_mount (tripod+head, origin floor centre) and
obj_telescope_tube (origin = altitude pivot, tube axis = local +Y, parented to mount).
Web aims it by rotating obj_telescope_tube about local X (altitude) and the mount's Z.
"""
import sys, math, os
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/oz/project-oz/tools")
import preview

bpy.ops.wm.read_factory_settings(use_empty=True)
PIVOT = Vector((0, 0, 1.20))
ALT = math.radians(24)   # default aim (kept as object rotation so the web can change it)

# ---------------- materials ----------------
def mat(name, base, rough, metal=0.0, rough_noise=0.08, scale=60.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*base, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if rough_noise:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 6
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = max(0.02, rough - rough_noise)
        mr.inputs["To Max"].default_value = rough + rough_noise
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], p.inputs["Roughness"])
    return m

M = {}
M["paint"] = mat("M_telescope_paint", (0.80, 0.80, 0.78), 0.16, 0, 0.07, 40)
# scuffs: darken/roughen paint in sparse noise spots
nt = M["paint"].node_tree; p = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord")
sn = nt.nodes.new("ShaderNodeTexNoise"); sn.inputs["Scale"].default_value = 18; sn.inputs["Detail"].default_value = 10
nt.links.new(tc.outputs["Object"], sn.inputs["Vector"])
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.62; ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
ramp.color_ramp.elements[1].position = 0.70; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
nt.links.new(sn.outputs["Fac"], ramp.inputs["Fac"])
mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
mix.inputs["A"].default_value = (0.80, 0.80, 0.78, 1); mix.inputs["B"].default_value = (0.58, 0.57, 0.54, 1)
nt.links.new(ramp.outputs["Color"], mix.inputs["Factor"])
nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
M["anod"] = mat("M_telescope_anodised", (0.035, 0.035, 0.04), 0.38, 1.0, 0.1, 80)
M["plastic"] = mat("M_telescope_plastic", (0.03, 0.03, 0.033), 0.62, 0.0, 0.1, 50)
M["rubber"] = mat("M_telescope_rubber", (0.035, 0.035, 0.035), 0.85, 0.0, 0.08, 120)
M["alu"] = mat("M_telescope_alu", (0.78, 0.78, 0.80), 0.28, 1.0, 0.1, 30)
M["chrome"] = mat("M_telescope_chrome", (0.9, 0.9, 0.9), 0.1, 1.0, 0.04, 200)
M["glass"] = mat("M_telescope_lens", (0.80, 0.88, 0.84), 0.02, 0.0, 0)
g = M["glass"].node_tree.nodes["Principled BSDF"]
g.inputs["Transmission Weight"].default_value = 1.0
g.inputs["IOR"].default_value = 1.52
for k, v in (("Thin Film Thickness", 380.0), ("Thin Film IOR", 1.38)):
    if k in g.inputs: g.inputs[k].default_value = v
M["inner"] = mat("M_telescope_flock", (0.03, 0.03, 0.03), 0.95, 0.0, 0)

# ---------------- helpers ----------------
parts = {"tube": [], "mount": []}

def finish(o, m, grp, bevel=0.0008):
    o.data.materials.append(M[m])
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 1
        b.limit_method = "ANGLE"; b.angle_limit = math.radians(40)
    parts[grp].append(o)
    return o

def cyl(r, length, a, b_or_dir, m, grp, verts=32, bevel=0.0008, r2=None):
    """cylinder from point a along vector d (length)"""
    a = Vector(a); d = Vector(b_or_dir).normalized()
    c = a + d * (length / 2)
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=length, location=c)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=length, location=c)
    o = bpy.context.object
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return finish(o, m, grp, bevel)

def tubehollow(ro, ri, length, a, d, m, grp, verts=40, mi="inner"):
    o = cyl(ro, length, a, d, m, grp, verts)
    s = o.modifiers.new("sol", "SOLIDIFY")  # not used; keep simple
    o.modifiers.remove(s)
    return o

def box(size, loc, m, grp, rot=(0, 0, 0), bevel=0.0012):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return finish(o, m, grp, bevel)

Y = (0, 1, 0); X = (1, 0, 0); Z = (0, 0, 1)
# ---------------- tube (local frame: pivot at origin, axis +Y, tube centre z=0.085) ----------------
TZ = 0.085
T = "tube"
cyl(0.050, 0.86, (0, -0.42, TZ), Y, "paint", T, 40)                     # main tube
cyl(0.0545, 0.035, (0, -0.445, TZ), Y, "anod", T, 40)                   # rear cell
cyl(0.0545, 0.03, (0, 0.425, TZ), Y, "anod", T, 40)                     # front cell/ dew shield ring
cyl(0.057, 0.20, (0, 0.445, TZ), Y, "paint", T, 40)                     # dew shield
cyl(0.0585, 0.018, (0, 0.635, TZ), Y, "anod", T, 40)                    # dew shield lip
cyl(0.0555, 0.003, (0, 0.6531, TZ), Y, "inner", T, 40, 0)               # dark inner face (fake hollow)
cyl(0.051, 0.006, (0, 0.45, TZ), Y, "glass", T, 40, 0)                   # objective (deep inside)
# fake shield interior: inner black cylinder slightly smaller, reversed normals not needed (flock seen)
o = cyl(0.0552, 0.20, (0, 0.452, TZ), Y, "inner", T, 40, 0)
# tube rings + dovetail + saddle
for yy in (-0.16, 0.14):
    cyl(0.0565, 0.026, (0, yy - 0.013, TZ), Y, "anod", T, 40)
    box((0.016, 0.026, 0.02), (0, yy, TZ + 0.062), "anod", T)            # ring top bolt block
    cyl(0.006, 0.018, (0, yy, TZ + 0.072), Z, "chrome", T, 12)          # ring lock screw
    box((0.022, 0.026, 0.03), (0, yy, TZ - 0.065), "anod", T)            # ring foot
box((0.044, 0.42, 0.014), (0, -0.01, 0.02), "anod", T, bevel=0.002)      # dovetail bar
box((0.07, 0.10, 0.022), (0, 0, 0.003), "anod", T, bevel=0.002)          # saddle clamp
cyl(0.009, 0.03, (0.035, 0, 0.003), X, "plastic", T, 16)                 # saddle lock knob
cyl(0.014, 0.012, (0.062, 0, 0.003), X, "rubber", T, 16)
# focuser
cyl(0.038, 0.05, (0, -0.47, TZ), (0, -1, 0), "anod", T, 32)              # focuser body
box((0.05, 0.05, 0.03), (0, -0.48, TZ - 0.045), "anod", T)               # rack housing
for sx in (-1, 1):
    cyl(0.005, 0.03, (sx * 0.025, -0.48, TZ - 0.05), (sx, 0, 0), "anod", T, 12)
    cyl(0.016, 0.014, (sx * 0.05, -0.48, TZ - 0.05), (sx, 0, 0), "rubber", T, 24)  # knob
    cyl(0.0105, 0.004, (sx * 0.064, -0.48, TZ - 0.05), (sx, 0, 0), "chrome", T, 24, 0.0004)
cyl(0.026, 0.06, (0, -0.52, TZ), (0, -1, 0), "chrome", T, 32)            # drawtube
cyl(0.029, 0.012, (0, -0.575, TZ), (0, -1, 0), "anod", T, 32)            # compression ring
# star diagonal (90 deg) + eyepiece pointing up
box((0.044, 0.05, 0.044), (0, -0.61, TZ), "anod", T, bevel=0.004)
box((0.040, 0.03, 0.03), (0, -0.623, TZ + 0.012), "anod", T, rot=(math.radians(45), 0, 0), bevel=0.003)
cyl(0.017, 0.03, (0, -0.61, TZ + 0.022), Z, "anod", T, 24)
cyl(0.0158, 0.035, (0, -0.61, TZ + 0.05), Z, "chrome", T, 32)            # chrome eyepiece barrel
cyl(0.020, 0.05, (0, -0.61, TZ + 0.085), Z, "anod", T, 32)               # eyepiece body
cyl(0.021, 0.02, (0, -0.61, TZ + 0.135), Z, "rubber", T, 32, r2=0.019)    # eyecup
cyl(0.009, 0.002, (0, -0.61, TZ + 0.155), Z, "glass", T, 20, 0)          # eye lens
# finder scope + bracket
FZ = TZ + 0.050
box((0.02, 0.04, 0.012), (0.0, -0.26, FZ + 0.004), "anod", T)            # finder shoe
for yy in (-0.29, -0.23):
    box((0.008, 0.008, 0.035), (0.0, yy, FZ + 0.025), "anod", T)
    cyl(0.019, 0.008, (0, yy - 0.004, FZ + 0.05), Y, "anod", T, 24)
cyl(0.013, 0.17, (0, -0.35, FZ + 0.05), Y, "paint", T, 24)               # finder tube
cyl(0.0175, 0.04, (0, -0.19, FZ + 0.05), Y, "paint", T, 24, r2=0.0175)   # finder objective cell
cyl(0.018, 0.006, (0, -0.15, FZ + 0.05), Y, "anod", T, 24)
cyl(0.015, 0.002, (0, -0.147, FZ + 0.05), Y, "glass", T, 24, 0)
cyl(0.009, 0.04, (0, -0.35, FZ + 0.05), (0, -1, 0), "anod", T, 16)       # finder eyepiece
cyl(0.010, 0.012, (0, -0.388, FZ + 0.05), (0, -1, 0), "rubber", T, 16)

# ---------------- mount + tripod (world frame, origin floor centre) ----------------
Mm = "mount"
HZ = 1.10
cyl(0.075, 0.045, (0, 0, HZ - 0.045), Z, "plastic", Mm, 3, 0.004)       # leg hub (triangular)
cyl(0.05, 0.02, (0, 0, HZ - 0.005), Z, "anod", Mm, 32)                   # azimuth base
cyl(0.045, 0.03, (0, 0, HZ + 0.015), Z, "anod", Mm, 32)                  # azimuth housing
box((0.05, 0.06, 0.09), (-0.0, 0, HZ + 0.06), "anod", Mm, bevel=0.004)   # head block
cyl(0.03, 0.09, (-0.045, 0, PIVOT.z - 0.012), X, "anod", Mm, 32)         # altitude axle housing
cyl(0.022, 0.03, (-0.075, 0, PIVOT.z - 0.012), (-1, 0, 0), "rubber", Mm, 24)  # alt lock knob
cyl(0.012, 0.03, (0.045, 0, PIVOT.z - 0.012), X, "chrome", Mm, 16)
# slow-motion handle (steel rod with black grip)
cyl(0.004, 0.22, (0.02, -0.03, HZ + 0.06), (0.25, -1, -0.5), "chrome", Mm, 10)
d = Vector((0.25, -1, -0.5)).normalized()
cyl(0.008, 0.07, Vector((0.02, -0.03, HZ + 0.06)) + d * 0.2, d, "rubber", Mm, 14)

LEGS = []
for i in range(3):
    ang = math.radians(90 + 120 * i)
    u = Vector((math.cos(ang), math.sin(ang), 0))
    top = u * 0.065 + Vector((0, 0, HZ - 0.03))
    foot = u * 0.44
    dvec = foot - top; L = dvec.length; dn = dvec.normalized()
    LEGS.append((top, dn, L))
    box((0.04, 0.03, 0.05), top + Vector((0, 0, -0.005)), "plastic", Mm,
        rot=Euler((0, 0, ang + math.pi / 2)), bevel=0.003)               # hinge block
    # twin-ish flat legs: outer tube upper section
    cyl(0.0165, L * 0.56, top, dn, "alu", Mm, 20)
    cyl(0.021, 0.055, top + dn * (L * 0.56 - 0.02), dn, "plastic", Mm, 20, 0.002)   # leg clamp collar
    lv = dn.cross(Vector((0, 0, 1))).normalized()
    box((0.012, 0.012, 0.05), top + dn * (L * 0.56 + 0.005) + lv.cross(dn) * -0.025, "plastic", Mm,
        rot=dn.to_track_quat("Z", "Y").to_euler(), bevel=0.002)          # flip-lock lever
    cyl(0.0125, L * 0.44, top + dn * (L * 0.56), dn, "alu", Mm, 20)      # inner extension
    cyl(0.017, 0.045, top + dn * (L - 0.045), dn, "rubber", Mm, 20, 0.003)  # rubber foot
    cyl(0.0175, 0.03, top + dn * 0.06, dn, "plastic", Mm, 20)            # upper brace collar

# accessory tray + spreader arms at z=0.45
TRZ = 0.45
cyl(0.12, 0.012, (0, 0, TRZ), Z, "plastic", Mm, 3, 0.004)
bpy.context.object.data.polygons.foreach_set("use_smooth", [False]*len(bpy.context.object.data.polygons))
for k, (top, dn, L) in enumerate(LEGS):
    t = (top.z - TRZ) / (-dn.z)
    p = top + dn * t
    cen = Vector((0, 0, TRZ + 0.006))
    v = p - cen
    v.z = 0
    box((0.012, v.length - 0.01, 0.008), cen + v * 0.5 + Vector((0, 0, -0.004)), "plastic", Mm,
        rot=(0, 0, math.atan2(v.y, v.x) - math.pi / 2), bevel=0.002)
    cyl(0.0185, 0.03, p - dn * 0.015, dn, "plastic", Mm, 20)            # spreader collar
    # eyepiece holes (dark rings) in the tray
    ang = math.radians(150 + 120 * k)
    cyl(0.017, 0.013, (0.065 * math.cos(ang), 0.065 * math.sin(ang), TRZ - 0.0005), Z, "rubber", Mm, 20, 0)
cyl(0.009, 0.10, (0, 0, TRZ - 0.09), Z, "chrome", Mm, 12)                # centre bolt
cyl(0.022, 0.02, (0, 0, TRZ - 0.10), Z, "rubber", Mm, 20)                # tray knob

# ---------------- join + finalize ----------------
def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="bev") if o.modifiers.get("bev") else None
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object; o.name = name; o.data.name = name
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    # tidy duplicate material slots
    return o

tube = join(parts["tube"], "obj_telescope_tube")
bpy.ops.object.origin_set(type="ORIGIN_CURSOR")  # cursor at world origin == pivot in local frame
mount = join(parts["mount"], "obj_telescope_mount")
bpy.context.scene.cursor.location = (0, 0, 0)
bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
tube.location = PIVOT
tube.rotation_euler = (ALT, 0, math.radians(-8))   # aim; web overrides this
tube.parent = mount
mount.rotation_euler = (0, 0, math.radians(4))     # slightly off-axis, unapplied on purpose? apply:
bpy.context.view_layer.objects.active = mount
bpy.ops.object.select_all(action="DESELECT"); mount.select_set(True)
bpy.ops.object.transform_apply(rotation=True)

def tris(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = o.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles(); n = len(me.loop_triangles)
    o.evaluated_get(dg).to_mesh_clear(); return n
nt_, nm_ = tris(tube), tris(mount)
print("TRIS tube", nt_, "mount", nm_, "total", nt_ + nm_)
with open(os.path.join(OUT, "tris.txt"), "w") as f:
    f.write(f"tube {nt_} mount {nm_} total {nt_+nm_}\n")

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "telescope.blend"))
preview.export_glb([mount, tube], os.path.join(OUT, "telescope.glb"))
if "--norender" not in sys.argv:
    _orig = preview._setup_scene
    preview._setup_scene = lambda samples=24, res=(480, 270): _orig(24, (480, 270))
    preview.render_previews([mount, tube], OUT, samples=24)
