"""Build figure.glb: Microsoft Rocketbox Male_Adult_17, re-textured to the room palette,
smoothed, posed seated at a desk typing, pose applied as the new rest pose.

Run (Blender 5.x as a Python module):
    python build.py --src <Rocketbox>/Assets/Avatars/Adults/Male_Adult_17 --out <this folder> [--norender]

Coordinates while building: Blender +Z up, the figure faces -Y. The glTF export turns that into
Y up, front +Z. Origin = floor point under the hip joints (centre of the chair seat).
"""
import bpy, bmesh, os, sys, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
def arg(name, default=None):
    return args[args.index(name) + 1] if name in args else default
SRC = os.path.abspath(arg('--src'))
OUT = os.path.abspath(arg('--out', os.path.dirname(os.path.abspath(__file__))))
NORENDER = '--norender' in args
TEX = os.path.join(OUT, 'work_tex')
os.makedirs(TEX, exist_ok=True)

HIP_Z = 0.55          # hip joint height above the floor (seat top about 0.45)
WRIST = Vector((0.125, -0.42, 0.805))   # left wrist target (right is mirrored in x)
TIP_Z = 0.785         # middle fingertip height (keys on a laptop on a 0.75 m desk)

# ---------------------------------------------------------------- import
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(SRC, 'Export', 'Male_Adult_17.fbx'))
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
mesh = [o for o in bpy.data.objects if o.type == 'MESH'][0]
for o in bpy.data.objects:
    o.select_set(o in (arm, mesh))
bpy.context.view_layer.objects.active = arm
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
arm.name, arm.data.name = 'figure_rig', 'figure_rig'
mesh.name, mesh.data.name = 'figure_body', 'figure_body'

# ---------------------------------------------------------------- textures
def load(name):
    im = bpy.data.images.load(os.path.join(SRC, 'Textures', f'm022_{name}.tga'))
    w, h = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    return im, px

def save(px, name, size, srgb=True):
    h, w = px.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=False)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    im.pixels[:] = px.ravel()
    if size != w:
        im.scale(size, size)
    im.filepath_raw = os.path.join(TEX, name + '.png'); im.file_format = 'PNG'; im.save()
    return im

def smooth(m, r=2):
    # cheap box blur of a mask so recolour edges stay soft
    k = np.ones(2 * r + 1, dtype=np.float32) / (2 * r + 1)
    m = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 0, m)
    return np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 1, m)

_, bc = load('body_color')
r, g, b = bc[..., 0], bc[..., 1], bc[..., 2]
v = bc[..., :3].max(-1)
H, W = r.shape
yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W]).reshape(2, 1, 1)
yt = 1.0 - yy   # bpy pixels start at the bottom row; yt = 0 at the top of the atlas
# 1) royal blue panels -> navy
blue = np.clip((b - np.maximum(r, g) * 1.25) * 6.0, 0, 1) * (v > 0.08)
blue = smooth(blue)
navy = np.array([0.105, 0.145, 0.255], np.float32)
nv = navy[None, None, :] * np.clip(v / 0.60, 0.25, 1.5)[..., None]
bc[..., :3] = bc[..., :3] * (1 - blue[..., None]) + nv * blue[..., None]
# 2) light grey chest/back panel -> warm oat (torso strip of the atlas only, not the sneakers)
sat = (bc[..., :3].max(-1) - bc[..., :3].min(-1))
torso = ((xx > 0.31) & (xx < 0.69) & (yt < 0.80)).astype(np.float32)
light = np.clip((v - 0.45) * 5, 0, 1) * np.clip((0.12 - sat) * 12, 0, 1) * torso
light = smooth(light)
oat = np.array([0.93, 0.87, 0.76], np.float32)
bc[..., :3] = bc[..., :3] * (1 - light[..., None]) + (bc[..., :3] * oat[None, None, :]) * light[..., None]
# 3) remove the made-up brand print on the chest stripe (fill with the stripe's own colour)
box = (xx > 0.518) & (xx < 0.566) & (yt > 0.494) & (yt < 0.522)
vv = bc[..., :3].max(-1)
dark = box & (vv < 0.075) & (blue < 0.2)
fill = np.median(bc[dark][:, :3], axis=0)
logo = smooth((box & (blue < 0.15)).astype(np.float32), 4) * (blue < 0.3)
noise = (np.random.default_rng(3).random(bc.shape[:2]).astype(np.float32) - 0.5) * 0.012
bc[..., :3] = bc[..., :3] * (1 - logo[..., None]) + (fill[None, None, :] + noise[..., None]) * logo[..., None]
body_col = save(bc, 'body_color', 2048)

