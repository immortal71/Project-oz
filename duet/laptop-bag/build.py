"""Build laptop_bag.glb from the CC BY "Large Backpack - White Texture (Mockup)" by kanesk06.

Run headless with Blender 5.x as a Python module (pip install bpy on Python 3.11):
    python build.py /path/to/source/scene.gltf [out_dir]

What it does:
  1. imports the source (81.7k tris), scales it to 0.46 m tall, front to -Y (glTF +Z), origin bottom-centre
  2. recolours it: navy nylon body, charcoal webbing, gunmetal zips and buckles, fabric grain and sheen
  3. decimates a copy to ~18k tris, unwraps it fresh and bakes colour, roughness/metal and a normal map
     (high-poly wrinkles + fabric grain) from the full-detail model at 1024 px
  4. slumps the top of the bag forward and leans it back so the back panel rests on a desk side
  5. exports laptop_bag.glb (Y up, metres) and renders a preview
"""
import math
import os
import sys

import bpy  # noqa: E402  (bpy must load before bmesh)
import bmesh
import mathutils
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("-")]
SRC = args[0]
OUT = args[1] if len(args) > 1 else HERE
WORK = os.path.join(OUT, "_work")
os.makedirs(WORK, exist_ok=True)

TEX = 1024
TARGET_TRIS = 18000
HEIGHT = 0.48          # metres, a 15-16 inch laptop backpack
WIDTH_SCALE = 0.84     # source is a wide rucksack; slim it to about 0.33 m
LEAN_DEG = 14.0        # top tipped back towards the desk
NAVY = (0.008, 0.014, 0.046)        # linear, about #17213b (deep navy)
CHARCOAL = (0.024, 0.025, 0.028)    # webbing and trim
GUNMETAL = (0.20, 0.205, 0.215)


