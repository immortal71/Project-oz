import bpy, sys, math, json, os
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0,'work'); import scene
CFG = json.loads(open(os.environ.get('CFG_PATH','build/cfg.json')).read())
FBX = CFG['fbx']
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
PROPS = scene.load_props()
before=set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=FBX, automatic_bone_orientation=False)
new=[o for o in bpy.data.objects if o not in before]
arm=[o for o in new if o.type=='ARMATURE'][0]; body=[o for o in new if o.type=='MESH'][0]
arm.animation_data_clear()
PHI = math.radians(CFG['phi'])            # facing, CCW from +y
arm.rotation_euler.z = math.radians(-90) + PHI - math.pi
arm.location = (0,0,0)
sc = CFG.get('scale',1.0); arm.scale = (0.01*sc,)*3
bpy.context.view_layer.update()
A = arm.matrix_world.copy(); Ainv = A.inverted(); A3 = A.to_3x3().normalized(); A3i = A3.inverted()
F = Vector((-math.sin(PHI), math.cos(PHI), 0)); UP = Vector((0,0,1)); R = F.cross(UP)
bones = arm.data.bones
def RW(n):  # rest world matrix (rotation only, normalized) and head
    b = bones['Bip01 '+n]; return (A3 @ b.matrix_local.to_3x3()).to_quaternion()
def RH(n): return A @ bones['Bip01 '+n].head_local
order = sorted(bones, key=lambda b: len(b.parent_recursive))
D = {}; POS = {}
def parent_D(b):
    p=b.parent
    return D[p.name] if p is not None else Quaternion()
def fk_head(b):
    p=b.parent
    if p is None: return POS[b.name]
    # posed parent world matrix: translation POS[p], rotation D[p]@restrot
    rel = A @ b.head_local - A @ p.head_local
    return POS[p.name] + (D[p.name] @ rel)
def setD(n, q): D['Bip01 '+n] = q
def ang(a): return math.radians(a)
def pitchQ(a): return Quaternion(R, -ang(a))   # + = lean/nod forward
def swing(cur, tgt): return cur.rotation_difference(tgt)
CH = {}
for S in 'LR':
    CH.update({f'{S} Clavicle':f'{S} UpperArm', f'{S} UpperArm':f'{S} Forearm', f'{S} Forearm':f'{S} Hand', f'{S} Thigh':f'{S} Calf', f'{S} Calf':f'{S} Foot', f'{S} Foot':f'{S} Toe0', f'{S} Hand':f'{S} Finger2'})
    for fi in range(5): CH[f'{S} Finger{fi}']=f'{S} Finger{fi}1'; CH[f'{S} Finger{fi}1']=f'{S} Finger{fi}2'
def rest_dir(short):
    if short in CH: return (RH(CH[short])-RH(short)).normalized()
    if 'Finger' in short and short[-1]=='2': return (RH(short)-RH(short[:-1]+'1')).normalized()
    b=bones['Bip01 '+short]; return (A3 @ (b.tail_local-b.head_local)).normalized()
def two_bone(S0, T, la, lb, pole):
    d = max(min((T-S0).length, la+lb-1e-4), abs(la-lb)+1e-4)
    u=(T-S0).normalized(); along=(la*la-lb*lb+d*d)/(2*d); h=math.sqrt(max(la*la-along*along,0))
    v=pole-u*pole.dot(u); v.normalize(); return S0+u*along+v*h, (T-S0).length-(la+lb)
