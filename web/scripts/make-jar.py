# blender -b --python web/scripts/make-jar.py
# assets_in/jar/model.glb (clip-top jar, CC-BY, see CREDITS.md) + a two-headed flatworm in pale fluid
# -> objects/flatworm_jar/flatworm_jar.glb
import os, math
import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'objects', 'flatworm_jar', 'flatworm_jar.glb')
HEIGHT = 0.14

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'assets_in', 'jar', 'model.glb'))
scene = bpy.context.scene
meshes = [o for o in scene.objects if o.type == 'MESH']
pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
low, high = min(p.z for p in pts), max(p.z for p in pts)
s = HEIGHT / (high - low)
root = bpy.data.objects.new('obj_jar_root', None)
scene.collection.objects.link(root)
for o in [o for o in scene.objects if o.parent is None and o is not root]:
    o.parent = root
root.scale = (s, s, s)
body_mesh = next(o for o in meshes if any(sl.material and sl.material.name.startswith('Cristal') for sl in o.material_slots))
glass_pts = [body_mesh.matrix_world @ v.co for v in body_mesh.data.vertices]
cx = (min(p.x for p in glass_pts) + max(p.x for p in glass_pts)) / 2     # centre on the glass, not the clip
cy = (min(p.y for p in glass_pts) + max(p.y for p in glass_pts)) / 2
root.location = (-cx * s, -cy * s, -low * s)
bpy.context.view_layer.update()


def material(name, color, alpha=1.0, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Alpha'].default_value = alpha
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if alpha < 1:
        m.surface_render_method = 'BLENDED'
    return m


# clear glass instead of the smoky one that came with the model
glass = material('M_jar_glass', (0.78, 0.86, 0.90), alpha=0.16, rough=0.04)
for o in meshes:
    for slot in o.material_slots:
        if slot.material and slot.material.name.startswith('Cristal'):
            slot.material = glass
            o.name = 'obj_jar_glass'

# pale amber fluid
body = [o.matrix_world @ v.co for o in meshes if o.name.startswith('obj_jar_glass') for v in o.data.vertices]
radius = max(math.hypot(p.x, p.y) for p in body) * 0.88
level = HEIGHT * 0.74
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=radius, depth=level, location=(0, 0, 0.006 + level / 2))
fluid = bpy.context.object
fluid.name = 'obj_jar_water'
bevel = fluid.modifiers.new('bevel', 'BEVEL'); bevel.width = 0.008; bevel.segments = 4
bpy.ops.object.modifier_apply(modifier='bevel')
fluid.data.materials.append(material('M_jar_water', (0.86, 0.62, 0.26), alpha=0.14, rough=0.05))

# the planarian: one body, a triangular head with eye spots at each end
LENGTH = 0.072


def half_width(u):                                      # u from -1 (one head tip) to 1 (the other)
    a = abs(u)
    if a > 0.90:
        return 0.0085 * (1 - a) / 0.10 + 0.0006         # pointed snout
    if a > 0.72:
        return 0.0051 + (a - 0.72) / 0.18 * 0.0040      # the ear-like lobes
    if a > 0.62:
        return 0.0051                                   # neck
    return 0.0051 + 0.0022 * math.cos(a / 0.62 * math.pi / 2)


def spine(u):                                           # a gentle S so it looks alive
    return Vector((u * LENGTH / 2, 0, 0.0055 * math.sin(u * math.pi * 0.9)))


N = 72
verts, faces = [], []
for i in range(N + 1):
    u = -1 + 2 * i / N
    c, w = spine(u), half_width(u)
    tangent = (spine(u + 0.01) - spine(u - 0.01)).normalized()
    side = Vector((-tangent.z, 0, tangent.x))
    for k in range(10):                                 # flattened tube
        a = 2 * math.pi * k / 10
        verts.append(c + side * math.cos(a) * w + Vector((0, math.sin(a) * min(w, 0.0052) * 0.45, 0)))
for i in range(N):
    for k in range(10):
        a, b = i * 10 + k, i * 10 + (k + 1) % 10
        faces.append((a, b, b + 10, a + 10))
faces.append(tuple(range(9, -1, -1)))
faces.append(tuple(range(N * 10, N * 10 + 10)))
mesh = bpy.data.meshes.new('planarian')
mesh.from_pydata(verts, [], faces)
mesh.polygons.foreach_set('use_smooth', [True] * len(mesh.polygons))
worm = bpy.data.objects.new('obj_jar_planarian', mesh)
scene.collection.objects.link(worm)
mesh.materials.append(material('M_jar_planarian', (0.12, 0.045, 0.028), rough=0.42))
parts = [worm]
white = material('M_jar_eye', (0.85, 0.82, 0.76), rough=0.3)
black = material('M_jar_pupil', (0.01, 0.008, 0.008), rough=0.2)
for end in (-1, 1):
    u = end * 0.82
    c = spine(u)
    tangent = (spine(u + 0.01) - spine(u - 0.01)).normalized()
    side = Vector((-tangent.z, 0, tangent.x))
    for s_ in (-1, 1):
        for mat, r, depth, shift in ((white, 0.00165, -0.0027, 0.0), (black, 0.00085, -0.0041, -0.0004)):
            at = c + side * s_ * 0.0027 + Vector((0, depth, 0)) + tangent * end * -shift
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=r, location=at)
            eye = bpy.context.object
            eye.data.materials.append(mat)
            parts.append(eye)
for o in parts:                                         # hang it at a slant in the middle of the fluid
    o.select_set(True)
bpy.context.view_layer.objects.active = worm
for o in scene.objects:
    o.select_set(o in parts)
bpy.ops.object.join()
worm.rotation_euler = (0, math.radians(-52), 0)
worm.location = (0, -0.006, HEIGHT * 0.40)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True)
print('EXPORTED|', OUT, os.path.getsize(OUT))