def srgb_to_lin(c):
    c = np.asarray(c, dtype=np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# ---------------------------------------------------------------- import + normalise
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
hi = bpy.context.view_layer.objects.active
# unparent (keep transform) and drop the empties from the import
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
for o in list(bpy.context.scene.objects):
    if o.type != "MESH":
        bpy.data.objects.remove(o)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

hi.name = "obj_laptop_bag_high"
co = np.array([v.co[:] for v in hi.data.vertices])
mn, mx = co.min(0), co.max(0)
s = HEIGHT / (mx[2] - mn[2])
# source front pocket faces +Y; turn 180 deg so the front faces -Y (= glTF +Z)
rot = mathutils.Matrix.Rotation(math.pi, 4, "Z")
centre = mathutils.Vector(((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]))
hi.data.transform(mathutils.Matrix.Translation(-centre))
hi.data.transform(rot @ mathutils.Matrix.Diagonal((s * WIDTH_SCALE, s, s, 1.0)))
hi.data.update()
co = np.array([v.co[:] for v in hi.data.vertices])
print("HIGH dims", (co.max(0) - co.min(0)).round(3), "tris", sum(len(p.vertices) - 2 for p in hi.data.polygons))

# ---------------------------------------------------------------- masks from the source colour atlas
src_img = None
for img in bpy.data.images:
    if "baseColor" in img.name:
        src_img = img
src_nrm = next((i for i in bpy.data.images if "normal" in i.name.lower()), None)
w, h = src_img.size
px = np.empty(w * h * 4, dtype=np.float32)
src_img.pixels.foreach_get(px)
px = px.reshape(h, w, 4)[..., :3]
mxc, mnc = px.max(-1), px.min(-1)
sat = np.where(mxc > 1e-4, (mxc - mnc) / np.maximum(mxc, 1e-4), 0)
fabric = ((mxc > 0.40) & (sat < 0.12)).astype(np.float32)
metal = ((sat >= 0.12) & (mxc > 0.30)).astype(np.float32)
shade = np.clip(mxc / 0.647, 0.55, 1.1)          # keeps seams and soft shading from the source paint
mask = np.dstack([fabric, metal, shade / 1.1, np.ones_like(fabric)])
mimg = bpy.data.images.new("src_masks", w, h, alpha=True, float_buffer=False)
mimg.colorspace_settings.name = "Non-Color"
mimg.pixels.foreach_set(mask.ravel())
mimg.filepath_raw = os.path.join(WORK, "src_masks.png")
mimg.file_format = "PNG"
mimg.save()


# ---------------------------------------------------------------- high-poly look material
def node(nt, kind, loc=(0, 0), **kw):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in kw.items():
        setattr(n, k, v)
    return n


mat = bpy.data.materials.new("M_laptop_bag_high")
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
uv = node(nt, "ShaderNodeTexCoord", (-1400, 0))
tm = node(nt, "ShaderNodeTexImage", (-1100, 200), image=mimg, interpolation="Closest")
nt.links.new(uv.outputs["UV"], tm.inputs["Vector"])
sep = node(nt, "ShaderNodeSeparateColor", (-850, 200))
nt.links.new(tm.outputs["Color"], sep.inputs[0])

# fabric grain: fine stretched noise in object space (nylon twill read at room distance)
mp = node(nt, "ShaderNodeMapping", (-1100, -250))
mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
nt.links.new(uv.outputs["Object"], mp.inputs["Vector"])
grain = node(nt, "ShaderNodeTexWave", (-850, -250), wave_type="BANDS", bands_direction="DIAGONAL")
grain.inputs["Scale"].default_value = 420.0
grain.inputs["Distortion"].default_value = 0.8
grain.inputs["Detail"].default_value = 1.0
nt.links.new(mp.outputs["Vector"], grain.inputs["Vector"])
blot = node(nt, "ShaderNodeTexNoise", (-850, -500))
blot.inputs["Scale"].default_value = 7.0
blot.inputs["Detail"].default_value = 6.0
nt.links.new(mp.outputs["Vector"], blot.inputs["Vector"])
fine = node(nt, "ShaderNodeTexNoise", (-850, -750))
fine.inputs["Scale"].default_value = 900.0
fine.inputs["Detail"].default_value = 2.0
nt.links.new(mp.outputs["Vector"], fine.inputs["Vector"])


def mix_rgb(a, b, fac, loc, blend="MIX"):
    m = node(nt, "ShaderNodeMix", loc, data_type="RGBA", blend_type=blend)
    if isinstance(fac, float):
        m.inputs["Factor"].default_value = fac
    else:
        nt.links.new(fac, m.inputs["Factor"])
    for sock, val in ((6, a), (7, b)):
        if isinstance(val, tuple):
            m.inputs[sock].default_value = (*val, 1.0)
        else:
            nt.links.new(val, m.inputs[sock])
    return m


# colour = mix(charcoal, navy, fabric) -> mix(.., gunmetal, metal) ; times shade ; slight blotch variation
navy_var = mix_rgb(NAVY, tuple(c * 1.12 for c in NAVY), blot.outputs["Fac"], (-550, -100))
body = mix_rgb(CHARCOAL, navy_var.outputs[2], sep.outputs["Red"], (-350, 100))
body = mix_rgb(body.outputs[2], GUNMETAL, sep.outputs["Green"], (-150, 100))
shade_mul = node(nt, "ShaderNodeMath", (-350, 350), operation="MULTIPLY")
nt.links.new(sep.outputs["Blue"], shade_mul.inputs[0])
shade_mul.inputs[1].default_value = 1.1
col = mix_rgb(body.outputs[2], (1, 1, 1), 1.0, (50, 100), blend="MULTIPLY")
shade_col = node(nt, "ShaderNodeCombineColor", (-150, 350))
for i in range(3):
    nt.links.new(shade_mul.outputs[0], shade_col.inputs[i])
nt.links.new(shade_col.outputs[0], col.inputs[7])
grain_mul = mix_rgb(col.outputs[2], (1, 1, 1), 0.10, (250, 100), blend="MULTIPLY")
gr_col = node(nt, "ShaderNodeMapRange", (50, -150))
nt.links.new(grain.outputs["Fac"], gr_col.inputs["Value"])
gr_col.inputs["To Min"].default_value = 0.93
gr_col.inputs["To Max"].default_value = 1.05
gc = node(nt, "ShaderNodeCombineColor", (250, -150))
for i in range(3):
    nt.links.new(gr_col.outputs[0], gc.inputs[i])
nt.links.new(gc.outputs[0], grain_mul.inputs[7])
grain_mul.inputs["Factor"].default_value = 1.0
final_col = grain_mul.outputs[2]

# roughness: fabric 0.80 +-, webbing 0.72, metal 0.35
r_fab = node(nt, "ShaderNodeMapRange", (-350, -450))
nt.links.new(blot.outputs["Fac"], r_fab.inputs["Value"])
r_fab.inputs["To Min"].default_value = 0.74
r_fab.inputs["To Max"].default_value = 0.86
r1 = node(nt, "ShaderNodeMix", (-150, -450), data_type="FLOAT")
r1.inputs[2].default_value = 0.70
nt.links.new(sep.outputs["Red"], r1.inputs["Factor"])
nt.links.new(r_fab.outputs[0], r1.inputs[3])
r2 = node(nt, "ShaderNodeMix", (50, -450), data_type="FLOAT")
nt.links.new(sep.outputs["Green"], r2.inputs["Factor"])
nt.links.new(r1.outputs[0], r2.inputs[2])
r2.inputs[3].default_value = 0.35
rough_out = r2.outputs[0]
metal_out = sep.outputs["Green"]

# normal: source normal map + fabric grain bump
nimg = node(nt, "ShaderNodeTexImage", (-1100, -1000), image=src_nrm)
src_nrm.colorspace_settings.name = "Non-Color"
nt.links.new(uv.outputs["UV"], nimg.inputs["Vector"])
nmap = node(nt, "ShaderNodeNormalMap", (-850, -1000))
nt.links.new(nimg.outputs["Color"], nmap.inputs["Color"])
gsum = node(nt, "ShaderNodeMath", (-600, -800), operation="MULTIPLY_ADD")
nt.links.new(grain.outputs["Fac"], gsum.inputs[0])
gsum.inputs[1].default_value = 0.6
nt.links.new(fine.outputs["Fac"], gsum.inputs[2])
gmask = node(nt, "ShaderNodeMath", (-400, -800), operation="MULTIPLY")
nt.links.new(gsum.outputs[0], gmask.inputs[0])
nt.links.new(sep.outputs["Red"], gmask.inputs[1])
bump = node(nt, "ShaderNodeBump", (-200, -900))
bump.inputs["Strength"].default_value = 0.22
bump.inputs["Distance"].default_value = 0.0004
nt.links.new(gmask.outputs[0], bump.inputs["Height"])
nt.links.new(nmap.outputs["Normal"], bump.inputs["Normal"])

bsdf = node(nt, "ShaderNodeBsdfPrincipled", (500, -200))
nt.links.new(final_col, bsdf.inputs["Base Color"])
nt.links.new(rough_out, bsdf.inputs["Roughness"])
nt.links.new(metal_out, bsdf.inputs["Metallic"])
nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
emit = node(nt, "ShaderNodeEmission", (500, 300))
out = node(nt, "ShaderNodeOutputMaterial", (800, 0))
nt.links.new(bsdf.outputs[0], out.inputs[0])
orm = node(nt, "ShaderNodeCombineColor", (300, 450))
orm.inputs[0].default_value = 1.0
nt.links.new(rough_out, orm.inputs[1])
nt.links.new(metal_out, orm.inputs[2])
hi.data.materials.clear()
hi.data.materials.append(mat)

# ---------------------------------------------------------------- low poly
lo = hi.copy()
lo.data = hi.data.copy()
lo.name = "obj_laptop_bag"
bpy.context.scene.collection.objects.link(lo)
tris_hi = sum(len(p.vertices) - 2 for p in hi.data.polygons)
dec = lo.modifiers.new("dec", "DECIMATE")
dec.decimate_type = "COLLAPSE"
dec.ratio = TARGET_TRIS / tris_hi
dec.use_collapse_triangulate = True
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = lo
lo.select_set(True)
bpy.ops.object.modifier_apply(modifier="dec")
bm = bmesh.new()
bm.from_mesh(lo.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00005)
bm.to_mesh(lo.data)
bm.free()
for p in lo.data.polygons:
    p.use_smooth = True
tris_lo = sum(len(p.vertices) - 2 for p in lo.data.polygons)
print("LOW tris", tris_lo)

# fresh UVs for the bake target
while lo.data.uv_layers:
    lo.data.uv_layers.remove(lo.data.uv_layers[0])
lo.data.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.003, area_weight=0.0, scale_to_bounds=True)
bpy.ops.object.mode_set(mode="OBJECT")