def length(a,b): return (RH(b)-RH(a)).length
info = {}
def solve(cfg):
    D.clear(); POS.clear(); info.clear()
    hip = Vector(cfg['hip'])
    sp = cfg['spine']  # absolute pitch per bone
    for b in order:
        n=b.name; s=n.replace('Bip01 ','')
        if b.parent is None: POS[n]=hip.copy()
        else: POS[n]=fk_head(b)
        if s in sp:
            q = pitchQ(sp[s])
            if s in cfg.get('twist',{}): q = Quaternion(UP, ang(cfg['twist'][s])) @ q
            D[n]=q; continue
        if s.endswith('Clavicle'):
            S=s[0]; sg = 1 if S=='L' else -1
            q = Quaternion(UP, ang(cfg['clav_fwd'])*(-sg)) @ parent_D(b)   # protract toward F
            q = Quaternion(F, -ang(cfg['clav_drop'])*sg) @ q
            D[n]=q; continue
        if s.endswith('UpperArm') or s.endswith('Forearm'):
            S=s[0]; sg = 1 if S=='L' else -1
            W = Vector(cfg['wrist'][S])
            if s.endswith('UpperArm'):
                S0=POS[n]; la=length(S+' UpperArm',S+' Forearm'); lb=length(S+' Forearm',S+' Hand')
                pole = Vector(cfg['elbow_pole'][S])
                E,miss = two_bone(S0,W,la,lb,pole); info['elb_'+S]=E; info['miss_'+S]=miss
                cur=parent_D(b)@rest_dir(s); q=swing(cur,(E-S0).normalized())@parent_D(b)
                q = Quaternion((E-S0).normalized(), ang(cfg['uarm_twist'])*sg) @ q
                D[n]=q
            else:
                E=info['elb_'+S]; cur=parent_D(b)@rest_dir(s); dq=swing(cur,(W-E).normalized())@parent_D(b)
                D[n]=dq
            continue
        if s.endswith('Hand'):
            S=s[0]; sg = 1 if S=='L' else -1
            fwd = Vector(cfg['hand_fwd'][S]).normalized()
            thumb = R*sg   # left hand thumb points to +R, right hand to -R
            thumb = (thumb - fwd*thumb.dot(fwd)).normalized()
            # tilt (radial/ulnar) & palm roll
            fh = rest_dir(s); sh = (RH(S+' Finger1')-RH(S+' Finger4')).normalized(); sh=(sh-fh*sh.dot(fh)).normalized()
            Mr = Matrix((fh, sh, fh.cross(sh))).transposed(); Mt = Matrix((fwd, thumb, fwd.cross(thumb))).transposed()
            Qh = (Mt @ Mr.inverted()).to_quaternion()
            Qh = Quaternion(fwd, ang(cfg['palm_roll'])*sg) @ Qh
            # move forearm twist so hand needs little twist
            fa = 'Bip01 '+S+' Forearm'; axis = (POS[n]-POS[fa]).normalized()
            X = Qh @ D[fa].inverted()
            # twist part of X about axis
            v = Vector((X.x,X.y,X.z)); p = axis*v.dot(axis); tw = Quaternion((X.w,p.x,p.y,p.z)); tw.normalize()
            k = cfg['fa_twist_share']
            twk = Quaternion(axis, tw.angle*k*(1 if Vector((tw.x,tw.y,tw.z)).dot(axis)>=0 else -1))
            D[fa] = twk @ D[fa]
            D[n] = Qh; continue
        if 'Finger' in s:
            S=s[0]; fi=int(s.split('Finger')[1][0]); seg=len(s.split('Finger')[1])-1
            pq = parent_D(b)
            cur = pq @ rest_dir(s)
            down = Vector((0,0,-1)) if fi>0 else (Vector((0,0,-1))+R*(-0.0)).normalized()
            curl = cfg['curl_thumb'][seg] if fi==0 else cfg.get('curl_'+S,cfg['curl'])[fi-1][seg]
            perp = down - cur*down.dot(cur)
            if perp.length<1e-6: D[n]=pq; continue
            tgt = (cur*math.cos(ang(curl)) + perp.normalized()*math.sin(ang(curl))).normalized()
            if fi==0 and seg==0:
                spread = Vector(cfg['thumb_dir'][S]).normalized(); tgt = (tgt*0.5+spread*0.5).normalized()
            if fi>0 and seg==0:
                spr = cfg['spread'][fi-1]*(1 if S=='L' else -1)
                tgt = Quaternion(UP, ang(spr)) @ tgt
            D[n]=swing(cur,tgt)@pq; continue
        if s.endswith('Thigh') or s.endswith('Calf'):
            S=s[0]; sg = 1 if S=='L' else -1
            ank = Vector(cfg['ankle'][S])
            if s.endswith('Thigh'):
                H0=POS[n]; la=length(S+' Thigh',S+' Calf'); lb=length(S+' Calf',S+' Foot')
                pole = (F*1.0 + UP*0.3 + R*0.15*(-sg if False else 0)).normalized()
                K,miss = two_bone(H0,ank,la,lb,pole); info['knee_'+S]=K; info['lmiss_'+S]=miss
                cur=parent_D(b)@rest_dir(s); D[n]=swing(cur,(K-H0).normalized())@parent_D(b)
            else:
                K=info['knee_'+S]; cur=parent_D(b)@rest_dir(s); D[n]=swing(cur,(ank-K).normalized())@parent_D(b)
            continue
        if s.endswith('Foot'):
            S=s[0]; sg = 1 if S=='L' else -1
            D[n]=Quaternion(UP, ang(cfg['toe_out'])*(-sg)); continue
        D[n]=parent_D(b)
    # write pose
    for b in order:
        n=b.name; pb=arm.pose.bones[n]
        Mw = Matrix.Translation(POS[n]) @ (D[n] @ RW(n.replace('Bip01 ',''))).to_matrix().to_4x4() @ Matrix.Diagonal(Vector((0.01*sc,0.01*sc,0.01*sc,1)))
        Ma = Ainv @ Mw   # armature space
        if b.parent is None: basis = b.matrix_local.inverted() @ Ma
        else:
            p=b.parent; Mp = Ainv @ (Matrix.Translation(POS[p.name]) @ (D[p.name] @ RW(p.name.replace('Bip01 ',''))).to_matrix().to_4x4() @ Matrix.Diagonal(Vector((0.01*sc,0.01*sc,0.01*sc,1))))
            basis = (Mp @ (p.matrix_local.inverted() @ b.matrix_local)).inverted() @ Ma
        pb.matrix_basis = basis
    bpy.context.view_layer.update()
