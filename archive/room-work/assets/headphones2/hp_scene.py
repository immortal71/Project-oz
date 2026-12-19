import bpy, math, sys, os
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
HP,OUTP,SAMP=a[0],a[1],int(a[2]); MODE=a[3] if len(a)>3 else 'close'
A='/mnt/project-files/room-work/assets'; D=A+'/dressing'; M='/mnt/project-files/room-work/models'
bpy.ops.wm.open_mainfile(filepath='/mnt/project-files/room-work/blender/bedroom.blend')
S=bpy.context.scene
for n in ['P_lamp','P_chair','P_desk','P_shelfA','P_shelfB','P_envelope','P_notebook','P_mug','P_notes','P_bag','P_booksA','P_booksB']:
    o=bpy.data.objects.get(n)
    if o:
        for x in [o]+list(o.children_recursive): x.hide_render=True
PL={'desk':(A+'/furniture/desk/desk_modern.glb',(-0.95,1.29,0.0),0),
 'lamp':(A+'/furniture/lamp/led_task_lamp.glb',(-1.45,1.50,0.75),-30),
 'shelfA':(A+'/furniture/floating_shelf/floating_shelf_oak.glb',(-1.0,1.6,1.512),0),
 'monitor_arm':(D+'/monitor_arm/monitor_arm.glb',(-0.70,1.495,0.75),0),
 'mouse':(D+'/mouse/mouse.glb',(-0.545,1.135,0.75),172),
 'mug':(D+'/mug/mug.glb',(-0.415,1.075,0.75),200),
 'notepad':(M+'/notepad.glb',(-0.468,1.40,0.75),87),
 'phone':(D+'/phone/phone.glb',(-0.47,1.46,0.767),101),
 'succulent':(D+'/succulent/succulent.glb',(-1.06,1.535,0.75),20),
 'headphones':(HP,(-0.64,1.4555,1.288),0)}
for k,(p,pos,rot) in PL.items():
    if not os.path.exists(p): print('MISSING',p); continue
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p)
    r=bpy.data.objects.new('D_'+k,None); S.collection.objects.link(r)
    for o in bpy.data.objects:
        if o not in before and o is not r and o.parent is None: o.parent=r
    r.location=pos; r.rotation_euler.z=math.radians(rot)
def cam(loc,t,lens):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('C',c); S.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(t)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=o
if MODE=='close': cam((-0.36,1.08,1.36),(-0.62,1.455,1.20),55)
elif MODE=='side': cam((-0.30,1.62,1.30),(-0.62,1.46,1.20),50)
else: cam((-0.12,0.78,1.33),(-0.78,1.36,0.93),32)
cp=S.camera.location
for o in bpy.data.objects:
    if o.type=='MESH' and not o.hide_render:
        bb=[o.matrix_world@Vector(c) for c in o.bound_box]
        if all(min(v[i] for v in bb)-0.01<=cp[i]<=max(v[i] for v in bb)+0.01 for i in range(3)) and not o.name.startswith('obj_room'):
            print('HIDE_CAMBLOCK',o.name, o.parent and o.parent.name); o.hide_render=True
    if 'Wolf3D' in o.name or (o.parent and o.parent.name.startswith('Object_4')) or o.name.startswith('Object_4'):
        if MODE!='desk': o.hide_render=True
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=SAMP; S.cycles.use_denoising=True
S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=0.03
S.render.resolution_x=1440; S.render.resolution_y=900; S.render.resolution_percentage=int(a[4]) if len(a)>4 else 100
S.render.filepath=OUTP; bpy.ops.render.render(write_still=True); print('RENDERED',OUTP)
