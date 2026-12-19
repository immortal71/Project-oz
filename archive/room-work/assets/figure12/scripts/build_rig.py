import sys; sys.path.insert(0,'/home/agent/fig12')
import bpy, json, numpy as np
from mathutils import Vector, Matrix
from common import load_joe
bpy.ops.wm.read_factory_settings(use_empty=True)
J=load_joe()
import clothes; J=clothes.make_trousers(J)
clothes.neck_filler(J)
clothes.tuck_filler(J)
clothes.tee_colour(J)
clothes.trim_hair(J)
clothes.scalp_paint(J)
clothes.uv_wrap_fix(J)
clothes.nape_fix(J)
clothes.neck_slim(J,k=0.15)
clothes.skin_mats()
clothes.round2(J)
P={k:Vector(v) for k,v in json.load(open('/home/agent/fig12/joints2.json')).items()}
clothes.neck_soften()
clothes.body_slim(P,a=0.03,b=0.10,c=0.10,cf=0.04)
bpy.ops.import_scene.gltf(filepath='/home/agent/src/indian_teenager.glb')
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.name not in [m.name for m in J.values()]: bpy.data.objects.remove(o)
    elif o.type=='EMPTY': bpy.data.objects.remove(o)
arm.animation_data_clear()
mw=arm.matrix_world.copy(); arm.parent=None; arm.matrix_world=mw
bpy.context.view_layer.objects.active=arm
for o in bpy.context.selected_objects: o.select_set(False)
arm.select_set(True)
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
arm.name='Armature'; arm.data.name='Armature'
bpy.ops.object.mode_set(mode='EDIT')
eb=arm.data.edit_bones
def key(n): return n.rsplit('_',1)[0] if not n.endswith('_End') or n.count('_')>1 else n
def k(b):
    n=b.name
    for cand in P:
        if n==cand or n.startswith(cand+'_') : 
            if n[len(cand):len(cand)+1]=='_' and n[len(cand)+1:].isdigit(): return cand
    return None
names={b.name:k(b) for b in eb}
print('unmapped',[n for n,v in names.items() if v is None])
pref={'Hips':'Spine','Spine2':'Neck','Hand':'HandMiddle1','Head':'HeadTop_End','Foot':'ToeBase','Neck2':'Head'}
for b in eb:
    n=names[b.name]
    if n is None: continue
    b.use_connect=False
for b in eb:
    n=names[b.name]
    if n is None or n=='_rootJoint': continue
    b.head=P[n]
for b in eb:
    n=names[b.name]
    if n is None or n=='_rootJoint': continue
    kids=[c for c in b.children if names[c.name]]
    want=None
    for suf,child in pref.items():
        if n.endswith(suf) and n!='HeadTop_End':
            side=n[:-len(suf)] if n.endswith(suf) else ''
            cand=side+child if suf in ('Hand','Foot') else child
            if cand in P and suf==n.replace('Left','').replace('Right',''): want=P[cand]
    if want is None and kids:
        want=P[names[kids[0].name]]
    if want is None or (want-b.head).length<1e-4:
        par=b.parent
        d=(b.head-par.head) if par else Vector((0,0,0.05))
        if d.length<1e-4: d=Vector((0,-0.02,0))
        want=b.head+d.normalized()*max(min(d.length*0.6,0.03),0.012)
        if 'Eye' in n: want=b.head+Vector((0,-0.03,0))
    b.tail=want
for b in eb:
    if names[b.name]=='_rootJoint': b.head=(0,0,0); b.tail=(0,0,0.1)
bpy.ops.object.mode_set(mode='OBJECT')
for b in arm.data.bones:
    n=names[b.name] or ''
    b.use_deform=not (b.name=='_rootJoint' or n in ('_rootJoint','HeadTop_End') or n.endswith(('4','_End','Eye')))
# rigid parts to head
headb=next(b.name for b in arm.data.bones if names[b.name]=='Head')
rigid=[o for o in J.values() if o.name.split('_')[0] in ('Hair','Eyes','Mouth')]
auto=[o for o in J.values() if o not in rigid]
for o in rigid:
    vg=o.vertex_groups.new(name=headb); vg.add(range(len(o.data.vertices)),1.0,'REPLACE')
    o.parent=arm; m=o.modifiers.new('Armature','ARMATURE'); m.object=arm
for o in bpy.context.selected_objects: o.select_set(False)
for o in auto: o.select_set(True)
arm.select_set(True); bpy.context.view_layer.objects.active=arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for o in auto:
    empty=[vg.name for vg in o.vertex_groups]
    w=np.zeros(len(o.data.vertices))
    for v in o.data.vertices:
        w[v.index]=sum(g.weight for g in v.groups)
    print(o.name,'groups',len(o.vertex_groups),'unweighted',(w<1e-3).sum())
# face/neck: explicit weights along a tilted height (chin -> head, nape -> neck)
fo=J['Face_Face_0']
bn={names_[k]:k for k in []} if False else None
def bname(part): return next(b.name for b in arm.data.bones if names[b.name]==part)
chain=[('Spine2',1.37),('Neck',1.42),('Neck1',1.455),('Neck2',1.485),('Head',1.515)]
for vg in list(fo.vertex_groups): fo.vertex_groups.remove(vg)
vgs=[fo.vertex_groups.new(name=bname(p)) for p,_ in chain]
cs=[c for _,c in chain]
for v in fo.data.vertices:
    h=v.co.z-0.5*(v.co.y+0.04)
    w=[0]*len(cs)
    if h<=cs[0]: w[0]=1
    elif h>=cs[-1]: w[-1]=1
    else:
        for i in range(len(cs)-1):
            if cs[i]<=h<cs[i+1]:
                t=(h-cs[i])/(cs[i+1]-cs[i]); w[i]=1-t; w[i+1]=t
    for g,x in zip(vgs,w):
        if x>1e-4: g.add([v.index],x,'REPLACE')
import fixw
dnames=[b.name for b in arm.data.bones if b.use_deform]
fixw.run(auto,dnames,{'TShirt_T-shirt_0','TShirt_T-shirt_0.001'})
bpy.ops.wm.save_as_mainfile(filepath='/home/agent/fig12/joe_rig.blend')