solve(CFG)
def bvh_of(objs):
    dg=bpy.context.evaluated_depsgraph_get(); V=[];P=[]
    for o in objs:
        if o.type!='MESH': continue
        e=o.evaluated_get(dg); me=e.to_mesh(); mw=o.matrix_world; off=len(V)
        V+=[mw@v.co for v in me.vertices]; P+=[[off+i for i in p.vertices] for p in me.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(V,P), V
def body_verts():
    dg=bpy.context.evaluated_depsgraph_get(); e=body.evaluated_get(dg); me=e.to_mesh()
    vs=[body.matrix_world@v.co for v in me.vertices]; e.to_mesh_clear(); return vs
def penetration(vs, tree, maxd=0.06):
    worst=0; cnt=0; where=None
    for v in vs:
        r=tree.find_nearest(v, maxd)
        if r[0] is None: continue
        p,nrm,i,d=r
        if (v-p).dot(nrm)<0:
            cnt+=1
            if d>worst: worst=d; where=v.copy()
    return worst,cnt,where
if __name__=='__main__' or True:
    vs=body_verts()
    print('miss', {k:round(v,3) for k,v in info.items() if 'miss' in k})
    for S in 'LR':
        print(S,'shoulder',[round(x,3) for x in POS['Bip01 '+S+' UpperArm']],'elbow',[round(x,3) for x in info['elb_'+S]],'knee',[round(x,3) for x in info['knee_'+S]])
    fing=[]
    for k in ['chair','hoodie','desk','laptop']:
        t,_=bvh_of(PROPS[k][1]); w,c,wh=penetration(vs,t)
        print('PEN',k,round(w,4),c,[round(x,3) for x in wh] if wh else None)
    print('head top', round(max(v.z for v in vs),3), 'min z', round(min(v.z for v in vs),4))
def hand_low(vs):
    out={}
    for S in 'LR':
        W=Vector(CFG['wrist'][S]); O=Vector(CFG['wrist']['R' if S=='L' else 'L']); near=[v for v in vs if (v-W).length<0.22 and (v-W).length<(v-O).length and v.y>W.y-0.02]
        lo=min(near,key=lambda v:v.z); out[S]=(round(lo.z,4),[round(x,3) for x in lo])
    return out
print('HANDLOW', hand_low(vs))
for it in range(3):
    hl=hand_low(vs); changed=False
    for S in CFG.get('auto_low','LR'):
        dz=CFG.get('low_target',{}).get(S,0.767)-hl[S][0]
        if abs(dz)>0.002: CFG['wrist'][S][2]+=dz; changed=True
    if not changed: break
    solve(CFG); vs=body_verts()
print('HANDLOW2', hand_low(vs), 'wrists', CFG['wrist'])
for k in ['desk','laptop','chair','mouse']:
    t,_=bvh_of(PROPS[k][1]); w,c,wh=penetration(vs,t); print('PEN2',k,round(w,4),c,[round(x,3) for x in wh] if wh else None)
t,HV=bvh_of(PROPS['hoodie'][1]+PROPS['chair'][1])
gaps=[]
for zb in [0.55,0.65,0.75,0.85,0.95,1.05]:
    back=[v for v in vs if abs(v.z-zb)<0.03 and abs(v.x+0.85)<0.12]
    if not back: continue
    vb=min(back,key=lambda v:v.y)
    r=t.find_nearest(vb,1.0); gaps.append((zb,round(vb.y,3),round(r[3],3)))
print('BACKGAP',gaps)
