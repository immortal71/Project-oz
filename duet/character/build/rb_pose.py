import bpy, sys, math
from mathutils import Vector, Matrix, Quaternion
OUT = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '/home/user/work/char23/rb_posed.glb'
FRAME = 1
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
# --- reference rig (old avatar) ---
bpy.ops.import_scene.gltf(filepath='/home/user/work/char23/figure3_old.glb')
ref_objs = set(bpy.context.scene.objects)
ref = [o for o in ref_objs if o.type=='ARMATURE'][0]
if ref.animation_data and ref.animation_data.action is None and bpy.data.actions:
    ref.animation_data.action = bpy.data.actions[0]
bpy.context.scene.frame_set(FRAME)
bpy.context.view_layer.update()
def key(n): return n.split('_')[0].lower() if not n.lower().startswith('headtop') else 'headtop'
RJ, RR, RRest = {}, {}, {}
for pb in ref.pose.bones:
    k = pb.name.rsplit('_',1)[0].lower() if pb.name.rsplit('_',1)[-1].isdigit() else pb.name.lower()
    RJ[k] = ref.matrix_world @ pb.head
    RR[k] = (ref.matrix_world @ pb.matrix).to_quaternion()
    RRest[k] = (ref.matrix_world @ pb.bone.matrix_local).to_quaternion()
print('REF bones', sorted(RJ.keys()))
# the room turns this model by 148 deg (180 minus a -32 deg tweak); turn the reference 32 deg so he faces the desk squarely
TURN = Quaternion((0,0,1), math.radians(32))
for k in list(RJ): RJ[k] = TURN @ RJ[k]; RR[k] = TURN @ RR[k]
def room2file(x,y,z):
    a = math.radians(-148); px, py = x+0.86, y-0.55
    return Vector((px*math.cos(a) - py*math.sin(a), px*math.sin(a) + py*math.cos(a), z))
# --- rocketbox ---
before = set(bpy.context.scene.objects)
bpy.ops.import_scene.fbx(filepath='/home/user/work/dl_rocketbox/repo/Assets/Avatars/Adults/Male_Adult_17/Export/Male_Adult_17.fbx', automatic_bone_orientation=False)
new = set(bpy.context.scene.objects) - before
arm = [o for o in new if o.type=='ARMATURE'][0]
meshes = [o for o in new if o.type=='MESH']
print('RB meshes', [(m.name, len(m.data.vertices)) for m in meshes])
def B(n): return arm.pose.bones.get('Bip01 '+n)
def rest_head(n): return arm.matrix_world @ arm.data.bones['Bip01 '+n].head_local
# overall scale from leg length
rb_leg = (rest_head('L Calf')-rest_head('L Thigh')).length + (rest_head('L Foot')-rest_head('L Calf')).length
ref_leg = (RJ['leftleg']-RJ['leftupleg']).length + (RJ['leftfoot']-RJ['leftleg']).length
s = ref_leg/rb_leg
print('leg rb', rb_leg, 'ref', ref_leg, 'scale', s)
arm.scale = arm.scale * s
bpy.context.view_layer.update()
# mapping: RB bone -> ('swing', refStart, refEnd) or ('delta', refBone)
M = {
 'Pelvis': ('delta','hips'), 'Spine': ('delta','spine'), 'Spine1': ('delta','spine1'), 'Spine2': ('delta','spine2'),
 'Neck': ('delta','neck'), 'Head': ('delta','head'),
}
for S,R_ in (('L','left'),('R','right')):
    M[f'{S} Clavicle'] = ('swing', R_+'shoulder', R_+'arm')
    M[f'{S} UpperArm'] = ('swing', R_+'arm', R_+'forearm')
    M[f'{S} Forearm'] = ('swing', R_+'forearm', R_+'hand')
    M[f'{S} Hand'] = ('hand', R_)
    M[f'{S} Thigh'] = ('swing', R_+'upleg', R_+'leg')
    M[f'{S} Calf'] = ('swing', R_+'leg', R_+'foot')
    M[f'{S} Foot'] = ('swing', R_+'foot', R_+'toebase')
    for fi,fn in enumerate(['thumb','index','middle','ring','pinky']):
        for seg,suf in enumerate(['', '1', '2']):
            M[f'{S} Finger{fi}{suf}'] = ('curl', fi, seg)
