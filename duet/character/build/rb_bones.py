import bpy
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath='/home/user/work/dl_rocketbox/repo/Assets/Avatars/Adults/Male_Adult_17/Export/Male_Adult_17.fbx', automatic_bone_orientation=False)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
m=[o for o in bpy.data.objects if o.type=='MESH'][0]
print('POLYS', len(m.data.polygons), 'mats', [s.material.name for s in m.material_slots], 'uvs', len(m.data.uv_layers), 'mods',[x.type for x in m.modifiers])
for b in arm.data.bones:
    if any(k in b.name for k in ['Finger','Toe','Nub','Hand','Head','Neck','Spine','Pelvis','Clavicle']) and 'R ' not in b.name:
        print('B', b.name, '<-', b.parent.name if b.parent else None)
