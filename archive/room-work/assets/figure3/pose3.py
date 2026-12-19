# usage: python -I pose3.py SRC.glb OUT.glb variant(a|b)
import os, math, sys
import bpy, numpy as np
from mathutils import Vector, Matrix, Quaternion
SRC, OUT, VAR = sys.argv[-3], sys.argv[-2], sys.argv[-1]
H = 1.76
HIP = Vector((-0.04, -0.02, 0.555))
HANDS = {'Left': Vector((0.07, -0.505, 0.80)), 'Right': Vector((-0.19, -0.505, 0.80))}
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
aim('Spine', 'Spine1', (0, -0.20, 1)); aim('Spine1', 'Spine2', (0, -0.30, 1)); aim('Spine2', 'Neck', (0, -0.30, 1))
aim('Neck', 'Head', (0, -0.30, 1))
turn('Head', Quaternion((1, 0, 0), math.radians(16)))
turn('Head', Quaternion((0, 0, 1), math.radians(6)))
for side, sg in (('Left', 1), ('Right', -1)):
    turn(f'{side}Shoulder', Quaternion((0, 1, 0), math.radians(sg * 6)))
    ik(f'{side}Arm', f'{side}ForeArm', f'{side}Hand', HANDS[side], (sg * 0.7, 0.4, -0.55))
    aim(f'{side}Hand', f'{side}HandMiddle1', (-sg * 0.08, -1.0, -0.12))
    hd = (head(f'{side}HandMiddle1') - head(f'{side}Hand')).normalized()
    across = head(f'{side}HandIndex1') - head(f'{side}HandPinky1'); across = (across - hd * across.dot(hd)).normalized()
    want = Vector((-sg, 0, -0.25)); want = (want - hd * want.dot(hd)).normalized()
    turn(f'{side}Hand', Quaternion(hd, math.atan2(hd.dot(across.cross(want)), across.dot(want))))
    # fingers: curl down toward the keys (world-space, so independent of bone roll)
    for f in ('Index', 'Middle', 'Ring', 'Pinky'):
        for k, dz in ((1, -0.15), (2, -0.55), (3, -0.9)):
            aim(f'{side}Hand{f}{k}', f'{side}Hand{f}{k+1}', (-sg * 0.03, -1, dz))
    aim(f'{side}HandThumb1', f'{side}HandThumb2', (-sg * 0.7, -0.8, -0.3))
    aim(f'{side}HandThumb2', f'{side}HandThumb3', (-sg * 0.4, -1, -0.5))
    aim(f'{side}HandThumb3', f'{side}HandThumb4', (-sg * 0.2, -1, -0.8))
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
PAL = {'a': {'outfit_top': (0.78, 0.69, 0.55), 'outfit_bottom': (0.70, 0.67, 0.61), 'outfit_shoes': None},
       'b': {'outfit_top': (0.10, 0.13, 0.22), 'outfit_bottom': (0.72, 0.69, 0.63), 'outfit_shoes': None}}[VAR]
ROUGH = {'outfit_top': 0.95, 'outfit_bottom': 0.9, 'outfit_shoes': 0.55, 'AvatarHead': 0.52, 'AvatarBody': 0.55, 'haircut': 0.6}
for m in bpy.data.materials:
    if not m.node_tree: continue
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bsdf: continue
    bl = next((l for l in nt.links if l.to_node == bsdf and l.to_socket.name == 'Base Color'), None)
    if m.name in PAL and PAL[m.name] and bl and bl.from_node.type == 'TEX_IMAGE':
        bl.from_node.image = tint_image(bl.from_node.image, PAL[m.name], gamma=0.7)
    if m.name in ROUGH:
        for l in list(nt.links):
            if l.to_node == bsdf and l.to_socket.name in ('Roughness', 'Metallic'): nt.links.remove(l)
        bsdf.inputs['Roughness'].default_value = ROUGH[m.name]; bsdf.inputs['Metallic'].default_value = 0
    if bsdf.inputs['IOR'].default_value > 3: bsdf.inputs['IOR'].default_value = 1.45
    if m.name in ('AvatarHead', 'AvatarBody'):
        bsdf.inputs['Subsurface Weight'].default_value = 0.12
        bsdf.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
        bsdf.inputs['Subsurface Scale'].default_value = 0.01
        bsdf.inputs['Specular IOR Level'].default_value = 0.35
    if m.name.startswith('outfit'): bsdf.inputs['Specular IOR Level'].default_value = 0.25
    if m.name != 'haircut' and 'Eyelash' not in m.name and 'Cornea' not in m.name:
        pass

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
# budget: 1024 only for face/top/trousers base colour, everything else 512; hair cards decimated
keep = set()
for m in bpy.data.materials:
    if m.node_tree and m.name in ('AvatarHead', 'outfit_top', 'outfit_bottom'):
        for l in m.node_tree.links:
            if l.to_socket.name == 'Base Color' and l.from_node.type == 'TEX_IMAGE': keep.add(l.from_node.image.name)
for img in bpy.data.images:
    if img.size[0] == 0: continue
    tgt = 1024 if img.name in keep else 512
    if img.size[0] > tgt: img.scale(tgt, tgt)
for o in scene.objects:
    if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'haircut':
        bpy.context.view_layer.objects.active = o
        mod = o.modifiers.new('dec', 'DECIMATE'); mod.ratio = 0.5
        o.modifiers.move(len(o.modifiers) - 1, 0)
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_apply(modifier='dec')
for o in list(scene.objects):
    if o.type == 'MESH' and o.data.materials and 'Teeth' in o.data.materials[0].name: bpy.data.objects.remove(o)  # mouth is closed
for o in list(scene.objects):   # hair: rigid on the head bone (no skin weights = ~40% fewer bytes per vertex)
    if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'haircut':
        mw = o.matrix_world.copy()
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(mw)
        for m in list(o.modifiers): o.modifiers.remove(m)
        o.vertex_groups.clear(); old = o.data; o.data = me; o.matrix_world = Matrix.Identity(4)
        hb = arm.data.bones['head']; o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'head'
        o.matrix_basis = Matrix.Identity(4); bpy.context.view_layer.update()
        o.matrix_parent_inverse = (arm.matrix_world @ arm.pose.bones['head'].matrix @ Matrix.Translation((0, hb.length, 0))).inverted()
        bpy.context.view_layer.update()
        print('HAIR world ok', [round(v, 3) for v in (o.matrix_world @ me.vertices[0].co)], [round(v, 3) for v in me.vertices[0].co])
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in scene.objects if o.type == 'MESH')
print('TRIS', tris)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_animations=True,
    export_animation_mode='ACTIVE_ACTIONS', export_force_sampling=True, export_image_format='JPEG',
    export_jpeg_quality=78, export_apply=False)
bpy.ops.wm.save_as_mainfile(filepath=OUT.replace('.glb', '.blend'))
print('wrote', OUT, os.path.getsize(OUT))