_, hc = load('head_color')
head_col = save(hc, 'head_color', 2048)
_, hn = load('head_normal'); head_nrm = save(hn, 'head_normal', 2048, srgb=False)
_, bn = load('body_normal'); body_nrm = save(bn, 'body_normal', 2048, srgb=False)

def rough_from_spec(name, lo, hi, gain):
    _, sp = load(name)
    s = sp[..., :3].mean(-1)
    rr = np.clip(hi - gain * s, lo, hi)
    out = np.stack([rr, rr, rr, np.ones_like(rr)], -1)
    return out
hr = rough_from_spec('head_specular', 0.42, 0.78, 1.3)
head_rgh = save(hr, 'head_roughness', 1024, srgb=False)
br = rough_from_spec('body_specular', 0.45, 0.93, 1.6)
body_rgh = save(br, 'body_roughness', 1024, srgb=False)

def material(mat, col, nrm, rgh, sheen=0.0):
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bs.outputs[0], out.inputs[0])
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = col; nt.links.new(t.outputs[0], bs.inputs['Base Color'])
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = rgh; nt.links.new(t.outputs[0], bs.inputs['Roughness'])
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = nrm
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
    bs.inputs['Specular IOR Level'].default_value = 0.45
    if sheen:
        bs.inputs['Sheen Weight'].default_value = sheen
for m in mesh.data.materials:
    if m.name.endswith('_head'):
        m.name = 'M_figure_head'; material(m, head_col, head_nrm, head_rgh)
    else:
        m.name = 'M_figure_body'; material(m, body_col, body_nrm, body_rgh)

# ---------------------------------------------------------------- smoothing (subdivide once)
bpy.context.view_layer.objects.active = mesh
for o in bpy.data.objects: o.select_set(o == mesh)
bpy.ops.object.mode_set(mode='EDIT')
bm = bmesh.from_edit_mesh(mesh.data)
# keep UV seams / sharp material borders as they are; join triangle pairs so the subdivision is clean
bmesh.ops.join_triangles(bm, faces=bm.faces[:], angle_face_threshold=math.radians(40),
                         angle_shape_threshold=math.radians(40), cmp_uvs=True, cmp_materials=True)
bmesh.update_edit_mesh(mesh.data)
bpy.ops.object.mode_set(mode='OBJECT')
sub = mesh.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
sub.uv_smooth = 'PRESERVE_BOUNDARIES'; sub.boundary_smooth = 'PRESERVE_CORNERS'
bpy.ops.object.modifier_move_to_index(modifier='sub', index=0)
bpy.ops.object.modifier_apply(modifier='sub')
for p in mesh.data.polygons: p.use_smooth = True

# ---------------------------------------------------------------- pose helpers
P = arm.pose.bones
def UPD(): bpy.context.view_layer.update()
def head(n): return arm.matrix_world @ P[n].head
def rot_world(n, axis, ang, pivot=None):
    pb = P[n]; pv = pivot if pivot is not None else pb.head.copy()
    R = Matrix.Rotation(ang, 4, Vector(axis).normalized())
    pb.matrix = Matrix.Translation(pv) @ R @ Matrix.Translation(-pv) @ pb.matrix; UPD()
def rot_q(n, q, pivot=None):
    pb = P[n]; pv = pivot if pivot is not None else pb.head.copy()
    pb.matrix = Matrix.Translation(pv) @ q.to_matrix().to_4x4() @ Matrix.Translation(-pv) @ pb.matrix; UPD()
def aim(n, child, target):
    cur = head(child) - head(n); want = Vector(target) - head(n)
    rot_q(n, cur.rotation_difference(want))
def two_bone(b1, b2, b3, target, pole):
    S, E, Wr = head(b1), head(b2), head(b3)
    a, c = (E - S).length, (Wr - E).length
    T = Vector(target); d = min((T - S).length, a + c - 1e-4)
    u = (T - S).normalized()
    pv = Vector(pole).normalized(); v = (pv - u * pv.dot(u)).normalized()
    ca = (a * a + d * d - c * c) / (2 * a * d); sa = math.sqrt(max(0.0, 1 - ca * ca))
    elbow = S + u * a * ca + v * a * sa
    aim(b1, b2, elbow); aim(b2, b3, S + u * d)

def reset(names):
    for n in names:
        P[n].matrix_basis = Matrix.Identity(4)
    UPD()

# ---------------------------------------------------------------- body: hips, spine, head
for pb in P:
    pb.rotation_mode = 'QUATERNION'
