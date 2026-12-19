# usage: python -I pose3.py SRC.glb OUT.glb variant(a|b)
import os, math, sys
import bpy, numpy as np, functools, builtins
print = functools.partial(builtins.print, flush=True)
from mathutils import Vector, Matrix, Quaternion
SRC, OUT, VAR = sys.argv[-3], sys.argv[-2], sys.argv[-1]
H = 1.76
HIP = Vector((-0.04, -0.07, 0.625))   # figure6: +4 cm so the seat cushion does not swallow the thighs
HANDS = {'Left': Vector((0.045, -0.46, 0.80)), 'Right': Vector((-0.165, -0.46, 0.80))}
KB_TOP = 0.768
ANKLE = {'Left': Vector((0.10, -0.50, 0)), 'Right': Vector((-0.11, -0.38, 0))}   # figure6: right foot 4 cm back (toe hit the desk leg)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)

P = 'rp_manuel_animated_001_dancing_'
MAP = {'hip':'Hips','spine_01':'Spine','spine_02':'Spine1','spine_03':'Spine2','neck':'Neck','head':'Head','head_end':'HeadTop_End','eye_l':'LeftEye','eye_r':'RightEye'}
for sd, S in (('l','Left'),('r','Right')):
    MAP.update({f'shoulder_{sd}':f'{S}Shoulder', f'upperarm_{sd}':f'{S}Arm', f'lowerarm_{sd}':f'{S}ForeArm', f'hand_{sd}':f'{S}Hand',
                f'upperleg_{sd}':f'{S}UpLeg', f'lowerleg_{sd}':f'{S}Leg', f'foot_{sd}':f'{S}Foot', f'ball_{sd}':f'{S}ToeBase', f'foot_end_{sd}':f'{S}Toe_End'})
    for fg, F in (('thumb','Thumb'),('index','Index'),('middle','Middle'),('ring','Ring'),('pinky','Pinky')):
        for k in (1,2,3): MAP[f'{fg}_0{k}_{sd}'] = f'{S}Hand{F}{k}'
        MAP[f'{fg}_end_{sd}'] = f'{S}Hand{F}4'
_arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
for b in _arm.data.bones:
    if not b.name.startswith(P): continue
    core = b.name[len(P):].rsplit('_', 1)[0]
    if core in MAP: b.name = MAP[core] + '_9'
    elif core.startswith('middle_01'): pass
print('RENAMED', sorted(b.name for b in _arm.data.bones if b.name.endswith('_9')).__len__())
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
    bpy.context.view_layer.update()
    if part.startswith(('Left', 'Right')) and 'Hand' in part and part.endswith('4'):
        b3 = bone(part[:-1] + '3'); h3 = arm.matrix_world @ b3.head
        return h3 + (arm.matrix_world @ b3.matrix).to_quaternion() @ END_OFF[part]
    if part.endswith('Toe_End'): return arm.matrix_world @ bone(part.replace('Toe_End', 'ToeBase')).tail
    return arm.matrix_world @ bone(part).head
def turn(part, rotation):
    pb = bone(part); bpy.context.view_layer.update()
    world = arm.matrix_world @ pb.matrix; pivot = world.translation.copy()
    pb.matrix = arm.matrix_world.inverted() @ (Matrix.Translation(pivot) @ rotation.to_matrix().to_4x4() @ Matrix.Translation(-pivot) @ world)
    bpy.context.view_layer.update()
def aim(part, child, direction):
    turn(part, (head(child) - head(part)).normalized().rotation_difference(Vector(direction).normalized()))
