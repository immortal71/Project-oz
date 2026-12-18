import bpy, math, sys, os
from mathutils import Vector
exec(open('work/c20/pose.py').read())
TX = os.path.dirname(os.path.dirname(CFG['fbx']))+'/Textures/'
pre = CFG.get('tex','m027')
def fixmat(o):
    for slot in o.material_slots:
        mat=slot.material; part='head' if 'head' in mat.name else 'body'
        mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear()
        out=nt.nodes.new('ShaderNodeOutputMaterial'); bs=nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(bs.outputs[0],out.inputs[0])
        c=nt.nodes.new('ShaderNodeTexImage'); c.image=bpy.data.images.load(TX+f'{pre}_{part}_color.tga'); nt.links.new(c.outputs[0],bs.inputs['Base Color'])
        op = TX+f'{pre}_opacity_color.tga'
        n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(TX+f'{pre}_{part}_normal.tga'); n.image.colorspace_settings.name='Non-Color'
        nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(n.outputs[0],nm.inputs['Color']); nt.links.new(nm.outputs[0],bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value=0.55 if part=='head' else 0.75
fixmat(body)
sm = body.modifiers.new('sub','SUBSURF'); sm.levels=1; sm.render_levels=1
bpy.ops.mesh.primitive_plane_add(size=8, location=(-0.9,1.0,0))
fl=bpy.context.object; m=bpy.data.materials.new('floor'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.35,0.3,0.26,1); fl.data.materials.append(m)
w=bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.8,0.82,0.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.8
bpy.ops.object.light_add(type='AREA', location=(-0.3,0.2,2.4)); L=bpy.context.object; L.data.energy=250; L.data.size=1.5
bpy.ops.object.light_add(type='SUN', location=(0,0,3)); S=bpy.context.object; S.data.energy=2.5; S.rotation_euler=(math.radians(40),0,math.radians(200))
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=int(CFG.get('samples',32)); sc.cycles.use_denoising=True
try: sc.cycles.denoiser='OPENIMAGEDENOISE'
except Exception: pass
sc.render.resolution_x=int(CFG.get('res',640)); sc.render.resolution_y=int(CFG.get('res',640))
VIEWS = CFG.get('views', {
 'back':  [(-0.95,-0.55,1.55),(-0.82,0.85,0.85),40],
 'side':  [(-2.45,0.85,0.95),(-0.84,0.85,0.72),42],
 'front34':[(0.05,1.75,1.25),(-0.86,0.72,0.92),40],
})
OUTD = CFG.get('out','work/c20/r/'); os.makedirs(OUTD, exist_ok=True)
for k,(p,t,lens) in VIEWS.items():
    if CFG.get('only') and k not in CFG['only']: continue
    cd=bpy.data.cameras.new(k); cd.lens=lens; c=bpy.data.objects.new(k,cd); sc.collection.objects.link(c)
    c.location=Vector(p); c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    sc.camera=c; sc.render.filepath=OUTD+k+'.png'; bpy.ops.render.render(write_still=True); print('rendered',k)
