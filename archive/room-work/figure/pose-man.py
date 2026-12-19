# /home/agent/bvenv/bin/python web/scripts/pose-man.py [out.glb]
# assets_in/man_sitting/model.glb (apexpro, CC BY, Mixamo rig) -> objects/person/person.glb
# Re-colours the clothes to the room palette, seats him on the chair with hands on the keys, turns the head a little,
# adds a 3 s typing + breathing loop. Character space: origin on the floor under the seat point, facing -Y (page rotates 180).
import os, math, sys
import bpy, numpy as np
from mathutils import Vector, Matrix, Quaternion

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(ROOT, 'assets_in', 'man_sitting', 'model.glb')
OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.join(ROOT, 'objects', 'person', 'person.glb')
S = 0.52                                   # model is 2.6 m tall seated at import; 0.52 gives a ~1.2 m seated eye height
HANDS = {'Left': Vector((0.12, -0.385, 0.80)) / S, 'Right': Vector((-0.12, -0.385, 0.80)) / S}   # wrists, raw units

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
scene = bpy.context.scene
arm = next(o for o in scene.objects if o.type == 'ARMATURE')
scene.frame_set(1)
bpy.context.view_layer.update()
held = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}   # frame 1 of the Mixamo clip = the seated pose
arm.animation_data_clear()
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)
for pb in arm.pose.bones:
    pb.matrix_basis = held[pb.name]
for o in list(scene.objects):
    if o.type == 'MESH' and o.name == 'Icosphere':
        bpy.data.objects.remove(o)
meshes = [o for o in scene.objects if o.type == 'MESH']
for o in meshes:                       # the download carries 5 identical-purpose UV sets; keep the first (the one the maps use)
    while len(o.data.uv_layers) > 1:
        o.data.uv_layers.remove(o.data.uv_layers[-1])
bpy.context.view_layer.update()

def bone(part):
    for pb in arm.pose.bones:
        if pb.name.split(':')[-1].rsplit('_', 1)[0] == part:
            return pb
    raise KeyError(part)
def head(part):
    bpy.context.view_layer.update()
    return arm.matrix_world @ bone(part).head
def turn(part, rotation):
    pb = bone(part); bpy.context.view_layer.update()
    world = arm.matrix_world @ pb.matrix
    pivot = world.translation.copy()
    pb.matrix = arm.matrix_world.inverted() @ (Matrix.Translation(pivot) @ rotation.to_matrix().to_4x4() @ Matrix.Translation(-pivot) @ world)
    bpy.context.view_layer.update()
def aim(part, child, direction):
    turn(part, (head(child) - head(part)).normalized().rotation_difference(Vector(direction).normalized()))

# torso: a little forward toward the screen, head tilts to the screen and turns slightly (readable 3/4 from behind)
aim('Spine', 'Spine1', (0, -0.10, 1)); aim('Spine1', 'Spine2', (0, -0.14, 1)); aim('Spine2', 'Neck', (0, -0.16, 1))
turn('Neck', Quaternion((0, 0, 1), math.radians(5)))
turn('Head', Quaternion((0, 0, 1), math.radians(9)))
turn('Head', Quaternion((1, 0, 0), math.radians(-4)))
# arms: two-bone reach, elbows out and low
for side, s in (('Left', 1), ('Right', -1)):
    shoulder = head(f'{side}Arm')
    upper = (head(f'{side}ForeArm') - shoulder).length
    fore = (head(f'{side}Hand') - head(f'{side}ForeArm')).length
    reach = HANDS[side] - shoulder
    d = min(reach.length, (upper + fore) * 0.995)
    axis = reach.normalized()
    pole = Vector((s * 0.7, 0.4, -0.55)); pole = (pole - axis * pole.dot(axis)).normalized()
    along = (upper * upper - fore * fore + d * d) / (2 * d)
    out = math.sqrt(max(0.0, upper * upper - along * along))
    elbow = shoulder + axis * along + pole * out
    aim(f'{side}Arm', f'{side}ForeArm', elbow - shoulder)
    aim(f'{side}ForeArm', f'{side}Hand', (shoulder + axis * d) - elbow)
    aim(f'{side}Hand', f'{side}HandMiddle1', (-s * 0.06, -1.0, -0.14))
    hd = (head(f'{side}HandMiddle1') - head(f'{side}Hand')).normalized()
    across = head(f'{side}HandIndex1') - head(f'{side}HandPinky1')
    across = (across - hd * across.dot(hd)).normalized()
    want = Vector((-s, 0, 0)); want = (want - hd * want.dot(hd)).normalized()
    turn(f'{side}Hand', Quaternion(hd, math.atan2(hd.dot(across.cross(want)), across.dot(want))))
    for f in ('Index', 'Middle', 'Ring', 'Pinky'):
        for i, k in enumerate((1, 2, 3)):
            pb = bone(f'{side}Hand{f}{k}')
            pb.rotation_mode = 'XYZ'
            pb.rotation_euler.x += math.radians(-16 - 4 * i) * 1   # gentle curl (sign checked in renders)

