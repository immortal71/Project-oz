# python -I render4.py FIG.glb OUTPREFIX shots(face,hands,close,hero,side) res_pct samples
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
arm = next(o for o in new if o.type == 'ARMATURE')
def bw(n): return arm.matrix_world @ arm.pose.bones[n].head
hb = [b.name for b in arm.pose.bones]
def find(p): return next(n for n in hb if n.rsplit('_',1)[0]==p or n==p)
H = bw('head'); hip = bw(find('Hips')); lh = bw(find('LeftHand')); rh = bw(find('RightHand'))
fwd = ((lh+rh)/2 - hip); fwd.z = 0; fwd.normalize()
side = Vector((0,0,1)).cross(fwd).normalized()
print('HEAD', H, 'FWD', fwd)
def cam(name, loc, target, lens):
    c = bpy.data.cameras.new(name); c.lens = lens
    o = bpy.data.objects.new(name, c); scene.collection.objects.link(o)
    o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o
eye = (bw(find('LeftEye'))+bw(find('RightEye')))/2
import os
if os.environ.get('HIDEHAIR'):
    for o in new:
        if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='haircut': o.hide_render=True
mid = (lh+rh)/2
scene.render.resolution_x, scene.render.resolution_y = 1440, 900
scene.render.resolution_percentage = PCT
scene.cycles.samples = SPL
scene.cycles.use_denoising = True
scene.render.threads_mode = 'FIXED'; scene.render.threads = 4
shots = {}
# face 3/4 front, from the desk-lamp side
shots['face'] = cam('Face', eye + fwd*0.50 - side*0.28 - Vector((0,0,0.06)), eye - Vector((0,0,0.03)), 70)
shots['face2'] = cam('Face2', eye + fwd*0.15 - side*0.55 + Vector((0,0,0.02)), eye - Vector((0,0,0.04)), 60)
shots['hands'] = cam('Hands', mid + fwd*0.10 - side*0.45 + Vector((0,0,0.28)), mid + fwd*0.02, 40)
shots['close'] = cam('Close', (0.22, 0.98, 1.36), (-0.86, 0.95, 1.02), 35)
shots['hero'] = bpy.data.objects['Hero']
for k, o in shots.items():
    if k not in WHICH.split(','): continue
    scene.camera = o
    scene.render.filepath = f'{OUTP}_{k}.png'
    bpy.ops.render.render(write_still=True)
    print('rendered', scene.render.filepath)
