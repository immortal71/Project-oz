import bpy, math, sys
from mathutils import Vector
shot=sys.argv[sys.argv.index('--shot')+1]; spp=int(sys.argv[sys.argv.index('--spp')+1]) if '--spp' in sys.argv else 64
res=(1440,900)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
A='/mnt/project-files/room-work/assets/window/'
HID=['obj_room_window_frame','obj_room_sash_L','obj_room_sash_R','obj_room_sash_R_handle','obj_room_curtain','obj_room_curtain_rod','ph_window_view']
bpy.ops.import_scene.gltf(filepath='/home/agent/work/w2_window/objects/room/room.glb')
for o in list(bpy.data.objects):
    if o.name in HID: bpy.data.objects.remove(o)
ORG=Vector((0.3,1.6,0)); new=[]
for f in ('window_assembly','window_curtain','window_outside_view'):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=A+f+'.glb'); add=set(bpy.data.objects)-before
    for o in add:
        if o.parent is None: o.location=ORG+o.location
    new+=add
for o in new:
    if o.name.startswith('outside_view'): o.visible_shadow=False
# material overrides for Cycles quality
def mat(n): return bpy.data.materials.get(n)
g=mat('M_window_glass'); nt=g.node_tree; nt.nodes.clear()
out=nt.nodes.new('ShaderNodeOutputMaterial'); gl=nt.nodes.new('ShaderNodeBsdfGlass'); gl.inputs['Color'].default_value=(0.92,0.98,0.96,1); gl.inputs['Roughness'].default_value=0.0; gl.inputs['IOR'].default_value=1.5
tr=nt.nodes.new('ShaderNodeBsdfTransparent'); lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); nt.links.new(gl.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
for n in ('M_curtain_linen_sheer','M_curtain_linen_hem'):
    m=mat(n); nt=m.node_tree; b=nt.nodes['Principled BSDF']; tex=[x for x in nt.nodes if x.type=='TEX_IMAGE'][0]
    # sheer: translucent + diffuse mixed with transparency by weave alpha
    out=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]
    tl=nt.nodes.new('ShaderNodeBsdfTranslucent'); df=nt.nodes.new('ShaderNodeBsdfDiffuse'); trn=nt.nodes.new('ShaderNodeBsdfTransparent')
    for s_ in (tl,df): nt.links.new(tex.outputs['Color'],s_.inputs['Color'])
    m1=nt.nodes.new('ShaderNodeMixShader'); m1.inputs[0].default_value=0.62 if 'sheer' in n else 0.35
    nt.links.new(df.outputs[0],m1.inputs[1]); nt.links.new(tl.outputs[0],m1.inputs[2])
    m2=nt.nodes.new('ShaderNodeMixShader'); inv=nt.nodes.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1.0
    mul=nt.nodes.new('ShaderNodeMath'); mul.operation='MULTIPLY'; mul.inputs[1].default_value=1.0
    nt.links.new(tex.outputs['Alpha'],inv.inputs[1]); nt.links.new(inv.outputs[0],m2.inputs[0])
    nt.links.new(m1.outputs[0],m2.inputs[1]); nt.links.new(trn.outputs[0],m2.inputs[2]); nt.links.new(m2.outputs[0],out.inputs[0])
    m.use_backface_culling=False
# emissive backdrop: only visible through the glazing (stencil/portal equivalent): shows only to transmission rays
for n,s in (('M_outside_view_backdrop',float(sys.argv[sys.argv.index('--ev')+1]) if '--ev' in sys.argv else 1.6),('M_outside_view_ground',1.2)):
    m=mat(n); nt=m.node_tree; tex=[x for x in nt.nodes if x.type=='TEX_IMAGE'][0]; out=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]
    em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value=s; nt.links.new(tex.outputs['Color'],em.inputs['Color'])
    tr=nt.nodes.new('ShaderNodeBsdfTransparent'); lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Transmission Ray'],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0])
# lights
sd=Vector((0.33,-0.78,-0.62)).normalized()
sun=bpy.data.lights.new('sun','SUN'); sun.energy=4.2; sun.angle=math.radians(0.55); sun.color=(1.0,0.93,0.82)
so=bpy.data.objects.new('sun',sun); sc.collection.objects.link(so); so.rotation_euler=sd.to_track_quat('-Z','Y').to_euler()
# world: soft sky light, neutral camera-visible background
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear()
bg1=nt.nodes.new('ShaderNodeBackground'); bg1.inputs['Color'].default_value=(0.55,0.68,0.92,1); bg1.inputs['Strength'].default_value=0.55
bg2=nt.nodes.new('ShaderNodeBackground'); bg2.inputs['Color'].default_value=(0.62,0.60,0.57,1); bg2.inputs['Strength'].default_value=1.0
lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMixShader'); o=nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(bg1.outputs[0],mx.inputs[1]); nt.links.new(bg2.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
# camera
cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
cam.sensor_fit='VERTICAL'
def look(co,tgt): co.rotation_euler=(Vector(tgt)-co.location).to_track_quat('-Z','Y').to_euler()
D=math.radians
if shot=='hero':
    a,e,d=D(8),D(35),9.3; t=Vector((0.3,-0.35,1.2)); co.location=t+Vector((d*math.sin(a)*math.cos(e),-d*math.cos(a)*math.cos(e),d*math.sin(e))); cam.angle=D(32); look(co,t)
elif shot=='herozoom':
    a,e,d=D(8),D(35),4.3; t=Vector((0.35,1.6,1.45)); co.location=t+Vector((d*math.sin(a)*math.cos(e),-d*math.cos(a)*math.cos(e),d*math.sin(e))); cam.angle=D(30); look(co,t)
elif shot=='close':
    co.location=Vector((-0.55,-0.5,1.45)); cam.angle=D(52); look(co,(0.45,1.6,1.4))
elif shot=='shaft':
    co.location=Vector((1.0,-1.4,1.7)); cam.angle=D(60); look(co,(-0.1,1.0,0.8))
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=spp; sc.cycles.use_denoising=True
sc.cycles.max_bounces=8; sc.cycles.transmission_bounces=8; sc.cycles.transparent_max_bounces=16; sc.cycles.glossy_bounces=4
sc.render.resolution_x,sc.render.resolution_y=res; sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'; sc.view_settings.look='None'; sc.view_settings.exposure=float(sys.argv[sys.argv.index('--exp')+1]) if '--exp' in sys.argv else 0.0
sc.render.filepath='/home/agent/work/w2_window/win/r_%s.png'%shot
bpy.ops.render.render(write_still=True); print('RENDERED',shot)
