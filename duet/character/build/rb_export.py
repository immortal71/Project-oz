import bpy, sys
OUT = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath='/home/user/work/char23/rb_posed.blend')
arm = [o for o in bpy.data.objects if o.type=='ARMATURE' and o.data.bones.get('Bip01 Pelvis')][0]
mesh = [o for o in bpy.data.objects if o.type=='MESH' and o.parent==arm or (o.type=='MESH' and any(m.type=='ARMATURE' and m.object==arm for m in o.modifiers))][0]
for o in list(bpy.data.objects):
    if o not in (arm, mesh): bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = mesh; mesh.select_set(True)
for m in list(mesh.modifiers):
    if m.type=='ARMATURE': bpy.ops.object.modifier_apply(modifier=m.name)
mw = mesh.matrix_world.copy(); mesh.parent=None; mesh.matrix_world = mw
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.data.objects.remove(arm, do_unlink=True)
mesh.vertex_groups.clear()
bpy.ops.object.shade_smooth()
sd = mesh.modifiers.new('sd','SUBSURF'); sd.levels = 1; sd.render_levels = 1; sd.uv_smooth = 'PRESERVE_BOUNDARIES'; sd.quality = 3
bpy.ops.object.modifier_apply(modifier='sd')
D='/home/user/work/char23/'
for slot in mesh.material_slots:
    mat = slot.material; part = 'head' if 'head' in mat.name else 'body'
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bs.outputs[0], out.inputs[0])
    c = nt.nodes.new('ShaderNodeTexImage'); c.image = bpy.data.images.load(D+f'tx_{part}_c.jpg'); nt.links.new(c.outputs[0], bs.inputs['Base Color'])
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(D+f'tx_{part}_n.jpg'); n.image.colorspace_settings.name='Non-Color'
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value = 0.55 if part=='head' else 0.72
    bs.inputs['Metallic'].default_value = 0.0
    mat.name = 'M_avatar_'+part
mesh.name = 'avatar_v23'; mesh.data.name='avatar_v23'
print('verts', len(mesh.data.vertices), 'bbox z', min(v.co.z for v in mesh.data.vertices), max(v.co.z for v in mesh.data.vertices))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_image_format='AUTO', export_apply=True, export_animations=False, export_skins=False)
print('exported', OUT)
