import bpy, sys
bpy.ops.wm.open_mainfile(filepath="/home/oz/project-oz/objects/room/room.blend")
sys.path.insert(0,"/home/oz/project-oz/tools"); import preview
_o=preview._setup_scene; preview._setup_scene=lambda samples=24,res=(480,270): _o(24,(480,270))
preview.render_previews(bpy.data.collections["room"],"/home/oz/project-oz/objects/room",samples=24,floor=False)