holder = bpy.data.objects.new('obj_person', None); scene.collection.objects.link(holder)
for o in [o for o in scene.objects if o.parent is None and o is not holder]: o.parent = holder
for pb in arm.pose.bones: pb.matrix_basis = Matrix()
bpy.context.view_layer.update()
_dg = bpy.context.evaluated_depsgraph_get()
_top = max((o.matrix_world @ v.co).z for o in scene.objects if o.type == 'MESH' for v in o.evaluated_get(_dg).to_mesh().vertices)
_bot = min((o.matrix_world @ v.co).z for o in scene.objects if o.type == 'MESH' for v in o.evaluated_get(_dg).to_mesh().vertices)
print('REST head', head('Head'), 'top', head('HeadTop_End'), 'mesh', _bot, _top)
s = 1.78 / (_top - _bot)
holder.scale = (s,) * 3; bpy.context.view_layer.update()
ankle_h = head('LeftFoot').z
holder.location = HIP - head('Hips'); bpy.context.view_layer.update()
_hm = (arm.matrix_world @ bone('Head').matrix).to_quaternion()
LOCAL_UP = _hm.inverted() @ Vector((0, 0, 1))
END_OFF = {}
for _s in ('Left', 'Right'):
    for _f in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky'):
        _b2, _b3 = bone(f'{_s}Hand{_f}2'), bone(f'{_s}Hand{_f}3')
        _d = (arm.matrix_world @ _b3.head) - (arm.matrix_world @ _b2.head)
        END_OFF[f'{_s}Hand{_f}4'] = (arm.matrix_world @ _b3.matrix).to_quaternion().inverted() @ (_d * 0.85)
for side in ANKLE: ANKLE[side].z = ankle_h + 0.01

def ik(a, b, c, target, pole):
    sh = head(a); l1 = (head(b) - sh).length; l2 = (head(c) - head(b)).length
    reach = target - sh; d = min(reach.length, (l1 + l2) * 0.995); ax = reach.normalized()
    pole = Vector(pole); pole = (pole - ax * pole.dot(ax)).normalized()
    along = (l1 * l1 - l2 * l2 + d * d) / (2 * d); out = math.sqrt(max(0, l1 * l1 - along * along))
    mid = sh + ax * along + pole * out
    aim(a, b, mid - sh); aim(b, c, (sh + ax * d) - mid)
