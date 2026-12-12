# blender -b --python web/scripts/pose-person.py
# assets_in/person/model.glb (rigged, CC-BY, see CREDITS.md) -> objects/person/person.glb
# Seats the character on the desk chair with both hands on the laptop, and adds a short typing loop.
# Character space: origin on the floor under the seat point, facing -Y (the page places it turned 180 degrees).
import os, math, sys
import bpy
import numpy as np
from mathutils import Vector, Matrix, Quaternion

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(ROOT, 'assets_in', 'person', 'model.glb')
OUT = os.path.join(ROOT, 'objects', 'person', 'person.glb')

HEIGHT = 1.73
HIPS = Vector((0.0, 0.03, 0.565))                       # pelvis over a 0.46 m seat
HANDS = {'Left': Vector((0.115, -0.375, 0.80)), 'Right': Vector((-0.115, -0.375, 0.80))}  # wrists, just behind the keys

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
scene = bpy.context.scene
arm = next(o for o in scene.objects if o.type == 'ARMATURE')
meshes = [o for o in scene.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]
for o in list(scene.objects):
    if o.type == 'MESH' and o not in meshes:
        bpy.data.objects.remove(o)
arm.animation_data_clear()
for action in list(bpy.data.actions):
    bpy.data.actions.remove(action)
for pb in arm.pose.bones:
    pb.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()


def bone(part):
    for pb in arm.pose.bones:
        if pb.name.split(':')[-1].rsplit('_', 1)[0] == part:
            return pb
    raise KeyError(part)


def head(part):
    bpy.context.view_layer.update()
    return arm.matrix_world @ bone(part).head


# scale to a real height and put the pelvis on the seat
top = max((o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices)
low = min((o.matrix_world @ v.co).z for o in meshes for v in o.data.vertices)
roots = [o for o in scene.objects if o.parent is None]
holder = bpy.data.objects.new('obj_person', None)
scene.collection.objects.link(holder)
for o in roots:
    o.parent = holder
holder.scale = (HEIGHT / (top - low),) * 3
bpy.context.view_layer.update()
holder.location = HIPS - head('Hips')
bpy.context.view_layer.update()


def turn(part, rotation):
    """rotate a bone (and its children) by a world-space rotation about its own head"""
    pb = bone(part)
    bpy.context.view_layer.update()
    world = arm.matrix_world @ pb.matrix
    pivot = world.translation.copy()
    new = Matrix.Translation(pivot) @ rotation.to_matrix().to_4x4() @ Matrix.Translation(-pivot) @ world
    pb.matrix = arm.matrix_world.inverted() @ new
    bpy.context.view_layer.update()


def aim(part, child, direction):
    now = (head(child) - head(part)).normalized()
    turn(part, now.rotation_difference(Vector(direction).normalized()))


# legs: thighs forward, shins down, feet flat
for side, s in (('Left', 1), ('Right', -1)):
    aim(f'{side}UpLeg', f'{side}Leg', (s * 0.13, -1.0, -0.02))
    aim(f'{side}Leg', f'{side}Foot', (s * 0.02, -0.12, -1.0))
    aim(f'{side}Foot', f'{side}ToeBase', (s * 0.08, -1.0, -0.45))

# torso leans a little toward the desk, eyes on the screen
aim('Spine', 'Spine1', (0, -0.14, 1))
aim('Spine1', 'Spine2', (0, -0.17, 1))
aim('Spine2', 'Neck', (0, -0.18, 1))
aim('Neck', 'Head', (0, -0.30, 1))
turn('Head', Quaternion((1, 0, 0), math.radians(8)))          # (this rig's HeadTop_End marker is misplaced, so tilt directly)

# arms: two-bone reach to the keyboard, elbows out and low
for side, s in (('Left', 1), ('Right', -1)):
    shoulder = head(f'{side}Arm')
    upper = (head(f'{side}ForeArm') - shoulder).length
    fore = (head(f'{side}Hand') - head(f'{side}ForeArm')).length
    reach = HANDS[side] - shoulder
    d = min(reach.length, (upper + fore) * 0.995)
    axis = reach.normalized()
    pole = Vector((s * 0.75, 0.35, -0.55))
    pole = (pole - axis * pole.dot(axis)).normalized()
    along = (upper * upper - fore * fore + d * d) / (2 * d)
    out = math.sqrt(max(0.0, upper * upper - along * along))
    elbow = shoulder + axis * along + pole * out
    aim(f'{side}Arm', f'{side}ForeArm', elbow - shoulder)
    aim(f'{side}ForeArm', f'{side}Hand', (shoulder + axis * d) - elbow)
    aim(f'{side}Hand', f'{side}HandMiddle1', (-s * 0.08, -1.0, -0.12))
    # roll the palm to face the keys (knuckle line level)
    hand_dir = (head(f'{side}HandMiddle1') - head(f'{side}Hand')).normalized()
    across = head(f'{side}HandIndex1') - head(f'{side}HandPinky1')
    across = (across - hand_dir * across.dot(hand_dir)).normalized()
    want = Vector((-s, 0, 0))
    want = (want - hand_dir * want.dot(hand_dir)).normalized()
    angle = math.atan2(hand_dir.dot(across.cross(want)), across.dot(want))
    turn(f'{side}Hand', Quaternion(hand_dir, angle))
    # relaxed, slightly curled fingers
    curl_axis = head(f'{side}HandIndex1') - head(f'{side}HandPinky1')
    curl_axis.normalize()
    for finger in ('Index', 'Middle', 'Ring', 'Pinky'):
        for k, amount in ((1, 14), (2, 18), (3, 12)):
            tip = head(f'{side}Hand{finger}{k + 1}') - head(f'{side}Hand{finger}{k}')
            sign = 1 if (Quaternion(curl_axis, 0.1) @ tip).z < tip.z else -1
            turn(f'{side}Hand{finger}{k}', Quaternion(curl_axis, sign * math.radians(amount)))

# typing and breathing, a 4 second loop
FPS, END = 24, 96
scene.render.fps = FPS
scene.frame_start, scene.frame_end = 1, END + 1
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'
base = {pb.name: pb.rotation_quaternion.copy() for pb in arm.pose.bones}
base_loc = bone('Hips').location.copy()


def key(pb, frame, extra=None):
    pb.rotation_quaternion = base[pb.name] @ extra if extra else base[pb.name]
    pb.keyframe_insert('rotation_quaternion', frame=frame)


for pb in arm.pose.bones:
    key(pb, 1)
    key(pb, END + 1)
bone('Hips').location = base_loc
bone('Hips').keyframe_insert('location', frame=1)
for frame, deg in ((25, -0.9), (49, 0), (73, -0.9)):
    key(bone('Spine1'), frame, Quaternion((1, 0, 0), math.radians(deg)))
key(bone('Spine1'), 49)
taps = [('Left', 'Index', 6), ('Right', 'Middle', 11), ('Left', 'Ring', 17), ('Right', 'Index', 22), ('Left', 'Middle', 34),
        ('Right', 'Ring', 39), ('Right', 'Index', 52), ('Left', 'Index', 57), ('Right', 'Middle', 63), ('Left', 'Pinky', 76), ('Right', 'Index', 82), ('Left', 'Middle', 88)]
for side, finger, f in taps:
    pb = bone(f'{side}Hand{finger}1')
    key(pb, f - 3)
    key(pb, f, Quaternion((1, 0, 0), math.radians(13)))
    key(pb, f + 3)

# the page's cursor-follow looks for these two names
bone('Head').name = 'head'
bone('Neck').name = 'neck_01'

# charcoal jumper instead of the blue school one
for mat in bpy.data.materials:
    if mat.name.startswith('Wolf3D_Outfit_Top') and mat.use_nodes:
        bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        link = bsdf.inputs['Base Color'].links
        if not link or link[0].from_node.type != 'TEX_IMAGE':
            continue
        img = link[0].from_node.image
        px = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)
        rgb = px[:, :3]
        blue = (rgb[:, 2] > rgb[:, 0] * 1.12) & (rgb[:, 2] > 0.08)          # leave the white collar and cuffs
        lum = rgb @ np.array([0.3, 0.55, 0.15], dtype=np.float32)
        rgb[blue] = lum[blue, None] * np.array([0.78, 0.80, 0.86], dtype=np.float32)
        img.pixels = px.ravel().tolist()
        img.pack()

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_animations=True,
                          export_animation_mode='ACTIVE_ACTIONS', export_force_sampling=True, export_image_format='AUTO')
