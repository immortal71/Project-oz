import bpy,sys,math,mathutils
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in a[1:]:
    bpy.ops.import_scene.gltf(filepath=f)
sc=bpy.context.scene
ms=[o for o in sc.objects if o.type=='MESH' and o.name!='Icosphere']
for o in sc.objects:
    if o.name=='Icosphere': o.hide_render=True
pts=[o.matrix_world@mathutils.Vector(c) for o in ms for c in o.bound_box]
mn=mathutils.Vector([min(p[i] for p in pts) for i in range(3)]);mx=mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
print('BBOX',mn,mx)
c=(mn+mx)/2;h=(mx-mn).z
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam
cam.data.lens=50
d=h*2.2
cam.location=(c.x+d*0.0,c.y-d,c.z);cam.rotation_euler=(math.radians(90),0,0)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=0.6
L=bpy.data.objects.new('L',bpy.data.lights.new('L','AREA'));L.data.energy=300*h*h;L.data.size=h;sc.collection.objects.link(L);L.location=(c.x-d*.5,c.y-d*.7,c.z+h*.5);L.rotation_euler=(math.radians(60),0,math.radians(-35))
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.render.resolution_x=900;sc.render.resolution_y=1000
sc.render.filepath=a[0];bpy.ops.render.render(write_still=True)