hipmid = (head('Bip01 L Thigh') + head('Bip01 R Thigh')) / 2
P['Bip01 Pelvis'].matrix = Matrix.Translation(Vector((0, 0, HIP_Z)) - hipmid) @ P['Bip01 Pelvis'].matrix; UPD()
X = (1, 0, 0)
rot_world('Bip01 Spine', X, math.radians(4))     # forward is +angle about +X
rot_world('Bip01 Spine1', X, math.radians(7))
rot_world('Bip01 Spine2', X, math.radians(6))
rot_world('Bip01 Neck', X, math.radians(-4))     # chin back up a little after the rounded back
rot_world('Bip01 Head', X, math.radians(9))      # looking down at the screen
rot_world('Bip01 Head', (0, 0, 1), math.radians(-3))
rot_world('Bip01 L Clavicle', X, math.radians(5)); rot_world('Bip01 R Clavicle', X, math.radians(5))

# ---------------------------------------------------------------- legs
for s, sx in (('L', 1), ('R', -1)):
    foot_rest = P[f'Bip01 {s} Foot'].matrix.copy()
    th = head(f'Bip01 {s} Thigh')
    knee_out = Vector((sx * 0.125, -0.41, 0.52))
    ankle = Vector((sx * 0.135, -0.47, 0.105))
    two_bone(f'Bip01 {s} Thigh', f'Bip01 {s} Calf', f'Bip01 {s} Foot', ankle, (sx * 0.15, -1.0, 0.6))
    # foot flat again (rest orientation), heel under the knee-ish, toes slightly out
    fm = P[f'Bip01 {s} Foot'].matrix
    m = foot_rest.to_3x3().to_4x4(); m.translation = fm.translation
    P[f'Bip01 {s} Foot'].matrix = Matrix.Translation(m.translation) @ Matrix.Rotation(math.radians(-sx * 8), 4, 'Z') @ Matrix.Translation(-m.translation) @ m
    UPD()

# ---------------------------------------------------------------- arms, hands, fingers
FING = [[f'Bip01 {{s}} Finger{i}', f'Bip01 {{s}} Finger{i}1', f'Bip01 {{s}} Finger{i}2'] for i in range(5)]
def fingers(s): return [[n.format(s=s) for n in ch] for ch in FING]
def frame(F, N):
    F = F.normalized(); N = (N - F * N.dot(F)).normalized(); Y = N.cross(F)
    return Matrix((F, Y, N)).transposed()
def tip(s, i=2):
    ch = fingers(s)[i]
    a, b = head(ch[1]), head(ch[2])
    return b + (b - a).normalized() * 0.021

def pose_arm(s, sx, wrist):
    names = [f'Bip01 {s} UpperArm', f'Bip01 {s} Forearm', f'Bip01 {s} Hand'] + sum(fingers(s), [])
    reset(names)
    two_bone(f'Bip01 {s} UpperArm', f'Bip01 {s} Forearm', f'Bip01 {s} Hand', wrist, (sx * 0.55, 0.35, -1.0))
    # hand frame from the current finger bases
    hand = f'Bip01 {s} Hand'; ch = fingers(s)
    F = head(ch[2][0]) - head(hand)
    L = head(ch[1][0]) - head(ch[4][0])
    N = F.cross(L) * sx            # palm normal
    want_F = Vector((-sx * 0.16, -1.0, 0.03))
    want_N = Vector((sx * 0.30, 0.0, -1.0))
    q = (frame(want_F, want_N) @ frame(F, N).inverted()).to_quaternion()
    # put a third of the hand's twist into the forearm so the wrist skin does not pinch
    fa = (head(hand) - head(f'Bip01 {s} Forearm')).normalized()
    sw_axis = Vector(q.axis); tw = Quaternion(fa, q.angle * sw_axis.dot(fa) * 0.35)
    rot_q(f'Bip01 {s} Forearm', tw)
    F = head(ch[2][0]) - head(hand); L = head(ch[1][0]) - head(ch[4][0]); N = F.cross(L) * sx
    q = (frame(want_F, want_N) @ frame(F, N).inverted()).to_quaternion()
    rot_q(hand, q)
    # finger curl about the knuckle axis, per-finger angles (MCP, PIP, DIP) with a little variation
    F = (head(ch[2][0]) - head(hand)).normalized(); L = head(ch[1][0]) - head(ch[4][0]); N = F.cross(L) * sx
    ax = F.cross(N).normalized()
    curls = {1: (8, 26, 12), 2: (11, 30, 14), 3: (14, 32, 14), 4: (18, 32, 12)}
    jit = {'L': (0, 3, -2, 4, 2), 'R': (0, -2, 3, 1, -3)}[s]
    for i, angs in curls.items():
        for k, n in enumerate(ch[i]):
            rot_world(n, ax, math.radians(angs[k] + (jit[i] if k == 0 else 0)))
    # thumb: lies along the space bar side of the index, gently bent
    for k, n in enumerate(ch[0]):
        rot_world(n, ax, math.radians((4, 10, 8)[k]))
    rot_world(ch[0][0], N, math.radians(-sx * 10))

