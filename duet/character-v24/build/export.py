import bpy, math, sys
from mathutils import Matrix, Vector
exec(open('work/c20/pose.py').read())
OUT = CFG.get('glb_out','work/c20/avatar_v24.glb')
# keep only body
for k,(root,objs) in PROPS.items():
    for o in objs+[root]: bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = body; body.select_set(True)
for m in list(body.modifiers):
    if m.type=='ARMATURE': bpy.ops.object.modifier_apply(modifier=m.name)
mw = body.matrix_world.copy(); body.parent=None; body.matrix_world = mw
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.data.objects.remove(arm, do_unlink=True)
body.vertex_groups.clear()
# world (room) -> avatar-local: viewer puts the avatar at room (-0.86,0.55,0) turned 148 deg
M = Matrix.Rotation(math.radians(-148),4,'Z') @ Matrix.Translation((0.86,-0.55,0))
body.data.transform(M); body.data.update()
bpy.ops.object.shade_smooth()
sd = body.modifiers.new('sd','SUBSURF'); sd.levels=1; sd.render_levels=1; sd.uv_smooth='PRESERVE_BOUNDARIES'; sd.quality=3
bpy.ops.object.modifier_apply(modifier='sd')
D='work/c20/tx/'
for slot in body.material_slots:
    mat=slot.material; part='head' if 'head' in mat.name else 'body'
    mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); bs=nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0],out.inputs[0])
    c=nt.nodes.new('ShaderNodeTexImage'); c.image=bpy.data.images.load(D+f'{part}_c.jpg'); nt.links.new(c.outputs[0],bs.inputs['Base Color'])
    n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(D+f'{part}_n.jpg'); n.image.colorspace_settings.name='Non-Color'
    nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs[0],nm.inputs['Color']); nt.links.new(nm.outputs[0],bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value=0.55 if part=='head' else 0.78; bs.inputs['Metallic'].default_value=0.0
    mat.name='M_avatar_'+part
body.name='avatar_v24'; body.data.name='avatar_v24'
print('verts',len(body.data.vertices))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='AUTO', export_apply=True, export_animations=False, export_skins=False, export_morph=False)
print('exported',OUT)