missing = sorted({v[1] for v in M.values() if v[0] in ('swing','delta')} | {v[2] for v in M.values() if v[0]=='swing'})
print('missing ref joints', [m for m in missing if m not in RJ])
Y = Vector((0,1,0))
CH = {}
for S in 'LR':
    CH.update({f'{S} Clavicle':f'{S} UpperArm', f'{S} UpperArm':f'{S} Forearm', f'{S} Forearm':f'{S} Hand', f'{S} Thigh':f'{S} Calf', f'{S} Calf':f'{S} Foot', f'{S} Foot':f'{S} Toe0'})
    for fi in range(5):
        CH[f'{S} Finger{fi}'] = f'{S} Finger{fi}1'; CH[f'{S} Finger{fi}1'] = f'{S} Finger{fi}2'
def rest_dir(short):
    if short in CH: return (rest_head(CH[short]) - rest_head(short)).normalized()
    if short[-1]=='2' and 'Finger' in short:  # last segment: continue previous segment
        prev = short[:-1]+'1'
        return (rest_head(short) - rest_head(prev)).normalized()
    b = arm.data.bones['Bip01 '+short]; return (arm.matrix_world.to_3x3() @ (b.tail_local-b.head_local)).normalized()
delta = {}
def world_rest(bn):
    return arm.matrix_world @ arm.data.bones[bn].matrix_local
order = [b.name for b in sorted(arm.data.bones, key=lambda b: len(b.parent_recursive))]
def parent_delta(bone):
    p = bone.parent
    while p is not None:
        if p.name in delta: return delta[p.name]
        p = p.parent
    return Quaternion()
def fk_head(bn):
    b = arm.data.bones[bn]; par = b.parent
    if par is None or par.name not in P:
        return arm.matrix_world @ arm.pose.bones[bn].head
    rel = par.matrix_local.inverted() @ b.matrix_local
    return arm.matrix_world @ (P[par.name] @ rel).translation
