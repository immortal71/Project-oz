import bpy, sys
from mathutils import Vector
path=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
dg=bpy.context.evaluated_depsgraph_get()
mn=Vector((1e9,)*3); mx=Vector((-1e9,)*3); tot=0
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    me=o.data; t=sum(len(p.vertices)-2 for p in me.polygons); tot+=t
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]
    lo=Vector([min(v[i] for v in bb) for i in range(3)]); hi=Vector([max(v[i] for v in bb) for i in range(3)])
    mn=Vector([min(mn[i],lo[i]) for i in range(3)]); mx=Vector([max(mx[i],hi[i]) for i in range(3)])
    print(o.name, t, [m.name for m in me.materials], [round(x,2) for x in lo], [round(x,2) for x in hi])
print('TOTAL', tot, 'bbox', [round(x,3) for x in mn], [round(x,3) for x in mx])
for im in bpy.data.images: print('IMG', im.name, im.size[:])
for m in bpy.data.materials:
    if m.use_nodes: print('MAT', m.name, [(n.type, n.label) for n in m.node_tree.nodes if n.type!='REROUTE'][:8])
