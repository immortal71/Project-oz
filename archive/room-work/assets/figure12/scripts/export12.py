import bpy, sys
src,out=sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=src)
arm=bpy.data.objects['Armature']
for o in list(bpy.data.objects):
    if o is arm or o.parent is arm: continue
    bpy.data.objects.remove(o)
for a in list(bpy.data.actions):
    if a is not (arm.animation_data.action if arm.animation_data else None): bpy.data.actions.remove(a)
act=arm.animation_data.action; act.name='typing'
for b in arm.data.bones:
    n=b.name.rsplit('_',1)[0]
    if n=='Head': b.name='head'
    elif n=='Neck': b.name='neck_01'
# downsize textures
for im in bpy.data.images:
    if im.size[0]==0: continue
    mx={'Face':2048}.get('',None)
    w,h=im.size
    lim=1024
    if w>=2048 and h>=2048 and any(n.image==im for m in bpy.data.materials if m.node_tree and m.name=='Face' for n in m.node_tree.nodes if n.type=='TEX_IMAGE'): lim=2048
    if 'Hair' in im.name or (w==2048 and h==512): lim=2048
    if max(w,h)>lim:
        f=lim/max(w,h); im.scale(int(w*f),int(h*f))
    print(im.name,im.size[:])
bpy.context.scene.frame_start=1; bpy.context.scene.frame_end=121
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_image_format='WEBP',export_image_quality=85,export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_yup=True,export_apply=False,export_optimize_animation_size=True,export_vertex_color='MATERIAL')
