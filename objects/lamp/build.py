import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
D=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,"/home/oz/project-oz/tools")
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------- materials ----------
def img(name):
    return bpy.data.images.load(os.path.join(D,name),check_existing=True)
def brass(name, dark=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; p=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexImage"); tc.image=img("T_lamp_brass_base.png")
    to=nt.nodes.new("ShaderNodeTexImage"); to.image=img("T_lamp_brass_orm.png"); to.image.colorspace_settings.name="Non-Color"
    sep=nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(to.outputs[0],sep.inputs[0])
    nt.links.new(sep.outputs[1],p.inputs["Roughness"]); nt.links.new(sep.outputs[2],p.inputs["Metallic"])
    # crevice darkening (Blender only; AO node does not export)
    ao=nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value=0.01
    mul=nt.nodes.new("ShaderNodeMix"); mul.data_type="RGBA"; mul.blend_type="MULTIPLY"
    nt.links.new(tc.outputs[0],mul.inputs[6]); nt.links.new(ao.outputs["AO"],mul.inputs[7])
    mul.inputs[0].default_value=0.6
    if dark<1: 
        tc2=mul  # noop
    nt.links.new(mul.outputs[2],p.inputs["Base Color"])
    p.inputs["Anisotropic"].default_value=0.4
    return m
M_brass=brass("M_lamp_brass")
def simple(name,col,rough,metal=0.0,emis=None,strength=0.0,sheen=0.0,trans=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=(*col,1); p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metal
    if emis: p.inputs["Emission Color"].default_value=(*emis,1); p.inputs["Emission Strength"].default_value=strength
    if sheen: p.inputs["Sheen Weight"].default_value=sheen
    if trans: p.inputs["Transmission Weight"].default_value=trans
    return m
M_inner=simple("M_lamp_shade_inner",(0.82,0.78,0.68),0.45)          # off-white enamel inside dome
M_bulb=simple("M_lamp_bulb",(0.9,0.85,0.75),0.2,emis=(1.0,0.72,0.42),strength=25.0)  # ~2800K
M_steel=simple("M_lamp_spring",(0.55,0.53,0.5),0.3,metal=1.0)
M_felt=simple("M_lamp_felt",(0.08,0.12,0.07),0.9,sheen=0.5)
M_cable=bpy.data.materials.new("M_lamp_cable"); M_cable.use_nodes=True
p=M_cable.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value=(0.06,0.028,0.02,1); p.inputs["Roughness"].default_value=0.92
p.inputs["Sheen Weight"].default_value=0.25; p.inputs["Sheen Tint"].default_value=(0.6,0.4,0.3,1)

# ---------- helpers ----------
def mk(name,bm,mats,loc=(0,0,0),smooth=True):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for mt in mats: me.materials.append(mt)
    ob=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(ob)
    if smooth:
        for f in me.polygons: f.use_smooth=True
    ob.location=loc; return ob
def lathe(profile,seg=40,mat_idx=None):
    """profile list of (r,z); returns bmesh with uvs"""
    bm=bmesh.new(); uv=bm.loops.layers.uv.new()
    rings=[[bm.verts.new((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z)) for i in range(seg)] for r,z in profile]
    for j in range(len(rings)-1):
        for i in range(seg):
            a,b=rings[j][i],rings[j][(i+1)%seg]; c,d=rings[j+1][(i+1)%seg],rings[j+1][i]
            f=bm.faces.new((a,b,c,d))
            if mat_idx: f.material_index=mat_idx(j)
            for l,(u,v) in zip(f.loops,[(i/seg,j/len(profile)),((i+1)/seg,j/len(profile)),((i+1)/seg,(j+1)/len(profile)),(i/seg,(j+1)/len(profile))]):
                l[uv].uv=(u,v)
    return bm
def cyl_bm(r,h,seg=24,bevel=0.0008,axis='Z'):
    pr=[(0.0001,0),(r-bevel,0),(r,bevel),(r,h-bevel),(r-bevel,h),(0.0001,h)]
    bm=lathe(pr,seg)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=0.00015)
    if axis=='Y': bmesh.ops.rotate(bm,verts=bm.verts,matrix=Matrix.Rotation(math.radians(90),3,'X'))
    return bm
def rod_between(bm_target,p0,p1,r,seg=12):
    v=p1-p0; L=v.length
    b=cyl_bm(r,L,seg,bevel=0.0004)
    rot=v.normalized().to_track_quat('Z','Y').to_matrix().to_4x4()
    bmesh.ops.transform(b,verts=b.verts,matrix=Matrix.Translation(p0)@rot)
    me=bpy.data.meshes.new("tmp"); b.to_mesh(me); b.free(); bm_target.from_mesh(me); bpy.data.meshes.remove(me)
def add_bm(bm_target,b,mat=None):
    me=bpy.data.meshes.new("tmp"); b.to_mesh(me); b.free(); bm_target.from_mesh(me); bpy.data.meshes.remove(me)
def knuckle(bm_t,center,r=0.013,w=0.034):
    b=cyl_bm(r,w,20,bevel=0.001,axis='Y')
    bmesh.ops.translate(b,verts=b.verts,vec=Vector(center)+Vector((0,w/2,0)))
    add_bm(bm_t,b)
    for s in (-1,1):   # tension knobs
        k=cyl_bm(0.008,0.006,16,bevel=0.0012,axis='Y')
        bmesh.ops.translate(k,verts=k.verts,vec=Vector(center)+Vector((0,s*(w/2)+(0.006 if s<0 else 0),0)) )
        add_bm(bm_t,k)

# ---------- key points (lamp reaches toward +X) ----------
P0=Vector((-0.015,0,0.062))     # base pivot
P1=Vector((-0.065,0,0.315))     # elbow
P2=Vector((0.175,0,0.405))      # head pivot
GAP=0.011                        # twin rod half-spacing

# base: weighted dome + felt pad
prof=[(0.0001,0.0),(0.079,0.0),(0.080,0.002),(0.080,0.016),(0.079,0.018),(0.074,0.020),(0.062,0.025),(0.040,0.029),(0.018,0.031),(0.0001,0.031)]
b=lathe(prof,44); bmesh.ops.remove_doubles(b,verts=b.verts,dist=0.0001)
post=cyl_bm(0.011,0.030,20); bmesh.ops.translate(post,verts=post.verts,vec=(P0.x,0,0.030)); add_bm(b,post)
knuckle(b,P0)
base=mk("obj_lamp_base",b,[M_brass])
fb=lathe([(0.0001,-0.0),(0.077,0.0)],48); felt=mk("obj_lamp_felt",cyl_bm(0.077,0.0015,48,bevel=0.0003),[M_felt]); felt.location=(0,0,-0.0015)

# lower arm (origin at P0)
b=bmesh.new()
for s in (-1,1):
    rod_between(b,Vector((0,s*GAP,0)),P1-P0+Vector((0,s*GAP,0)),0.0042)
knuckle(b,P1-P0)
arm1=mk("obj_lamp_arm_lower",b,[M_brass]); arm1.location=P0
# spring (steel helix) along lower arm, from base bracket to mid-arm
sp=bmesh.new()
d=(P1-P0); dn=d.normalized(); side=Vector((0,1,0)); perp=dn.cross(side).normalized()
a0=-perp*0.016+dn*0.02; a1=-perp*0.016+dn*0.15
turns=24; pts=[]
for i in range(turns*7+1):
    t=i/(turns*7); ang=2*math.pi*turns*t
    c=a0.lerp(a1,t); pts.append(c+ (side*math.cos(ang)+perp*math.sin(ang))*0.0052)
cu=bpy.data.curves.new("spr","CURVE"); cu.dimensions='3D'; spl=cu.splines.new('POLY'); spl.points.add(len(pts)-1)
for pt,v in zip(spl.points,pts): pt.co=(*v,1)
cu.bevel_depth=0.0009; cu.bevel_resolution=0
spo=bpy.data.objects.new("obj_lamp_spring",cu); bpy.context.scene.collection.objects.link(spo)
# spring end hooks
for e in (a0,a1):
    pass
# upper arm (origin at P1)
b=bmesh.new()
for s in (-1,1):
    rod_between(b,Vector((0,s*GAP,0)),P2-P1+Vector((0,s*GAP,0)),0.0038)
knuckle(b,P2-P1,r=0.011,w=0.030)
arm2=mk("obj_lamp_arm_upper",b,[M_brass]); arm2.location=P1

# shade (origin at P2). build along local +Z = back, opening toward -Z, then tilt
ang=math.radians(-52)  # axis points down-forward
R=0.075
outer=[(0.0001,0.135),(0.010,0.135),(0.013,0.132),(0.013,0.108),(0.016,0.104),(0.030,0.100),(0.045,0.090),(0.058,0.074),(0.067,0.054),(0.072,0.032),(0.0745,0.012),(0.076,0.003),(0.0775,0.0)]
inner=[(R-0.002,0.0015),(0.0735,0.012),(0.071,0.032),(0.066,0.054),(0.057,0.073),(0.044,0.088),(0.029,0.098),(0.0001,0.100)]
prof=outer+inner
b=lathe(prof,48,mat_idx=lambda j: 0 if j<len(outer)-1 else 1)
bmesh.ops.remove_doubles(b,verts=b.verts,dist=0.0001)
# rolled lip ring
lip=lathe([(0.0765,0.004),(0.0795,0.0015),(0.0795,-0.0015),(0.0765,-0.002),(0.0745,0.000)],48)
add_bm(b,lip)
# bulb socket + bulb (separate object)
sock=cyl_bm(0.016,0.03,20); bmesh.ops.translate(sock,verts=sock.verts,vec=(0,0,0.072)); add_bm(b,sock)
T=Matrix.Translation((0.0,0,0))@Matrix.Rotation(ang,4,'Y')@Matrix.Translation((0,0,-0.150))
# shade mounts to head knuckle by short stem from the neck to pivot
bmesh.ops.transform(b,verts=b.verts,matrix=T)
st=bmesh.new(); rod_between(st,Vector((0,0,0)),T@Vector((0,0,0.135)),0.006); add_bm(b,st)
for f in b.faces:
    pass
shade=mk("obj_lamp_shade",b,[M_brass,M_inner]); shade.location=P2
# fix material index after from_mesh merges (socket/stem/lip default 0 = brass) ok
bb=bmesh.new(); bmesh.ops.create_uvsphere(bb,u_segments=24,v_segments=14,radius=0.028)
bmesh.ops.scale(bb,vec=(1,1,1.15),verts=bb.verts)
bmesh.ops.transform(bb,verts=bb.verts,matrix=T@Matrix.Translation((0,0,0.050)))
bulb=mk("obj_lamp_bulb",bb,[M_bulb]); bulb.location=P2
# spot light inside shade
ld=bpy.data.lights.new("L_lamp_spot","SPOT"); ld.energy=12; ld.color=(1.0,0.74,0.46); ld.spot_size=math.radians(110); ld.spot_blend=0.6; ld.shadow_soft_size=0.02
spot=bpy.data.objects.new("obj_lamp_spotlight",ld); bpy.context.scene.collection.objects.link(spot)
spot.location=P2+ (T@Vector((0,0,0.03))); spot.rotation_euler=(0,ang,0)

# cable: from shade neck, along lower arm, into base back, then off across desk
neck=P2+(T@Vector((0,0,0.12)))
cp=[neck, P2+Vector((-0.03,0.02,-0.02)), P1+Vector((0.00,0.022,-0.01)), P1.lerp(P0,0.5)+Vector((0.012,0.024,0)),
    P0+Vector((0.0,0.03,0.02)), Vector((-0.05,0.05,0.012)),Vector((-0.09,0.07,0.003)),Vector((-0.16,0.12,0.003)),Vector((-0.30,0.16,0.003))]
cu=bpy.data.curves.new("cab","CURVE"); cu.dimensions='3D'; s=cu.splines.new('NURBS'); s.points.add(len(cp)-1)
for pt,v in zip(s.points,cp): pt.co=(*v,1)
s.use_endpoint_u=True; s.order_u=3; cu.resolution_u=10
cu.bevel_depth=0.003; cu.bevel_resolution=2; cu.use_fill_caps=True
cab=bpy.data.objects.new("obj_lamp_cable",cu); bpy.context.scene.collection.objects.link(cab)

# convert curves to mesh, assign materials
for o,mt in ((spo,M_steel),(cab,M_cable)):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.convert(target='MESH'); o.data.materials.clear(); o.data.materials.append(mt)
    for f in o.data.polygons: f.use_smooth=True
spo.parent=None
# parent hierarchy for animation: base -> arm_lower -> spring, arm_upper -> shade -> bulb, spot
def parent(c,p):
    mw=c.matrix_world.copy(); c.parent=p; c.matrix_world=mw
bpy.context.view_layer.update()
parent(felt,base); parent(arm1,base); parent(spo,base); parent(arm2,arm1); parent(shade,arm2); parent(bulb,shade); parent(spot,shade); parent(cab,base)
# small off-axis placement: base rotated a few degrees
base.rotation_euler=(0,0,math.radians(4))
bpy.context.view_layer.update()
# auto-smooth for hard edges via edge split by angle (export-friendly normals)
for o in bpy.context.scene.objects:
    if o.type=='MESH':
        m=o.modifiers.new("ws","WEIGHTED_NORMAL") if False else None
        mod=o.modifiers.new("split","EDGE_SPLIT"); mod.split_angle=math.radians(50); mod.use_edge_sharp=False

objs=[o for o in bpy.context.scene.objects]
meshes=[o for o in objs if o.type=='MESH']
dg=bpy.context.evaluated_depsgraph_get()
tris=sum(sum(len(p.vertices)-2 for p in o.evaluated_get(dg).data.polygons) for o in meshes)
print("TRIS",tris)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D,"lamp.blend"))
import preview
preview.export_glb(objs,os.path.join(D,"lamp.glb"))
if "--render" in sys.argv:
    orig=preview._setup_scene
    preview._setup_scene=lambda samples=48,res=None: orig(24,(480,270))
    spot.hide_render=False
    preview.render_previews(meshes,D,samples=24)
