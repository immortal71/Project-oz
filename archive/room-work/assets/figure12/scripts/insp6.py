import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/mnt/project-files/room-work/assets/figure6/figure6.glb')
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
print('chain',[ (o.name,o.type,tuple(round(x,3) for x in o.matrix_world.to_scale())) for o in bpy.data.objects if o.type in('ARMATURE','EMPTY')])
print([b.name for b in arm.data.bones][:20])
print([ (a.name,a.frame_range[:]) for a in bpy.data.actions])
sc=bpy.context.scene; sc.frame_set(1)
for n in ['Hips_01','LeftHand_017','RightHand_043','LeftFoot_065','head','LeftHandMiddle4_029']:
    pb=arm.pose.bones.get(n)
    if pb: print(n,tuple(round(x,3) for x in arm.matrix_world@pb.head))