P = {}
def run(pelvis_pos, ik):
    delta.clear(); P.clear()
    for pb_ in arm.pose.bones: pb_.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    for bn in order:
        short = bn.replace('Bip01 ','')
        bone = arm.data.bones[bn]
        pd = parent_delta(bone)
        rest = world_rest(bn); loc0, rot0, sc0 = rest.decompose()
        m = M.get(short)
        if m is None:
            d = pd
        elif m[0]=='delta':
            if short in PITCH: d = TURN @ Quaternion((1,0,0), math.radians(PITCH[short]))
            elif m[1] not in RR: d = pd
            else: d = RR[m[1]] @ RRest[m[1]].inverted()
            if short in LEAN: d = Quaternion(TURN @ Vector((1,0,0)), math.radians(LEAN[short])) @ d
        elif m[0]=='swing':
            if m[1] not in RJ or m[2] not in RJ: d = pd
            else:
                cur = pd @ rest_dir(short)
                tgt = (RJ[m[2]]-RJ[m[1]]).normalized()
                if ik and short[2:] in ('UpperArm','Forearm'):
                    S_, R_ = short[0], ('left' if short[0]=='L' else 'right')
                    if short[2:]=='UpperArm':
                        Sp = fk_head(bn)
                        la = (rest_head(S_+' Forearm')-rest_head(S_+' UpperArm')).length
                        lb = (rest_head(S_+' Hand')-rest_head(S_+' Forearm')).length
                        T = RJ[R_+'hand']; d_ = max(min((T-Sp).length, la+lb-1e-4), abs(la-lb)+1e-4)
                        u = (T-Sp).normalized(); along = (la*la-lb*lb+d_*d_)/(2*d_); hh = math.sqrt(max(la*la-along*along,0))
                        v = (RJ[R_+'forearm']-Sp); v = (v - u*v.dot(u)).normalized()
                        ELB[S_] = Sp + u*along + v*hh
                        if ik: print('IKDBG', S_, round(la,3), round(lb,3), round((T-Sp).length,3)); SPR[S_]=Sp.copy()
                        tgt = (ELB[S_]-Sp).normalized()
                    else:
                        tgt = (RJ[R_+'hand']-ELB[S_]).normalized()
                d = cur.rotation_difference(tgt) @ pd
        elif m[0]=='curl':
            S = short[0]; fi, seg = m[1], m[2]
            ang = (CURL_T if fi==0 else CURL)[seg]
            d = Quaternion(HSIDE[S], math.radians(ang*CSIGN[S])) @ pd
        elif m[0]=='hand':
            S = 'L' if m[1]=='left' else 'R'
            # keep wrist straight, then roll so the palm faces the desk
            q = pd
            side = (q @ (rest_head(f'{S} Finger1') - rest_head(f'{S} Finger4'))).normalized()
            fwd = (q @ (rest_head(f'{S} Finger2') - rest_head(f'{S} Hand'))).normalized()
            palm = fwd.cross(side) if S=='L' else side.cross(fwd)
            # roll about fwd so palm normal points down (-Z)
            want = Vector((0,0,-1)); want = (want - fwd*want.dot(fwd)).normalized()
            pn = (palm - fwd*palm.dot(fwd)).normalized()
            roll = pn.rotation_difference(want)
            # tilt wrist down a little toward the keys
            q = roll @ q
            # yaw about vertical so the fingers run along the keyboard
            f2 = (q @ (rest_head(f'{S} Finger2') - rest_head(f'{S} Hand'))); f2.z = 0; f2.normalize()
            kf = KEYFWD.copy(); kf.z = 0; kf.normalize()
            q = f2.rotation_difference(kf) @ q
            side2 = (q @ (rest_head(f'{S} Finger1') - rest_head(f'{S} Finger4'))).normalized()
            d = Quaternion(side2, math.radians(HAND_TILT[S])) @ q
            HSIDE[S] = side2
        delta[bn] = d
        pb = arm.pose.bones[bn]
        cur_head = fk_head(bn) if short!='Pelvis' else pelvis_pos
        want = Matrix.LocRotScale(cur_head, d @ rot0, sc0)
        P[bn] = arm.matrix_world.inverted() @ want
    for bn in order:
        b = arm.data.bones[bn]; pb = arm.pose.bones[bn]
        if b.parent is None: pb.matrix_basis = b.matrix_local.inverted() @ P[bn]
        else: pb.matrix_basis = (b.parent.matrix_local.inverted() @ b.matrix_local).inverted() @ P[b.parent.name].inverted() @ P[bn]
    bpy.context.view_layer.update()
RJ['lefthand'] = room2file(-0.852, 1.150, 0.800); RJ['righthand'] = room2file(-0.700, 1.225, 0.800)
RJ['leftforearm'] = room2file(-1.06, 0.92, 0.80); RJ['rightforearm'] = room2file(-0.52, 1.00, 0.80)
a_ = math.radians(-148); KEYFWD = Vector((-0.438*math.cos(a_) - 0.899*math.sin(a_), -0.438*math.sin(a_) + 0.899*math.cos(a_), 0))
LEAN = {'Spine': 4.0, 'Spine1': 7.0, 'Spine2': 10.0}
ELB = {}
SPR = {}
HIP_Y = 0.63
SEAT_Z = 0.452
HSIDE = {}
HAND_TILT = {'L': 0, 'R': -14}
CURL = (8, 14, 10)
CURL_T = (0, 6, 8)
CSIGN = {'L': 1, 'R': 1}
PITCH = {'Neck': 24.0, 'Head': 14.0}
run(RJ['hips'], False)
def posed(n): return arm.matrix_world @ arm.pose.bones['Bip01 '+n].head
rb_hc = (posed('L Thigh')+posed('R Thigh'))/2; ref_hc = (RJ['leftupleg']+RJ['rightupleg'])/2
ref_hc = room2file(-0.86, HIP_Y, ref_hc.z)
shift = ref_hc - rb_hc
run(RJ['hips']+shift, True)
def butt_min():
    dg = bpy.context.evaluated_depsgraph_get(); me_o = meshes[0].evaluated_get(dg); me = me_o.to_mesh()
    hc = (posed('L Thigh')+posed('R Thigh'))/2; mw = meshes[0].matrix_world
    zs = [ (mw @ v.co).z for v in me.vertices if ((mw @ v.co).xy - hc.xy).length < 0.13 and (mw @ v.co).z < hc.z ]
    me_o.to_mesh_clear(); return min(zs), hc