for s, sx in (('L', 1), ('R', -1)):
    w = Vector((sx * WRIST.x, WRIST.y, WRIST.z))
    for it in range(3):      # move the wrist so the middle fingertip lands on the key row
        pose_arm(s, sx, w)
        t = tip(s)
        w = w + Vector((0, -0.555 - t.y, TIP_Z - t.z)) * 0.8
    pose_arm(s, sx, w)
    print(s, 'wrist', [round(c, 3) for c in head(f'Bip01 {s} Hand')], 'middle tip', [round(c, 3) for c in tip(s)])

# ---------------------------------------------------------------- bake pose into rest
bpy.ops.object.select_all(action='DESELECT')
mesh.select_set(True); bpy.context.view_layer.objects.active = mesh
amod = [m for m in mesh.modifiers if m.type == 'ARMATURE'][0]
bpy.ops.object.modifier_apply(modifier=amod.name)
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
am = mesh.modifiers.new('rig', 'ARMATURE'); am.object = arm
mesh.parent = arm

# ---------------------------------------------------------------- small typing loop (2 s)
act = bpy.data.actions.new('Typing'); arm.animation_data_create(); arm.animation_data.action = act
for pb in P:
    pb.rotation_mode = 'QUATERNION'; pb.matrix_basis = Matrix.Identity(4)
UPD()
def local_q(n, axis_world, ang):
    R = (arm.matrix_world @ arm.data.bones[n].matrix_local).to_quaternion()
    return R.inverted() @ Quaternion(Vector(axis_world).normalized(), ang) @ R
FR = 48
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, FR; sc.render.fps = 24
for s, sx in (('L', 1), ('R', -1)):
    ch = fingers(s)
    hand = f'Bip01 {s} Hand'
    F = (head(ch[2][0]) - head(hand)).normalized(); L = head(ch[1][0]) - head(ch[4][0]); N = F.cross(L) * sx
    ax = F.cross(N).normalized()
    order = [1, 3, 2, 4] if s == 'L' else [2, 1, 4, 3]
    for j, i in enumerate(order):
        n = ch[i][0]; pb = P[n]
        t0 = 1 + j * 11 + (5 if s == 'R' else 0)
        for f, ang in ((1, 0), (t0, 0), (t0 + 3, -9), (t0 + 6, 0), (FR, 0)):
            pb.rotation_quaternion = local_q(n, ax, math.radians(ang)); pb.keyframe_insert('rotation_quaternion', frame=min(f, FR))
for n, amp in (('Bip01 Spine1', 1.2), ('Bip01 Spine2', 0.8)):
    pb = P[n]
    for f in (1, 25, 48):
        a = amp if f == 25 else 0
        pb.rotation_quaternion = local_q(n, X, math.radians(-a)); pb.keyframe_insert('rotation_quaternion', frame=f)
for pb in P:
    pb.matrix_basis = Matrix.Identity(4)
sc.frame_set(1)

# ---------------------------------------------------------------- stats + export
mesh.data.calc_loop_triangles()
tris = len(mesh.data.loop_triangles)
lo = min((mesh.matrix_world @ v.co).z for v in mesh.data.vertices)
print('TRIS', tris, 'BONES', len(arm.data.bones), 'LOWEST_Z', round(lo, 4))
with open(os.path.join(OUT, 'stats.txt'), 'w') as fh:
    fh.write(f'triangles {tris}\nbones {len(arm.data.bones)}\nlowest_z {lo:.4f}\n')
    for s in 'LR':
        fh.write(f'{s} wrist {[round(c,3) for c in head(f"Bip01 {s} Hand")]} middle_tip {[round(c,3) for c in tip(s)]}\n')
    fh.write(f'hip_joints_z {HIP_Z}\n')

bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); mesh.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'figure.glb'), export_format='GLB', use_selection=True,
                          export_image_format='WEBP', export_image_quality=88, export_animations=True,
                          export_skins=True, export_yup=True, export_apply=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'work_figure.blend'))
print('EXPORTED')