# ---------------------------------------------------------------- bake
lmat = bpy.data.materials.new("M_laptop_bag_fabric")
lmat.use_nodes = True
lnt = lmat.node_tree
lo.data.materials.clear()
lo.data.materials.append(lmat)


def new_img(name, noncolor):
    im = bpy.data.images.new(name, TEX, TEX, alpha=False, float_buffer=False)
    if noncolor:
        im.colorspace_settings.name = "Non-Color"
    return im


img_base = new_img("laptop_bag_basecolor", False)
img_orm = new_img("laptop_bag_orm", True)
img_nrm = new_img("laptop_bag_normal", True)
tgt = lnt.nodes.new("ShaderNodeTexImage")

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 16
bk = sc.render.bake
bk.use_selected_to_active = True
bk.cage_extrusion = 0.004
bk.max_ray_distance = 0.012
bk.margin = 6


def bake(img, kind, emit_src=None):
    tgt.image = img
    lnt.nodes.active = tgt
    tgt.select = True
    if emit_src is not None:
        nt.links.new(emit_src, emit.inputs["Color"])
        nt.links.new(emit.outputs[0], out.inputs[0])
    else:
        nt.links.new(bsdf.outputs[0], out.inputs[0])
    bpy.ops.object.select_all(action="DESELECT")
    hi.select_set(True)
    lo.select_set(True)
    bpy.context.view_layer.objects.active = lo
    if kind == "NORMAL":
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT")
    else:
        bpy.ops.object.bake(type="EMIT")


