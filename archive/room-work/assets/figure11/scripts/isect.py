# count AvatarHead verts inside / within 2 mm of the polo at several typing-loop frames
import bpy,sys,bmesh
from mathutils.bvhtree import BVHTree
path=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=path)
sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
objs={o.name:o for o in sc.objects if o.type=='MESH'}
def find(mat): return [o for o in objs.values() if any(s.material and s.material.name==mat for s in o.material_slots)][0]
head=find('AvatarHead'); top=find('outfit_top')
for f in (1,31,61,91,121):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    def bvh(o):
        e=o.evaluated_get(dg); m=e.to_mesh(); bm=bmesh.new(); bm.from_mesh(m); bm.transform(o.matrix_world); t=BVHTree.FromBMesh(bm); vs=[v.co.copy() for v in bm.verts]; return t,vs
    tt,_=bvh(top); _,hv=bvh(head)
    inside=0; near=0
    for v in hv:
        r=tt.find_nearest(v)
        if r[0] is None: continue
        if r[3]<0.002: near+=1
        if (v-r[0]).dot(r[1])<0 and r[3]<0.02: inside+=1
    print('frame',f,'head verts inside polo',inside,'within2mm',near)
