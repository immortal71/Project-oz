import bpy, sys
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.fbx(filepath='/home/user/work/dl_rocketbox/repo/Assets/Avatars/Adults/Male_Adult_17/Export/Male_Adult_17.fbx')
for o in bpy.data.objects:
    print('OBJ', o.type, o.name, tuple(round(v,3) for v in o.dimensions), tuple(round(v,3) for v in o.scale), o.parent.name if o.parent else None)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print('BONES', len(arm.data.bones)); print([b.name for b in arm.data.bones][:80])
for m in bpy.data.materials: print('MAT', m.name, [n.image.name for n in m.node_tree.nodes if n.type=='TEX_IMAGE'] if m.node_tree else None)
