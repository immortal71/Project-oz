import bpy, sys, math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=a[0]); prefix=a[1]; views=a[2].split(',') if len(a)>2 else ['f34','side','back','hands','face']
sc=bpy.context.scene
for o in bpy.data.objects:
    if o.type=='MESH' and o.hide_render: pass
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=0.35;w.node_tree.nodes['Background'].inputs[0].default_value=(0.8,0.85,0.9,1)
def light(name,loc,energy,size):
    L=bpy.data.objects.new(name,bpy.data.lights.new(name,'AREA'));L.data.energy=energy;L.data.size=size;sc.collection.objects.link(L);L.location=loc
    d=Vector((0,-0.3,0.9))-Vector(loc);L.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
light('key',(-1.2,-1.6,1.9),260,1.2);light('rim',(1.3,1.2,1.8),180,1.0);light('fill',(1.5,-1.5,1.0),60,2)
fl=bpy.data.objects.new('floor',bpy.data.meshes.new('floor'));sc.collection.objects.link(fl)
import bmesh;bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=4);bm.to_mesh(fl.data)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(cam);sc.camera=cam
V={'f34':((-0.9,-1.7,1.25),(0.05,-0.3,0.95),35),'front':((0,-2.0,1.1),(0,-0.3,0.9),35),'side':((-2.0,-0.3,1.0),(0,-0.3,0.85),35),'back':((0.6,1.7,1.4),(0,-0.25,1.0),35),
   'hands':((-0.25,-1.0,1.15),(0.12,-0.45,0.82),60),'face':((-0.35,-0.85,1.3),(0,-0.22,1.22),85),'pit':((0.0,-1.1,1.15),(0,-0.2,1.1),70),'pitback':((0.3,0.9,1.3),(0,-0.15,1.1),60)}
sc.render.engine='CYCLES';sc.cycles.samples=int(a[3]) if len(a)>3 else 32;sc.cycles.use_denoising=True;sc.cycles.transparent_max_bounces=64;sc.render.resolution_x=960;sc.render.resolution_y=720
for v in views:
    loc,tgt,lens=V[v];cam.location=loc;cam.data.lens=lens
    cam.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'{prefix}_{v}.png';bpy.ops.render.render(write_still=True)