print('EXPORTED|', OUT, os.path.getsize(OUT))

# fit check: render him with the real chair, desk and laptop around him
if '--check' in sys.argv:
    scene.frame_set(1)
    def local(w):
        return Vector((-(w[0] + 0.86), -(w[1] - 0.68), w[2]))
    for path, world, rot in (('walnut_chair/walnut_chair.glb', (-0.86, 0.66, 0), 180), ('desk_chair/desk.glb', (-0.95, 1.29, 0), 0), ('laptop/laptop.glb', (-0.8, 1.24, 0.75), 0)):
        before = set(scene.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'objects', path))
        new = [o for o in scene.objects if o not in before]
        group = bpy.data.objects.new('g', None)
        scene.collection.objects.link(group)
        for o in new:
            if o.parent is None:
                o.parent = group
        group.location = local(world)
        group.rotation_euler.z = math.radians(rot + 180)
    cam = bpy.data.cameras.new('c'); cam.lens = 45
    co = bpy.data.objects.new('c', cam); scene.collection.objects.link(co); scene.camera = co
    scene.render.engine = 'BLENDER_WORKBENCH'; scene.display.shading.light = 'STUDIO'; scene.display.shading.color_type = 'TEXTURE'
    scene.render.resolution_x = scene.render.resolution_y = 500
    out = sys.argv[sys.argv.index('--check') + 1]
    target = Vector((0, -0.22, 0.75))
    for name, pos in (('side', (2.6, -0.3, 1.0)), ('back', (0.55, 1.9, 1.75)), ('front', (-1.3, -1.9, 1.5))):
        co.location = Vector(pos); co.rotation_euler = (target - co.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = f'{out}/person_{name}.png'
        bpy.ops.render.render(write_still=True)