# ======== figure6 pose: posed against the WEB-STAGED desk props (seat yaw 180-32 = 148 deg) ========
PROPS = '/home/agent/work/f6/props_web.obj'
YAW = math.radians(148.0); SEAT = Vector((-0.86, 0.68, 0.0))
W2M = Matrix.Rotation(-YAW, 4, 'Z') @ Matrix.Translation(-SEAT)
bpy.ops.wm.obj_import(filepath=PROPS, forward_axis='Y', up_axis='Z')
props = [o for o in bpy.context.selected_objects if o.type == 'MESH']
for o in props: o.matrix_world = W2M @ o.matrix_world
bpy.context.view_layer.update()
from mathutils.bvhtree import BVHTree
def bvh_of(prefix):
    obs = [o for o in props if o.name.startswith(prefix)]
    vs, fs = [], []
    for o in obs:
        off = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]; fs += [[off + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, fs), vs
def bbox(prefix):
    _, vs = bvh_of(prefix); return Vector([min(v[i] for v in vs) for i in range(3)]), Vector([max(v[i] for v in vs) for i in range(3)])
KB0, KB1 = bbox('laptop_obj_laptop_keyboard'); MO0, MO1 = bbox('mouse_Sphere001'); MU0, MU1 = bbox('mug_mug_1')
SC0, SC1 = bbox('laptop_obj_laptop_screen')
print('MODEL keyboard', KB0, KB1, 'mouse', MO0, MO1, 'mug', MU0, MU1)
# legs (same seat as figure4/5)
for side, sg in (('Left', 1), ('Right', -1)):
    ik(f'{side}UpLeg', f'{side}Leg', f'{side}Foot', ANKLE[side], (sg * 0.15 if side == 'Left' else 0.0, -1, 0.6))
    aim(f'{side}Foot', f'{side}ToeBase', (sg * 0.12 if side == 'Left' else 0.02, -1, -0.42))
    aim(f'{side}ToeBase', f'{side}Toe_End', (sg * 0.1 if side == 'Left' else 0.02, -1, 0))
# relaxed spine: pelvis nearly upright, gentle rounding through the upper back, small twist toward the laptop (his left)
aim('Spine', 'Spine1', (0, -0.14, 1)); aim('Spine1', 'Spine2', (0.02, -0.26, 1)); aim('Spine2', 'Neck', (0.04, -0.36, 1))
turn('Spine1', Quaternion((0, 0, 1), math.radians(5))); turn('Spine2', Quaternion((0, 0, 1), math.radians(6)))
aim('Neck', 'Head', (0.03, -0.22, 1))
# gaze: turn neck (35%) + head (65%) so the face points at the laptop screen
def face_dir():
    l, r = head('LeftEye'), head('RightEye'); up = ((arm.matrix_world @ bone('Head').matrix).to_quaternion() @ LOCAL_UP).normalized()
    return (l - r).cross(up).normalized(), (l + r) / 2
GAZE = (SC0 + SC1) / 2 + Vector((0, 0, 0.12))
for part, k in (('Neck', 0.35), ('Head', 1.0)):
    f, eye = face_dir(); rq = f.rotation_difference((GAZE - eye).normalized())
    turn(part, Quaternion().slerp(rq, k))
f, eye = face_dir(); print('GAZE err deg', round(math.degrees(f.angle(GAZE - eye)), 1))
SNAP = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
def drop_shoulder(side, deg):
    before = head(f'{side}Arm').z
    turn(f'{side}Shoulder', Quaternion((0, 1, 0), math.radians(deg)))
    if head(f'{side}Arm').z > before:
        turn(f'{side}Shoulder', Quaternion((0, 1, 0), math.radians(-2 * deg)))
KEY_CURL = {'Index': (-0.10, -0.75, -1.5), 'Middle': (-0.08, -0.70, -1.45), 'Ring': (-0.16, -0.85, -1.7), 'Pinky': (-0.26, -1.0, -1.9)}
SPLAY = {'Index': 0.06, 'Middle': 0.0, 'Ring': -0.05, 'Pinky': -0.12}
MOUSE_AX = Vector((math.sin(YAW), math.cos(YAW), 0))   # world +Y (mouse long axis) in model space
MOUSE_C = (MO0 + MO1) / 2
KB_TOP = KB1.z
# targets (model space): left middle fingertip on the right half of the keyboard; right hand palm on the mouse
TIP_T = {'Left': Vector((KB0.x + 0.62 * (KB1.x - KB0.x), KB0.y + 0.55 * (KB1.y - KB0.y), KB_TOP + 0.015))}
KNUCKLE_T = MOUSE_C + MOUSE_AX * 0.012; KNUCKLE_T.z = MO1.z + 0.024
WR = {'Left': TIP_T['Left'] + Vector((-0.04, 0.15, 0.03)), 'Right': KNUCKLE_T - MOUSE_AX * 0.09 + Vector((0, 0, -0.02))}
def pose_arm(side, sg):
    drop_shoulder(side, 5)
    ik(f'{side}Arm', f'{side}ForeArm', f'{side}Hand', WR[side], (sg * 0.30, 0.45, -1))
    fa = (head(f'{side}Hand') - head(f'{side}ForeArm')).normalized()
    if side == 'Left':
        hd = Vector((fa.x * 0.8, fa.y, min(fa.z, 0) - 0.08))
    else:
        hd = KNUCKLE_T - head('RightHand')
    aim(f'{side}Hand', f'{side}HandMiddle1', hd)
    hd = (head(f'{side}HandMiddle1') - head(f'{side}Hand')).normalized()
    across = head(f'{side}HandIndex1') - head(f'{side}HandPinky1'); across = (across - hd * across.dot(hd)).normalized()
    want = Vector((-sg, 0, -0.12 if side == 'Left' else -0.22)); want = (want - hd * want.dot(hd)).normalized()
    turn(f'{side}Hand', Quaternion(hd, math.atan2(hd.dot(across.cross(want)), across.dot(want))))
    hd = (head(f'{side}HandMiddle1') - head(f'{side}Hand')).normalized(); fwd = Vector((hd.x, hd.y, 0)).normalized()
    sideways = Vector((-fwd.y, fwd.x, 0)) * -sg   # toward the thumb side
    for f in ('Index', 'Middle', 'Ring', 'Pinky'):
        if side == 'Left':
            for k, dz in zip((1, 2, 3), KEY_CURL[f]):
                sp = SPLAY[f] * (1.0 if k == 1 else 0.4) + 0.02
                aim(f'{side}Hand{f}{k}', f'{side}Hand{f}{k+1}', fwd + sideways * sp + Vector((0, 0, dz)))
        else:   # draped over the mouse: index/middle on the buttons, ring/pinky curled on the right flank
            dzs = {'Index': (-0.18, -0.5, -0.8), 'Middle': (-0.2, -0.55, -0.85), 'Ring': (-0.4, -0.9, -1.2), 'Pinky': (-0.5, -1.0, -1.3)}[f]
            for k, dz in zip((1, 2, 3), dzs):
                aim(f'{side}Hand{f}{k}', f'{side}Hand{f}{k+1}', fwd + sideways * SPLAY[f] * 0.5 + Vector((0, 0, dz)))
    if side == 'Left':
        th = [(0.55, 0.75, -0.3), (0.30, 1, -0.38), (0.15, 1, -0.42)]
    else:
        th = [(0.75, 0.6, -0.12), (0.55, 1, -0.2), (0.4, 1, -0.25)]
    for k, (a_, b_, c_) in zip((1, 2, 3), th):
        aim(f'{side}HandThumb{k}', f'{side}HandThumb{k+1}', sideways * a_ + fwd * b_ + Vector((0, 0, c_)))
def reset_arm(side):
    for pb in arm.pose.bones:
        if pb.name.startswith(side) and ('Arm' in pb.name or 'Hand' in pb.name or 'Shoulder' in pb.name) and 'UpLeg' not in pb.name:
            pb.matrix_basis = SNAP[pb.name].copy()
    bpy.context.view_layer.update()
for it in range(5):
    for side, sg in (('Left', 1), ('Right', -1)):
        reset_arm(side); pose_arm(side, sg)
        if side == 'Left':
            err = TIP_T['Left'] - head('LeftHandMiddle4'); err.z = (KB_TOP + 0.010) - min(head(f'LeftHand{f}4').z for f in ('Index', 'Middle', 'Ring'))
        else:
            err = KNUCKLE_T - head('RightHandMiddle1')
        WR[side] += err * 0.9
        el = head(f'{side}ForeArm'); sh = head(f'{side}Arm'); wr = head(f'{side}Hand')
        print('ARM', side, it, 'err', round(err.length, 4), 'elbow bend', round(math.degrees((el - sh).angle(wr - el)), 1), 'elbow', [round(v, 3) for v in el], 'wrist', [round(v, 3) for v in wr])
print('HIP', tuple(round(v, 3) for v in head('Hips')), 'KNEE', tuple(round(v, 3) for v in head('LeftLeg')), 'ANK', tuple(round(v, 3) for v in head('LeftFoot')))

# ---- materials (Manuel: one 4k scan atlas)
for m in bpy.data.materials:
    if not m.node_tree: continue
    bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bsdf: continue
    for l in list(m.node_tree.links):
        if l.to_node == bsdf and l.to_socket.name in ('Metallic',): m.node_tree.links.remove(l)
    bsdf.inputs['Metallic'].default_value = 0
    bsdf.inputs['Specular IOR Level'].default_value = 0.35
VAR = 'b'
VAR = 'b'
bone('Head').name = 'head'; bone('Neck').name = 'neck_01'
bpy.context.view_layer.update()
rest = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
# ---- penetration check of the skinned body against the props
def penetration(frame):
    scene.frame_set(frame); dg = bpy.context.evaluated_depsgraph_get(); res = {}
    body = []
    for o in scene.objects:
        if o.type != 'MESH' or o in props: continue
        me = o.evaluated_get(dg).to_mesh(); body += [(o.name, o.matrix_world @ v.co) for v in me.vertices]; o.evaluated_get(dg).to_mesh_clear()
    for po in props:
        pre = po.name.split('_obj_')[-1] if '_obj_' in po.name else po.name
        vs = [po.matrix_world @ v.co for v in po.data.vertices]
        if len(po.data.polygons) == 0: continue
        lo = Vector([min(v[i] for v in vs) for i in range(3)]); hi = Vector([max(v[i] for v in vs) for i in range(3)])
        t = BVHTree.FromPolygons(vs, [list(p.vertices) for p in po.data.polygons]); worst = 0
        for n, p in body:
            if not all(lo[i] - 0.001 < p[i] < hi[i] + 0.001 for i in range(3)): continue
            # inside test: odd number of hits along +Z and along -Z rays (both must agree)
            def hits(d):
                c, o_, k = 0, p.copy(), 0
                while k < 20:
                    h = t.ray_cast(o_, d)
                    if h[0] is None: break
                    c += 1; o_ = h[0] + d * 1e-4; k += 1
                return c
            if hits(Vector((0, 0, 1))) % 2 == 1 and hits(Vector((0, 0, -1))) % 2 == 1:
                d = t.find_nearest(p)[3]
                if d > worst: worst = d; res[pre] = (round(d, 4), n, [round(c, 3) for c in p])
    return res
# tap direction: pick the sign that LIFTS the fingertip
def lift_sign(part, tipn):
    pb = bone(part); b0 = pb.matrix_basis.copy(); z0 = head(tipn).z
    pb.matrix_basis = b0 @ Quaternion((1, 0, 0), math.radians(8)).to_matrix().to_4x4(); bpy.context.view_layer.update()
    z1 = head(tipn).z; pb.matrix_basis = b0; bpy.context.view_layer.update(); return 1 if z1 > z0 else -1
def pbn(part): return bone(part).name
SG = {f: lift_sign(f'LeftHand{f}1', f'LeftHand{f}4') for f in ('Index', 'Middle', 'Ring')}
SG['RIdx'] = lift_sign('RightHandIndex1', 'RightHandIndex4')
print('lift signs', SG)
FPS, N = 30, 120
def q(axis, deg): return Quaternion(axis, math.radians(deg))
def bump(f, c, w=3.0): return max(math.exp(-((f - x) / w) ** 2) for x in c + [x + N for x in c] + [x - N for x in c])
TAPS = {'Index': [6, 30, 52, 88], 'Middle': [16, 44, 70, 100], 'Ring': [24, 80]}
for f in range(0, N + 1, 2):
    br = math.sin(2 * math.pi * f / N)               # one slow breath per loop
    tilt = bump(f, [60], 14)                          # one small head tilt per loop
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        base = rest[pb.name]; name = pb.name.rsplit('_', 1)[0] if pb.name not in ('head', 'neck_01') else pb.name
        extra = Quaternion()
        if name in ('Spine1', 'Spine2'): extra = q((1, 0, 0), 0.5 * br)
        if name == 'head': extra = q((1, 0, 0), -0.5 * br) @ q((0, 0, 1), 3.0 * tilt) @ q((0, 1, 0), 2.0 * tilt)
        if name in ('LeftShoulder', 'RightShoulder'): extra = q((0, 0, 1), 0.4 * br)
        for fn, taps in TAPS.items():
            if name == f'LeftHand{fn}1': extra = q((1, 0, 0), SG[fn] * 9 * bump(f, taps))
            if name == f'LeftHand{fn}2': extra = q((1, 0, 0), SG[fn] * 4 * bump(f, taps))
        if name == 'RightHandIndex1': extra = q((1, 0, 0), SG['RIdx'] * 6 * bump(f, [40, 46]))
        pb.matrix_basis = Matrix.Translation(base.to_translation()) @ (base.to_quaternion() @ extra).to_matrix().to_4x4() @ Matrix.Diagonal(base.to_scale()).to_4x4()
        pb.keyframe_insert('rotation_quaternion', frame=f + 1)
act = arm.animation_data.action; act.name = 'typing'
scene.frame_start, scene.frame_end = 1, N + 1
for fr in (1, 7, 31, 61):
    print('PEN frame', fr, penetration(fr))
scene.frame_set(1)
# budget
for img_ in bpy.data.images:
    if img_.size[0] == 0: continue
    tgt = 2048
    if img_.size[0] > tgt: img_.scale(tgt, tgt)
for o in list(scene.objects):   # hair cards (jagged helmet) and teeth removed: short crop is painted on the scalp
    if o.type == 'MESH' and o.data.materials and ('Teeth' in o.data.materials[0].name):
        bpy.data.objects.remove(o)
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in scene.objects if o.type == 'MESH')
print('TRIS', tris)
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in scene.objects if o.type == 'MESH' and o not in props)
print('TRIS', tris)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT.replace('.glb', '_check.blend'))
for o in props: bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_animations=True,
    export_animation_mode='ACTIONS', export_force_sampling=True, export_image_format='WEBP',
    export_image_quality=82, export_apply=False)
print('wrote', OUT, os.path.getsize(OUT))