bake(img_base, "EMIT", final_col)
bake(img_orm, "EMIT", orm.outputs[0])
bake(img_nrm, "NORMAL")
nt.links.new(bsdf.outputs[0], out.inputs[0])

for im, fmt, ext in ((img_base, "JPEG", "jpg"), (img_orm, "JPEG", "jpg"), (img_nrm, "PNG", "png")):
    im.filepath_raw = os.path.join(OUT, f"{im.name}.{ext}")
    im.file_format = fmt
    sc.render.image_settings.quality = 92
    im.save()

# final material on the low poly
lnt.nodes.clear()
p = lnt.nodes.new("ShaderNodeBsdfPrincipled")
o = lnt.nodes.new("ShaderNodeOutputMaterial")
lnt.links.new(p.outputs[0], o.inputs[0])
tb = lnt.nodes.new("ShaderNodeTexImage")
tb.image = img_base
lnt.links.new(tb.outputs["Color"], p.inputs["Base Color"])
to = lnt.nodes.new("ShaderNodeTexImage")
to.image = img_orm
so = lnt.nodes.new("ShaderNodeSeparateColor")
lnt.links.new(to.outputs["Color"], so.inputs[0])
lnt.links.new(so.outputs["Green"], p.inputs["Roughness"])
lnt.links.new(so.outputs["Blue"], p.inputs["Metallic"])
tn = lnt.nodes.new("ShaderNodeTexImage")
tn.image = img_nrm
nm = lnt.nodes.new("ShaderNodeNormalMap")
lnt.links.new(tn.outputs["Color"], nm.inputs["Color"])
lnt.links.new(nm.outputs["Normal"], p.inputs["Normal"])
# woven fabric sheen (exports as KHR_materials_sheen)
p.inputs["Sheen Weight"].default_value = 1.0  # glTF sheen has no weight, so the strength lives in the tint
p.inputs["Sheen Roughness"].default_value = 0.6
p.inputs["Sheen Tint"].default_value = (0.045, 0.055, 0.08, 1)

