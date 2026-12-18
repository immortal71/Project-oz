import bpy, math
from mathutils import Vector
W='build/'
import os
DY=float(os.environ.get('CHAIR_DY','0'))
PLACE = {  # name: (file, room pos, rot_z_deg)
 'chair': ('w2_task_chair.glb', (-.86,.66+DY,0), 180),
 'hoodie': ('w2_hoodie.glb', (-.86,.66+DY,0), 180),
 'desk': ('w2_desk_modern.glb', (-.95,1.29,0), 0),
 'laptop': ('laptop_dec.glb', (-.8,1.24,.75), 26),
 'mouse': ('w2_mouse.glb', (-.545,1.135,.75), 172),
}
def load_props(names=PLACE):
    out={}
    for k in names:
        f,p,r = PLACE[k]
        before=set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=W+f)
        new=[o for o in bpy.data.objects if o not in before]
        root=bpy.data.objects.new('P_'+k,None); bpy.context.scene.collection.objects.link(root)
        for o in new:
            if o.parent is None: o.parent=root
        root.location=Vector(p); root.rotation_euler=(0,0,math.radians(r))
        out[k]=(root,new)
    bpy.context.view_layer.update()
    return out
def wverts(objs):
    dg=bpy.context.evaluated_depsgraph_get(); pts=[]
    for o in objs:
        if o.type!='MESH': continue
        e=o.evaluated_get(dg); me=e.to_mesh(); mw=o.matrix_world
        pts += [mw@v.co for v in me.vertices]; e.to_mesh_clear()
    return pts