# ---- clothes: re-tint the base-colour maps, keep the fabric luminance; clean opaque Principled materials
def tint_image(img, rgb, lo=0.5, hi=1.4, gamma=0.8, size=1024):
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    lum = px[..., 0] * .3 + px[..., 1] * .59 + px[..., 2] * .11
    ref = np.percentile(lum, 55) + 1e-4
    k = np.clip(lum / ref, lo, hi) ** gamma
    out = np.ones_like(px); out[..., :3] = np.clip(np.array(rgb, np.float32) * k[..., None], 0, 1)
    tmp = bpy.data.images.new(img.name + '_tmp', w, h, alpha=False)
    tmp.pixels = out.ravel()
    path = f'/tmp/_tint_{img.name}.png'
    tmp.filepath_raw = path; tmp.file_format = 'PNG'; tmp.save()
    new = bpy.data.images.load(path); new.colorspace_settings.name = 'sRGB'; new.name = img.name + '_t'; new.pack()
    return new
def soften_hair(img):
    # the scalp/hair sits in the lower-left of the body atlas: lift the near-black buzz cut to a warm chestnut
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    sub = px[: int(h * 0.41), : int(w * 0.31), :3]
    lum = sub[..., 0] * .3 + sub[..., 1] * .59 + sub[..., 2] * .11
    wgt = np.clip((0.30 - lum) / 0.16, 0, 1)[..., None]
    tone = np.array([0.34, 0.235, 0.15], np.float32) * np.clip(lum / 0.13, 0.55, 1.5)[..., None]
    px[: int(h * 0.41), : int(w * 0.31), :3] = sub * (1 - wgt) + np.clip(tone, 0, 1) * wgt
    px[..., 3] = 1
    tmp = bpy.data.images.new(img.name + '_tmp', w, h, alpha=False); tmp.pixels = px.ravel()
    path = f'/tmp/_hair_{img.name}.png'
    tmp.filepath_raw = path; tmp.file_format = 'PNG'; tmp.save()
    new = bpy.data.images.load(path); new.colorspace_settings.name = 'sRGB'; new.name = img.name + '_h'; new.pack()
    return new
PALETTE = {'Topmat': (0.80, 0.71, 0.57),       # oat knit
           'Bottommat': (0.69, 0.67, 0.62),    # warm stone chinos
           'Shoesmat': (0.90, 0.89, 0.85)}     # off-white sneakers