bpy.data.objects.remove(hi)

# ---------------------------------------------------------------- slump + lean
me = lo.data
co = np.array([v.co[:] for v in me.vertices])
zmax = co[:, 2].max()
ymin = co[:, 1].min()
t = np.clip((co[:, 2] / zmax - 0.45) / 0.55, 0, 1)    # 0 below 45 % height, 1 at the top
t2 = t * t
co[:, 2] -= 0.030 * t2                                 # top settles down a little
co[:, 1] -= 0.035 * t2                                 # and the empty top folds forward (front is -Y)
co[:, 0] += 0.010 * t2 * np.sign(co[:, 0] + 1e-6) * (co[:, 1] < np.median(co[:, 1]))  # front corners splay
base = np.clip(1 - co[:, 2] / 0.04, 0, 1)
co[:, 1] *= 1 + 0.06 * base                            # base squashes out a touch under its own weight
co[:, 0] *= 1 + 0.03 * base
me.vertices.foreach_set("co", co.ravel())
me.update()
# lean: rotate about the front-bottom edge so the back (+Y) tips onto the desk
pivot = mathutils.Vector((0, ymin, 0))
lean = mathutils.Matrix.Translation(pivot) @ mathutils.Matrix.Rotation(math.radians(-LEAN_DEG), 4, "X") @ mathutils.Matrix.Translation(-pivot)
me.transform(lean)
me.transform(mathutils.Matrix.Rotation(math.radians(-4), 4, "Y"))   # tiny sideways list
co = np.array([v.co[:] for v in me.vertices])
# the body rests on the floor; strap ends that would hang below it lie flat on the floor instead
front = co[:, 1] < np.percentile(co[:, 1], 60)
floor_z = co[front, 2].min()
low = co[:, 2] < floor_z + 0.002
co[low, 2] = floor_z + 0.002 + (co[low, 2] - co[low, 2].min()) * 0.05
me.vertices.foreach_set("co", co.ravel())
me.update()
co = np.array([v.co[:] for v in me.vertices])
me.transform(mathutils.Matrix.Translation((-(co[:, 0].min() + co[:, 0].max()) / 2, -(co[:, 1].min() + co[:, 1].max()) / 2, -co[:, 2].min())))
me.update()
co = np.array([v.co[:] for v in me.vertices])
dims = co.max(0) - co.min(0)
print("FINAL dims (x, depth, height)", dims.round(3), "tris", sum(len(p.vertices) - 2 for p in me.polygons))
with open(os.path.join(WORK, "stats.txt"), "w") as f:
    f.write(f"tris_high {tris_hi}\ntris_low {tris_lo}\ndims_xyz_blender {dims.round(3).tolist()}\n"
            f"back_extent_y {co[:, 1].max():.3f}\n")

# ---------------------------------------------------------------- export
bpy.ops.object.select_all(action="DESELECT")
lo.select_set(True)
bpy.context.view_layer.objects.active = lo
bpy.ops.export_scene.gltf(
    filepath=os.path.join(OUT, "laptop_bag.glb"), export_format="GLB", use_selection=True,
    export_yup=True, export_image_format="AUTO", export_apply=True, export_tangents=False,
)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, "laptop_bag.blend"))
print("DONE")
