import bpy
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath='/home/user/work/char23/figure3_old.glb')
arms=[o for o in bpy.data.objects if o.type=='ARMATURE']; print('ARMS',[a.name for a in arms])
a=arms[0]; print('ACTION', a.animation_data.action.name if a.animation_data and a.animation_data.action else None, bpy.data.actions.keys(), bpy.context.scene.frame_start, bpy.context.scene.frame_end)
bpy.context.scene.frame_set(1)
print('BONES',[b.name for b in a.data.bones])
for n in ['Hips','Spine2','Head','LeftArm','LeftForeArm','LeftHand','LeftUpLeg','LeftLeg','LeftFoot','RightHand']:
    pb=a.pose.bones.get(n)
    if pb: print('P',n,tuple(round(v,3) for v in a.matrix_world@pb.head))
import mathutils
mn=[1e9]*3; mx=[-1e9]*3
dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type!='MESH': continue
    e=o.evaluated_get(dg); 
    for v in e.data.vertices:
        w=o.matrix_world@v.co
        for i in range(3): mn[i]=min(mn[i],w[i]); mx[i]=max(mx[i],w[i])
print('MESHBOX',[round(v,3) for v in mn],[round(v,3) for v in mx])
