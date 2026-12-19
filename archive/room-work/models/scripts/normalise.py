"""Normalise one downloaded glb for the student room.
usage: python -I normalise.py -- <name> <in.glb> <out.glb>
Output: glTF Y-up, metres, origin at base centre, toe/front toward +Z (glTF)."""
import bpy, sys, math, numpy as np
from mathutils import Vector, Matrix
name, src, dst = sys.argv[sys.argv.index('--')+1:][:3]
mirror = name.endswith('_L')
base = name[:-2] if mirror else name
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
for o in meshes:
    o.data.transform(o.matrix_world)
    o.parent = None; o.matrix_world = Matrix.Identity(4)
for o in [o for o in bpy.data.objects if o.type != 'MESH']:
    bpy.data.objects.remove(o)
bpy.ops.object.select_all(action='DESELECT')
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1: bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active; ob.name = base; me = ob.data

def xf(m): me.transform(m)
if base == 'shoe':
    xf(Matrix.Scale(0.145, 4)); xf(Matrix.Rotation(math.pi, 4, 'Z'))      # toe -> Blender -Y == glTF +Z
elif base == 'towel':
    xf(Matrix.Scale(0.001, 4) @ Matrix.Scale(1.0, 4)); xf(Matrix.Rotation(math.radians(float(__import__('os').environ.get('TOWEL_ROT', 0))), 4, 'Z'))
elif base == 'medal':
    xf(Matrix.Scale(0.25, 4))
if mirror:
    xf(Matrix.Scale(-1, 4, Vector((1, 0, 0))))
    me.flip_normals() if hasattr(me, 'flip_normals') else None
bb = [Vector(c) for c in ob.bound_box]
mn = Vector(map(min, *[tuple(v) for v in bb])); mx = Vector(map(max, *[tuple(v) for v in bb]))
# recompute from verts (bound_box is stale after transform)
co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
mn = co.min(0); mx = co.max(0)
xf(Matrix.Translation(Vector((-(mn[0]+mx[0])/2, -(mn[1]+mx[1])/2, -mn[2]))))
if mirror:
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
me.update()
# decimate
tgt = {'shoe': 20000, 'notepad': 30000, 'towel': 10**9, 'medal': 14000}[base]
tris = sum(len(p.vertices) - 2 for p in me.polygons)
if tris > tgt:
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = tgt / tris
    bpy.ops.object.modifier_apply(modifier='d')
tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
# textures: <=1024 px and retint base colour
def tint_image(img, fn):
    w, h = img.size
    px = np.empty(w*h*4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4)
    px[..., :3] = np.clip(fn(px[..., :3]), 0, 1)
    img.pixels.foreach_set(px.ravel()); img.update()
base_imgs = set()
for m in bpy.data.materials:
    b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    if b.inputs['Base Color'].is_linked:
        n = b.inputs['Base Color'].links[0].from_node
        if n.type == 'TEX_IMAGE': base_imgs.add(n.image)
    m.blend_method = 'OPAQUE' if base != 'medal' else m.blend_method
for img in bpy.data.images:
    if max(img.size) > 1024:
        k = 1024 / max(img.size); img.scale(int(img.size[0]*k), int(img.size[1]*k))
def smooth(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def f_shoe(c):
    lum = c.mean(-1, keepdims=True); sat = (c.max(-1, keepdims=True) - c.min(-1, keepdims=True))
    w = (1 - smooth(0.55, 0.78, lum)) * (1 - smooth(0.05, 0.18, sat))
    navy = np.array([0.46, 0.58, 0.92]) * (lum * 0.72 + 0.02)
    return c * (1 - w) + navy * w
def f_towel(c): return c * np.array([1.16, 1.12, 1.0]) * 1.05
def f_paper(c): return c * np.array([1.0, 0.985, 0.93])
def f_medal(c): return c
fn = {'shoe': f_shoe, 'towel': f_towel, 'notepad': f_paper, 'medal': f_medal}[base]
for img in base_imgs: tint_image(img, fn)
print('RESULT', base, 'tris', tris, 'size_m', [round(float(x), 3) for x in (np.array(mx)-np.array(mn))])
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', export_yup=True, export_apply=True, export_image_format='AUTO',
                          export_cameras=False, export_lights=False)
