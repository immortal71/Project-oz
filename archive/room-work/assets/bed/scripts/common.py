import bpy, math, mathutils
from mathutils import Vector, Matrix
CANDS = {
 'messy': dict(path='/home/agent/work/bed2/dl/messy/messy_bed_2.0_with_wall_mounted_backboard.glb', unit=1.0,
               body=('Nordli_Sheet',)),   # mattress/sheet defines the bed body
 'linen': dict(path='/home/agent/work/bed2/dl/linen/scene.gltf', unit=0.001, body=('Object_17','Object_16')),
}
TARGET_LEN, TARGET_W = 1.95, 1.0
def bbox(objs):
    pts=[o.matrix_world@v.co for o in objs for v in o.data.vertices]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
def load(key, hscale=0.92):
    c=CANDS[key]
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=c['path'])
    new=[o for o in bpy.data.objects if o not in before]
    meshes=[o for o in new if o.type=='MESH']
    # bake world transforms into mesh data, drop the import hierarchy
    for o in meshes:
        mw=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy() if o.data.users>1 else o.data; o.data.transform(mw); o.matrix_world=Matrix.Identity(4)
    for o in new:
        if o.type!='MESH': bpy.data.objects.remove(o)
    # units, then rotate +90 deg about Z so the source headboard (+Y) ends up at -X
    R=Matrix.Rotation(math.radians(90),4,'Z')@Matrix.Scale(c['unit'],4)
    for o in meshes: o.data.transform(R)
    body=[o for o in meshes if o.name.startswith(c['body'])]
    lo,hi=bbox(body)
    L=hi.x-lo.x; W=hi.y-lo.y
    sx,sy=TARGET_LEN/L, TARGET_W/W
    S=Matrix.Diagonal((sx,sy,hscale,1.0))
    cx,cy=(lo.x+hi.x)/2,(lo.y+hi.y)/2
    alllo,_=bbox(meshes)
    T=Matrix.Translation((-cx,-cy,-alllo.z))
    for o in meshes: o.data.transform(S@T); o.data.update()
    root=bpy.data.objects.new('BED_'+key,None); bpy.context.scene.collection.objects.link(root)
    for o in meshes: o.parent=root
    print(key,'scale',round(sx,3),round(sy,3),hscale,'bbox',[tuple(round(x,3) for x in v) for v in bbox(meshes)])
    return root, meshes
def cam(name,loc,tgt,lens):
    sc=bpy.context.scene
    cd=bpy.data.cameras.new(name); cd.lens=lens; o=bpy.data.objects.new(name,cd); sc.collection.objects.link(o)
    o.location=loc; d=Vector(tgt)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); return o
