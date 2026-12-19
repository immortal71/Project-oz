import bpy
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath='/home/user/work/char23/avatar_v23.glb')
import mathutils
for o in bpy.data.objects:
    if o.type=='MESH':
        vs=[o.matrix_world @ v.co for v in o.data.vertices]
        print('BB', o.name, [round(min(v[i] for v in vs),3) for i in range(3)], [round(max(v[i] for v in vs),3) for i in range(3)])
