import bpy, sys, math, bmesh
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
src,prefix,views,spp=a[0],a[1],a[2].split(','),int(a[3])
bpy.ops.wm.open_mainfile(filepath=src)
sc=bpy.context.scene; sc.frame_set(1)
arm=bpy.data.objects['Armature']
def H(part):
    pb=next(p for p in arm.pose.bones if p.name.rsplit('_',1)[0]==part); return arm.matrix_world@pb.head
for o in bpy.data.objects:
    if o.type in('MESH','ARMATURE') and o is not arm and o.parent is not arm: bpy.data.objects.remove(o)
def box(name,c,s,col,rough=0.6):
    me=bpy.data.meshes.new(name); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bm.to_mesh(me); o.location=c; o.scale=s
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    me.materials.append(m); return o
L=H('LeftHandMiddle4'); R=H('RightHandMiddle4'); kb=L.z-0.012
print('tips',L,R)
desk_top=kb-0.02
box('desk',(0.15,-0.78,desk_top-0.015),(1.5,0.75,0.03),(0.55,0.42,0.30),0.5)
for x in (-0.55,0.85):
    for y in (-0.45,-1.1): box('leg',(x,y,(desk_top-0.03)/2),(0.04,0.04,desk_top-0.03),(0.15,0.15,0.16))
lb=box('laptop',(L.x-0.04,L.y-0.05,desk_top+0.009),(0.32,0.22,0.016),(0.6,0.62,0.65),0.3)
scr=box('screen',(L.x-0.04,L.y-0.17,desk_top+0.12),(0.32,0.012,0.21),(0.05,0.05,0.06),0.2); scr.rotation_euler=(math.radians(-12),0,0)
box('mouse',(R.x,R.y-0.035,desk_top+0.015),(0.06,0.1,0.03),(0.1,0.1,0.11),0.4)
hip=H('Hips')
box('seat',(hip.x,hip.y+0.03,hip.z-0.13),(0.48,0.46,0.07),(0.12,0.12,0.13),0.7)
box('back',(hip.x,hip.y+0.32,hip.z+0.18),(0.44,0.05,0.5),(0.12,0.12,0.13),0.7)
box('floor',(0,0,-0.01),(6,6,0.02),(0.45,0.38,0.32),0.6)
box('wall',(0,-1.6,1.4),(6,0.05,2.8),(0.82,0.80,0.76),0.9)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[1].default_value=0.25;bg.inputs[0].default_value=(0.75,0.8,0.9,1)
def area(name,loc,tgt,energy,size,col):
    Lo=bpy.data.objects.new(name,bpy.data.lights.new(name,'AREA'));Lo.data.energy=energy;Lo.data.size=size;Lo.data.color=col;sc.collection.objects.link(Lo);Lo.location=loc
    Lo.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area('window',(-2.2,-0.8,1.7),(0,-0.3,1.0),260,1.6,(1.0,0.95,0.88))
area('fill',(1.8,-1.4,1.6),(0,-0.3,1.0),45,2.5,(0.85,0.9,1.0))
area('rim',(0.8,1.6,2.0),(0,-0.2,1.2),140,1.0,(1.0,0.9,0.8))
area('screenglow',(L.x-0.04,L.y-0.15,desk_top+0.15),(0,-0.2,1.25),8,0.3,(0.8,0.88,1.0))
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam
V={'front':((0.05,-1.55,1.45),(0.02,-0.25,1.0),40),'f34':((-1.15,-1.35,1.4),(0.02,-0.25,0.95),38),'back':((0.75,1.35,1.55),(0.0,-0.3,0.95),38),
   'back34':((-0.9,1.1,1.5),(0.0,-0.3,1.0),38),'portrait':((-0.55,-1.0,1.38),(0.0,-0.22,1.2),75),'nape':((-0.35,0.25,1.45),(0.0,-0.22,1.25),70),'side':((-1.7,-0.35,1.15),(0.0,-0.35,0.9),40)}
sc.render.engine='CYCLES';sc.cycles.samples=spp;sc.cycles.use_denoising=True;sc.cycles.transparent_max_bounces=64
sc.render.resolution_x=1280;sc.render.resolution_y=960
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
import os
if os.environ.get('NOHAIR'): bpy.data.objects['Hair_Hair_0'].hide_render=True
if os.environ.get('NOVC'):
    nt=bpy.data.materials['Face'].node_tree
    for n in nt.nodes:
        if n.type=='MIX': n.inputs['Factor'].default_value=0.0
for v in views:
    loc,tgt,lens=V[v];cam.location=loc;cam.data.lens=lens;cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{prefix}_{v}.png';bpy.ops.render.render(write_still=True)