ROUGH = {'Topmat': 0.92, 'Bottommat': 0.88, 'Shoesmat': 0.6, 'Bodymat': 0.62, 'Eyewearmat': 0.35}
for m in bpy.data.materials:
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    base = next(l.from_node for l in nt.links if l.to_socket.name == 'Base Color')
    nrm = next((l.from_node for l in nt.links if l.to_socket.name == 'Color' and l.to_node.type == 'NORMAL_MAP'), None)
    img = base.image
    if m.name in PALETTE:
        base.image = tint_image(img, PALETTE[m.name], gamma=0.6 if m.name == 'Topmat' else 0.8)
    if m.name == 'Bodymat':
        base.image = soften_hair(img)
    for l in list(nt.links):
        if l.to_node == bsdf and l.to_socket.name in ('Alpha', 'Roughness', 'Specular Tint', 'Specular IOR Level'):
            nt.links.remove(l)
    for n in list(nt.nodes):
        if n.type == 'TEX_IMAGE' and n not in (base, nrm) or n.type == 'MIX':
            nt.nodes.remove(n)
    bsdf.inputs['Alpha'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = ROUGH.get(m.name, 0.7)
    bsdf.inputs['IOR'].default_value = 1.45          # the download ships IOR 1000 (mirror-white under strong light)
    bsdf.inputs['Metallic'].default_value = 0.0
    bsdf.inputs['Specular IOR Level'].default_value = 0.25
    m.blend_method = 'OPAQUE'
    if m.name == 'Eyewearmat':
        bsdf.inputs['Metallic'].default_value = 0.0
        bsdf.inputs['Base Color'].default_value = (0.05, 0.06, 0.08, 1)
        for l in list(nt.links):
            if l.to_socket.name == 'Base Color': nt.links.remove(l)
        if nrm:
            pass

# ---- scale, name the bones the page drives, typing + breathing loop
holder = bpy.data.objects.new('obj_person', None); scene.collection.objects.link(holder)
for o in [o for o in scene.objects if o.parent is None and o is not holder]:
    o.parent = holder
holder.scale = (S,) * 3
bone('Head').name = 'head'; bone('Neck').name = 'neck_01'
bpy.context.view_layer.update()
rest = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
FPS, N = 30, 90
rng = np.random.default_rng(3)
def q(axis, deg): return Quaternion(axis, math.radians(deg))
tap_L = [0, 17, 40, 63]; tap_R = [9, 30, 51, 75]
def bump(f, centers, width=4): return max((math.exp(-((f - c) / width) ** 2) for c in centers), default=0)
for f in range(0, N + 1, 3):
    scene.frame_set(f + 1)
    br = math.sin(2 * math.pi * f / N)
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        base = rest[pb.name]
        name = pb.name.split(':')[-1].rsplit('_', 1)[0]
        extra = Quaternion()
        if name in ('Spine1', 'Spine2'): extra = q((1, 0, 0), 0.7 * br)
        if name == 'head': extra = q((1, 0, 0), -0.6 * br) @ q((0, 0, 1), 1.2 * math.sin(2 * math.pi * f / N * 2 + 1))
        if name == 'LeftShoulder' or name == 'RightShoulder': extra = q((0, 0, 1), 0.6 * br)
        for side, taps in (('Left', tap_L), ('Right', tap_R)):
            if name in (f'{side}Hand',): extra = q((1, 0, 0), 5 * bump(f, taps))
            if name in (f'{side}HandIndex1', f'{side}HandMiddle1'): extra = q((1, 0, 0), -9 * bump(f, taps))
        loc = base.to_translation(); sc = base.to_scale()
        mat = Matrix.Translation(loc) @ (base.to_quaternion() @ extra).to_matrix().to_4x4() @ Matrix.Diagonal(sc).to_4x4()
        pb.matrix_basis = mat
        pb.keyframe_insert('rotation_quaternion', frame=f + 1)
act = arm.animation_data.action; act.name = 'typing'
scene.frame_start, scene.frame_end = 1, N + 1
for pb in arm.pose.bones: pb.matrix_basis = rest[pb.name]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_animations=True,
                          export_animation_mode='ACTIVE_ACTIONS', export_force_sampling=True, export_image_format='JPEG',
                          export_image_quality=88, export_apply=False)
print('wrote', OUT, os.path.getsize(OUT))
