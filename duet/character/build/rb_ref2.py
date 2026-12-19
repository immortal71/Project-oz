import bpy
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath='/home/user/work/char23/figure3_old.glb')
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
bpy.context.scene.frame_set(1)
print('AMW', [list(map(lambda v: round(v,3), r)) for r in a.matrix_world])
def P(n):
    pb=[p for p in a.pose.bones if p.name.split('_')[0]==n or p.name==n][0]; return a.matrix_world@pb.head
for n in ['Hips','Spine2','HeadTop','LeftArm','LeftForeArm','LeftHand','LeftHandMiddle1','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightHand','RightFoot']:
    print('P',n,tuple(round(v,3) for v in P(n)))
dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type!='MESH': continue
    e=o.evaluated_get(dg); m=e.to_mesh()
    ws=[o.matrix_world@v.co for v in m.vertices]
    if ws: print('MB', o.name, [round(min(w[i] for w in ws),3) for i in range(3)], [round(max(w[i] for w in ws),3) for i in range(3)])
    e.to_mesh_clear()
