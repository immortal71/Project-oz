# python -I render3.py FIG.glb OUTPREFIX which(close,hero,both) res_pct samples
import bpy, sys, math
from mathutils import Vector, Matrix
FIG, OUTP, WHICH, PCT, SPL = sys.argv[-5], sys.argv[-4], sys.argv[-3], int(sys.argv[-2]), int(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath='/mnt/project-files/room-work/blender/bedroom.blend')
scene = bpy.context.scene
P = bpy.data.objects['P_avatar']
def kill(o):
    for c in list(o.children): kill(c)
    bpy.data.objects.remove(o, do_unlink=True)
for c in list(P.children): kill(c)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=FIG)
new = [o for o in bpy.data.objects if o not in before]
for o in new:
    if o.parent is None:
        o.parent = P; o.matrix_parent_inverse = Matrix.Identity(4)
scene.frame_set(1)
bpy.context.view_layer.update()
kb = bpy.data.objects['obj_laptop_keyboard']
inv = P.matrix_world.inverted()
cs = [inv @ (kb.matrix_world @ Vector(c)) for c in kb.bound_box]
print('KB char-space min', [round(min(c[i] for c in cs), 3) for i in range(3)], 'max', [round(max(c[i] for c in cs), 3) for i in range(3)])
def cam(name, loc, target, lens):
    c = bpy.data.cameras.new(name); c.lens = lens
    o = bpy.data.objects.new(name, c); scene.collection.objects.link(o)
    o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o
scene.render.resolution_x, scene.render.resolution_y = 1440, 900
scene.render.resolution_percentage = PCT
scene.cycles.samples = SPL
scene.cycles.use_denoising = True
scene.render.threads_mode = 'FIXED'; scene.render.threads = 4
shots = {}
shots['close'] = cam('Close', (0.22, 0.98, 1.36), (-0.86, 0.95, 1.02), 35)
shots['side'] = cam('Side', (0.25, -0.35, 1.65), (-0.86, 0.90, 0.95), 35)
shots['hero'] = bpy.data.objects['Hero']
for k, o in shots.items():
    if WHICH != 'all' and k not in WHICH.split(','): continue
    scene.camera = o
    scene.render.filepath = f'{OUTP}_{k}.png'
    bpy.ops.render.render(write_still=True)
    print('rendered', scene.render.filepath)
