import bpy, sys, math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/home/oz/project-oz/objects/room/room.blend")
sys.path.insert(0,"/home/oz/project-oz/tools"); import preview
s=preview._setup_scene(32,(640,360)); L=preview._light
L("lamp","POINT",(-1.35,1.35,1.15),(0,0,0),60,(1.0,0.72,0.45))
L("win","AREA",(0.3,2.3,1.6),(0.3,0.5,0.6),120,(0.5,0.62,1.0),1.0)
L("fill","AREA",(1.5,-4,4),(0,0,0.5),500,(0.9,0.85,0.8),3.0)
views={"stairs":((-1.3,-4.6,1.3),(0.55,-2.6,-0.7),30),"posters":((1.2,-1.2,1.6),(-0.6,0.4,1.5),20),"chess":((-0.6,0.2,1.6),(1.8,0.86,1.66),40),"landing":((2.6,-6.6,0.6),(0.5,-4.0,-1.5),28),"stars":((-0.2,0.3,1.6),(-0.47,1.6,1.72),45)}
v=sys.argv[-2]; loc,tgt,lens=views[v]
cd=bpy.data.cameras.new("c"); cd.lens=lens; c=bpy.data.objects.new("c",cd); s.collection.objects.link(c); s.camera=c
c.location=loc; c.rotation_euler=(Vector(tgt)-c.location).to_track_quat("-Z","Y").to_euler()
s.render.filepath=sys.argv[-1]; bpy.ops.render.render(write_still=True)
