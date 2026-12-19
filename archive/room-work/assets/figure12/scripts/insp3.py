import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/agent/src/joe__realistic_human_3d_model.glb')
for o in bpy.data.objects:
  if o.type=='MESH':
    ps=[o.matrix_world@v.co for v in o.data.vertices]
    mn=[round(min(p[i] for p in ps),3) for i in range(3)];mx=[round(max(p[i] for p in ps),3) for i in range(3)]
    m=o.data.materials[0]
    texs=[n.image.name+':'+str(n.image.size[:]) for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
    print(o.name,len(o.data.vertices),mn,mx,m.name,texs, 'uvs',len(o.data.uv_layers))