bm, hc_ = butt_min(); print('BUTT', round(bm,3), 'hipz', round(hc_.z,3))
shift.z += (SEAT_Z - bm)
run(RJ['hips']+shift, True)
bm, hc_ = butt_min(); print('BUTT2', round(bm,3), 'hipz', round(hc_.z,3))
import json
rep = {}
for a,b in (('L Hand','lefthand'),('R Hand','righthand'),('L Foot','leftfoot'),('R Foot','rightfoot'),('Head','head'),('L Forearm','leftforearm')):
    rep[a] = round((posed(a)-RJ[b]).length,3)
print('ERR', json.dumps(rep))
print('angle hips delta', math.degrees(delta['Bip01 Pelvis'].angle))
bpy.ops.wm.save_as_mainfile(filepath='/home/user/work/char23/rb_posed.blend')
for k in ['Bip01 Pelvis','Bip01 Spine','Bip01 Spine1','Bip01 Spine2','Bip01 Neck','Bip01 Head']:
    q = delta[k]; e = q.to_euler('XYZ')
    print('DELTA', k, round(math.degrees(q.angle),1), [round(math.degrees(a),1) for a in e])
# head facing: rb head rest forward taken as -Y world? report posed head bone axes
hb = arm.pose.bones['Bip01 Head']; Mh = (arm.matrix_world @ hb.matrix).to_3x3().normalized()
Mr = (arm.matrix_world @ hb.bone.matrix_local).to_3x3().normalized()
print('HEAD rest axes', [tuple(round(x,2) for x in Mr.col[i]) for i in range(3)])
print('HEAD pose axes', [tuple(round(x,2) for x in Mh.col[i]) for i in range(3)])
for k in ['head','neck','spine2']:
    print('REF', k, 'rest', [tuple(round(x,2) for x in RRest[k].to_matrix().col[i]) for i in range(3)], 'pose', [tuple(round(x,2) for x in RR[k].to_matrix().col[i]) for i in range(3)])
def tipz(S):
    return [round((arm.matrix_world @ arm.pose.bones[f'Bip01 {S} Finger2{x}'].head).z,3) for x in ('','1','2')] + [round((arm.matrix_world @ arm.pose.bones[f'Bip01 {S} Hand'].head).z,3)]
print('TIPZ L', tipz('L'), 'R', tipz('R'))
def palmz(S):
    pb = arm.pose.bones
    a = arm.matrix_world @ pb[f'Bip01 {S} Finger1'].head; b = arm.matrix_world @ pb[f'Bip01 {S} Finger4'].head; h = arm.matrix_world @ pb[f'Bip01 {S} Hand'].head
    return tuple(round(x,3) for x in (a-h).cross(b-h).normalized())
print('PALMN L', palmz('L'), 'R', palmz('R'))
for S in 'LR':
    pb=arm.pose.bones
    u=arm.matrix_world@pb[f'Bip01 {S} UpperArm'].head; f=arm.matrix_world@pb[f'Bip01 {S} Forearm'].head; h=arm.matrix_world@pb[f'Bip01 {S} Hand'].head
    print('CHAIN', S, round((f-u).length,3), round((h-f).length,3), 'elbow-vs-ELB', round((f-ELB[S]).length,3))
for S in 'LR':
    print('SPDBG', S, round((arm.matrix_world@arm.pose.bones[f'Bip01 {S} UpperArm'].head - SPR[S]).length,3), 'clav', [ (round((arm.matrix_world@arm.pose.bones[f'Bip01 {S} Clavicle'].head).z,3)) ])
    print('PARENT', arm.data.bones[f'Bip01 {S} UpperArm'].parent.name, arm.data.bones[f'Bip01 {S} UpperArm'].use_connect, arm.data.bones[f'Bip01 {S} Forearm'].parent.name)
