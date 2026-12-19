# usage: python -I pose3.py SRC.glb OUT.glb variant(a|b)
import os, math, sys
import bpy, numpy as np
from mathutils import Vector, Matrix, Quaternion
SRC, OUT, VAR = sys.argv[-3], sys.argv[-2], sys.argv[-1]
H = 1.76
HIP = Vector((-0.04, -0.07, 0.555))
HANDS = {'Left': Vector((0.045, -0.46, 0.80)), 'Right': Vector((-0.165, -0.46, 0.80))}
KB_TOP = 0.768
ANKLE = {'Left': Vector((0.10, -0.50, 0)), 'Right': Vector((-0.19, -0.47, 0))}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
scene = bpy.context.scene
for o in list(scene.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
arm = next(o for o in scene.objects if o.type == 'ARMATURE')
arm.animation_data_clear()
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
scene.frame_set(1)
bpy.context.view_layer.update()
def bone(part):
    for pb in arm.pose.bones:
        if pb.name.rsplit('_', 1)[0] == part: return pb
    raise KeyError(part)
def head(part):
    bpy.context.view_layer.update(); return arm.matrix_world @ bone(part).head
def turn(part, rotation):
    pb = bone(part); bpy.context.view_layer.update()
    world = arm.matrix_world @ pb.matrix; pivot = world.translation.copy()
    pb.matrix = arm.matrix_world.inverted() @ (Matrix.Translation(pivot) @ rotation.to_matrix().to_4x4() @ Matrix.Translation(-pivot) @ world)
    bpy.context.view_layer.update()
def aim(part, child, direction):
    turn(part, (head(child) - head(part)).normalized().rotation_difference(Vector(direction).normalized()))
holder = bpy.data.objects.new('obj_person', None); scene.collection.objects.link(holder)
for o in [o for o in scene.objects if o.parent is None and o is not holder]: o.parent = holder
s = H / head('HeadTop_End').z
holder.scale = (s,) * 3; bpy.context.view_layer.update()
ankle_h = head('LeftFoot').z
holder.location = HIP - head('Hips'); bpy.context.view_layer.update()
for side in ANKLE: ANKLE[side].z = ankle_h + 0.01

def ik(a, b, c, target, pole):
    sh = head(a); l1 = (head(b) - sh).length; l2 = (head(c) - head(b)).length
    reach = target - sh; d = min(reach.length, (l1 + l2) * 0.995); ax = reach.normalized()
    pole = Vector(pole); pole = (pole - ax * pole.dot(ax)).normalized()
    along = (l1 * l1 - l2 * l2 + d * d) / (2 * d); out = math.sqrt(max(0, l1 * l1 - along * along))
    mid = sh + ax * along + pole * out
    aim(a, b, mid - sh); aim(b, c, (sh + ax * d) - mid)
# legs
for side, sg in (('Left', 1), ('Right', -1)):
    ik(f'{side}UpLeg', f'{side}Leg', f'{side}Foot', ANKLE[side], (sg * 0.15, -1, 0.6))
    aim(f'{side}Foot', f'{side}ToeBase', (sg * 0.12, -1, -0.42))
    aim(f'{side}ToeBase', f'{side}Toe_End', (sg * 0.1, -1, 0))
# torso / head
aim('Spine', 'Spine1', (0, -0.26, 1)); aim('Spine1', 'Spine2', (0, -0.38, 1)); aim('Spine2', 'Neck', (0, -0.36, 1))
aim('Neck', 'Head', (0, -0.30, 1))
turn('Head', Quaternion((1, 0, 0), math.radians(16)))
turn('Head', Quaternion((0, 0, 1), math.radians(6)))
import copy
SNAP = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
# natural typing hand: per-finger curl (direction of each phalanx: (sideways, forward, down)), pinky/ring more curled
CURL = {'Index': (-0.10, -0.75, -1.7), 'Middle': (-0.08, -0.70, -1.6), 'Ring': (-0.16, -0.85, -1.8), 'Pinky': (-0.26, -1.0, -2.0)}
SPLAY = {'Index': 0.06, 'Middle': 0.0, 'Ring': -0.05, 'Pinky': -0.12}
def pose_arm(side, sg):
    turn(f'{side}Shoulder', Quaternion((0, 1, 0), math.radians(sg * 4)))
    turn(f'{side}Shoulder', Quaternion((1, 0, 0), math.radians(-5)))   # shoulders drop forward a little
    ik(f'{side}Arm', f'{side}ForeArm', f'{side}Hand', HANDS[side], (sg * 0.8, 0.5, -0.7))
    aim(f'{side}Hand', f'{side}HandMiddle1', (-sg * 0.10, -1.0, -0.06))
    hd = (head(f'{side}HandMiddle1') - head(f'{side}Hand')).normalized()
    across = head(f'{side}HandIndex1') - head(f'{side}HandPinky1'); across = (across - hd * across.dot(hd)).normalized()
    want = Vector((-sg, 0, -0.18)); want = (want - hd * want.dot(hd)).normalized()
    turn(f'{side}Hand', Quaternion(hd, math.atan2(hd.dot(across.cross(want)), across.dot(want))))
    for f in ('Index', 'Middle', 'Ring', 'Pinky'):
        for k, dz in zip((1, 2, 3), CURL[f]):
            aim(f'{side}Hand{f}{k}', f'{side}Hand{f}{k+1}', (-sg * SPLAY[f] * (1.0 if k == 1 else 0.4) - sg * 0.02, -1, dz))
    aim(f'{side}HandThumb1', f'{side}HandThumb2', (-sg * 0.55, -0.75, -0.45))
    aim(f'{side}HandThumb2', f'{side}HandThumb3', (-sg * 0.30, -1, -0.65))
    aim(f'{side}HandThumb3', f'{side}HandThumb4', (-sg * 0.15, -1, -0.75))
for it in range(3):
    for side, sg in (('Left', 1), ('Right', -1)):
        for pb in arm.pose.bones:
            if pb.name.startswith(side) and ('Arm' in pb.name or 'Hand' in pb.name or 'Shoulder' in pb.name) and 'UpLeg' not in pb.name:
                pb.matrix_basis = SNAP[pb.name].copy()
        bpy.context.view_layer.update()
        pose_arm(side, sg)
        tip = min(head(f'{side}Hand{f}4').z for f in ('Index', 'Middle', 'Ring'))
        HANDS[side].z += (KB_TOP + 0.004) - tip
        el = head(f'{side}ForeArm'); sh = head(f'{side}Arm'); wr = head(f'{side}Hand')
        ang = math.degrees((el - sh).angle(wr - el))
        print('ARM', side, it, 'tip', round(tip, 3), 'elbow bend deg', round(ang, 1), 'wrist', [round(v, 3) for v in wr])
print('HIP', tuple(round(v, 3) for v in head('Hips')), 'KNEE', tuple(round(v, 3) for v in head('LeftLeg')),
      'ANK', tuple(round(v, 3) for v in head('LeftFoot')), 'EYE', tuple(round(v, 3) for v in head('LeftEye')),
      'WRIST', tuple(round(v, 3) for v in head('LeftHand')), 'TIP', tuple(round(v, 3) for v in head('LeftHandMiddle4')))

# ---- materials
def tint_image(img, rgb, gamma=0.8, lo=0.45, hi=1.5):
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    lum = px[..., 0] * .3 + px[..., 1] * .59 + px[..., 2] * .11
    ref = np.percentile(lum[px[..., 3] > 0.5] if (px[..., 3] > 0.5).any() else lum, 55) + 1e-4
    k = np.clip(lum / ref, lo, hi) ** gamma
    out = np.ones_like(px); out[..., :3] = np.clip(np.array(rgb, np.float32) * k[..., None], 0, 1)
    tmp = bpy.data.images.new(img.name + '_t', w, h, alpha=False); tmp.pixels = out.ravel()
    p = f'/tmp/_f3tint_{VAR}_{img.name}.png'; tmp.filepath_raw = p; tmp.file_format = 'PNG'; tmp.save()
    new = bpy.data.images.load(p); new.name = img.name + '_tint'; new.pack(); return new
TX = '/home/agent/work/fig4_out/tex4/'
def img(n):
    i = bpy.data.images.load(TX + n); i.pack(); return i
def set_tex(m, socket_to, image, noncolor=False):
    nt = m.node_tree
    for n in nt.nodes:
        if n.type == 'TEX_IMAGE' and any((l.to_socket.name == socket_to) for l in n.outputs[0].links):
            n.image = image
            if noncolor: image.colorspace_settings.name = 'Non-Color'
            return True
    return False
ROUGH = {'outfit_top': 0.92, 'outfit_bottom': 0.88, 'outfit_shoes': 0.55, 'AvatarHead': 0.48, 'AvatarBody': 0.52}
for m in bpy.data.materials:
    if not m.node_tree: continue
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bsdf: continue
    if m.name == 'AvatarHead':
        set_tex(m, 'Base Color', img('head_albedo.png')); set_tex(m, 'Color', img('head_normal.png'), True)
    if m.name == 'outfit_top':
        set_tex(m, 'Base Color', img('top_albedo.png')); set_tex(m, 'Color', img('top_normal.png'), True)
        nm = next((n for n in nt.nodes if n.type == 'NORMAL_MAP'), None)
        if nm: nm.inputs['Strength'].default_value = 1.0
    if m.name == 'outfit_bottom':
        bl = next((l for l in nt.links if l.to_node == bsdf and l.to_socket.name == 'Base Color'), None)
        if bl and bl.from_node.type == 'TEX_IMAGE':
            bl.from_node.image = tint_image(bl.from_node.image, (0.70, 0.67, 0.61), gamma=0.7)
    if m.name in ROUGH:
        for l in list(nt.links):
            if l.to_node == bsdf and l.to_socket.name in ('Roughness', 'Metallic'): nt.links.remove(l)
        bsdf.inputs['Roughness'].default_value = ROUGH[m.name]; bsdf.inputs['Metallic'].default_value = 0
    if bsdf.inputs['IOR'].default_value > 3: bsdf.inputs['IOR'].default_value = 1.45
    if m.name in ('AvatarHead', 'AvatarBody'):
        bsdf.inputs['Subsurface Weight'].default_value = 0.2
        bsdf.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
        bsdf.inputs['Subsurface Scale'].default_value = 0.012
        bsdf.inputs['Specular IOR Level'].default_value = 0.4
    if m.name.startswith('outfit'): bsdf.inputs['Specular IOR Level'].default_value = 0.2
VAR = 'b'
# ---- rename the bones the page drives, typing + breathing loop
bone('Head').name = 'head'; bone('Neck').name = 'neck_01'
bpy.context.view_layer.update()
rest = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
FPS, N = 30, 90
def q(axis, deg): return Quaternion(axis, math.radians(deg))
tap_L = [0, 17, 40, 63]; tap_R = [9, 30, 51, 75]
def bump(f, c, w=4): return max(math.exp(-((f - x) / w) ** 2) for x in c + [x + N for x in c] + [x - N for x in c])
for f in range(0, N + 1, 3):
    br = math.sin(2 * math.pi * f / N)
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        base = rest[pb.name]; name = pb.name.rsplit('_', 1)[0] if pb.name not in ('head', 'neck_01') else pb.name
        extra = Quaternion()
        if name in ('Spine1', 'Spine2'): extra = q((1, 0, 0), 0.8 * br)
        if name == 'head': extra = q((1, 0, 0), -0.6 * br) @ q((0, 1, 0), 1.0 * math.sin(2 * math.pi * f / N * 2 + 1))
        if name in ('LeftShoulder', 'RightShoulder'): extra = q((0, 0, 1), 0.5 * br)
        for side, taps in (('Left', tap_L), ('Right', tap_R)):
            if name == f'{side}Hand': extra = q((1, 0, 0), 4 * bump(f, taps))
            if name in (f'{side}HandIndex1', f'{side}HandMiddle1'): extra = q((1, 0, 0), 10 * bump(f, taps))
        pb.matrix_basis = Matrix.Translation(base.to_translation()) @ (base.to_quaternion() @ extra).to_matrix().to_4x4() @ Matrix.Diagonal(base.to_scale()).to_4x4()
        pb.keyframe_insert('rotation_quaternion', frame=f + 1)
act = arm.animation_data.action; act.name = 'typing'
scene.frame_start, scene.frame_end = 1, N + 1
scene.frame_set(1)
# budget
for img_ in bpy.data.images:
    if img_.size[0] == 0: continue
    n = img_.name
    if n.startswith('top_normal'): tgt = 1536
    elif n.startswith('head_normal'): tgt = 1024
    elif n.startswith(('head_albedo', 'top_albedo')) or n.endswith('_tint'): tgt = 1024
    else: tgt = 512
    if img_.size[0] > tgt: img_.scale(tgt, tgt)
for o in list(scene.objects):   # hair cards (jagged helmet) and teeth removed: short crop is painted on the scalp
    if o.type == 'MESH' and o.data.materials and (o.data.materials[0].name == 'haircut' or 'Teeth' in o.data.materials[0].name):
        bpy.data.objects.remove(o)
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in scene.objects if o.type == 'MESH')
print('TRIS', tris)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_animations=True,
    export_animation_mode='ACTIONS', export_force_sampling=True, export_image_format='JPEG',
    export_jpeg_quality=78, export_apply=False)
bpy.ops.wm.save_as_mainfile(filepath=OUT.replace('.glb', '.blend'))
print('wrote', OUT, os.path.getsize(OUT))
