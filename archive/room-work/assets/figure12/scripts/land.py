import sys; sys.path.insert(0,'/home/agent/fig12')
import bpy, json, numpy as np
from mathutils import Vector, Matrix
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True)
J=load_joe()
print({k:len(o.data.vertices) for k,o in J.items()})
# teenager joints
bpy.ops.import_scene.gltf(filepath='/home/agent/src/indian_teenager.glb')
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
head=next(o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='AvatarHead')
body=next(o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='AvatarBody')
htop=max((head.matrix_world@v.co).z for v in head.data.vertices)
T={b.name.rsplit('_',1)[0]:(arm.matrix_world@b.head_local) for b in arm.data.bones}
# fix leaf joints (imported at 0): extend parent direction
for b in arm.data.bones:
    n=b.name.rsplit('_',1)[0]
    if T[n].length<1e-2 and b.parent:
        p=b.parent; pn=p.name.rsplit('_',1)[0]; gp=p.parent.name.rsplit('_',1)[0]
        T[n]=T[pn]+(T[pn]-T[gp])*0.8
T['HeadTop_End']=Vector((0,T['Head'].y,htop))
for o in [o for o in bpy.data.objects if o.name not in [x.name for x in J.values()]]: bpy.data.objects.remove(o)
joe_top=1.694
s=joe_top/htop
P={k:v*s for k,v in T.items()}
# align y: hips y to Joe shorts centre y
sh=verts(J['Shorts_Shorts_0']); dy=(sh[:,1].min()+sh[:,1].max())/2-P['Hips'].y
for k in P: P[k]=P[k]+Vector((0,dy,0))
json.dump({k:list(v) for k,v in P.items()},open('/home/agent/fig12/joints0.json','w'),indent=0)
print('s',s)
