import bpy,sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/agent/src/indian_teenager.glb')
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE')
print('ARM mw',arm.matrix_world)
for o in bpy.data.objects:
  if o.type=='MESH': print(o.name,[round(x,3) for x in o.dimensions],o.parent and o.parent.name, len(o.data.vertices),[m.name for m in o.data.materials])
for b in arm.data.bones: print('B',b.name,tuple(round(x,3) for x in arm.matrix_world@b.head_local))
print([a.name for a in bpy.data.actions])
