import bpy, sys, math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="/home/oz/project-oz/objects/room/room.blend")
sys.path.insert(0,"/home/oz/project-oz/tools"); import preview
s=preview._setup_scene(32,(640,360))
L=preview._light
L("lamp","POINT",(-1.35,1.35,1.15),(0,0,0),60,(1.0,0.72,0.45))
L("win","AREA",(0.3,2.3,1.6),(0.3,0.5,0.6),120,(0.5,0.62,1.0),1.0)
L("fill","AREA",(1.5,-4,4),(0,0,0.5),500,(0.9,0.85,0.8),3.0)
cd=bpy.data.cameras.new("c"); cd.lens=28; c=bpy.data.objects.new("c",cd); s.collection.objects.link(c); s.camera=c
c.location=(1.6,-8.2,4.6); c.rotation_euler=(Vector((0.1,-0.4,0.75))-c.location).to_track_quat("-Z","Y").to_euler()
s.render.filepath=sys.argv[-1]; bpy.ops.render.render(write_still=True)
