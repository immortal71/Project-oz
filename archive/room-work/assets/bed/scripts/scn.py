import bpy
s=bpy.context.scene
print('CAM', s.camera.name if s.camera else None, s.render.resolution_x, s.render.resolution_y, s.render.engine, s.cycles.samples)
for o in s.objects:
    if o.type=='CAMERA': print('camera', o.name, tuple(round(x,3) for x in o.location), tuple(round(x,3) for x in o.rotation_euler), o.data.lens)
for o in s.objects:
    if 'bed' in o.name.lower() or (o.parent is None and o.type=='EMPTY'): print(o.name, o.type, tuple(round(x,3) for x in o.location), o.hide_render, len(o.children))
