import bpy, bmesh, math, sys, os, random
from mathutils import Vector
sys.path.insert(0,"/home/oz/project-oz/tools")
import preview
D=os.path.dirname(os.path.abspath(__file__))
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene

def mat(name,col,rough=0.5,metal=0.0,img=None,sheen=0,trans=0,alpha=1.0,ior=1.45,coat=0):
    m=bpy.data.materials.new("M_dresser_"+name); m.use_nodes=True
    nt=m.node_tree; p=nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=(*col,1); p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metal
    if sheen: p.inputs["Sheen Weight"].default_value=sheen
    if trans: p.inputs["Transmission Weight"].default_value=trans; p.inputs["IOR"].default_value=ior
    if coat: p.inputs["Coat Weight"].default_value=coat
    if alpha<1: p.inputs["Alpha"].default_value=alpha
    if img:
        t=nt.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(os.path.join(D,img))
        nt.links.new(t.outputs[0],p.inputs["Base Color"])
    return m
M=dict(
 wood=mat("wood",(0.3,0.15,0.07),0.42,img="wood_dark.png",coat=0.05),
 inner=mat("inner",(0.6,0.45,0.3),0.7,img="wood_light.png"),
 brass=mat("knob",(0.62,0.45,0.22),0.38,1.0),
 glove=mat("glove_leather",(0.42,0.02,0.02),0.32,coat=0.3),
 white=mat("glove_strap",(0.82,0.8,0.76),0.55),
 wrap=mat("handwrap",(0.04,0.04,0.045),0.8,sheen=0.6),
 wrap2=mat("handwrap_red",(0.5,0.05,0.05),0.8,sheen=0.6),
 mesh=mat("shoe_mesh",(0.05,0.18,0.45),0.75,sheen=0.5),
 foam=mat("shoe_foam",(0.82,0.8,0.74),0.6),
 rubber=mat("shoe_outsole",(0.035,0.035,0.04),0.85),
 lace=mat("shoe_lace",(0.8,0.78,0.72),0.7,sheen=0.4),
 bib=mat("bib",(0.9,0.9,0.9),0.65,img="bib.png"),
 gold=mat("medal",(0.85,0.62,0.25),0.3,1.0),
 ribbon=mat("ribbon",(0.06,0.15,0.5),0.45,sheen=0.5),
 lens=mat("goggle_lens",(0.1,0.25,0.45),0.05,trans=0.6,ior=1.5),
 sil=mat("goggle_strap",(0.06,0.08,0.12),0.5),
 cap=mat("swimcap",(0.75,0.55,0.05),0.35),
 towel=mat("towel",(0.55,0.68,0.75),0.95,sheen=1.0),
)
def cube(name,size,loc,m,bev=0.002,segs=2):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object
    o.name=name; o.scale=size; bpy.ops.object.transform_apply(scale=True)
    if bev:
        b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=segs; b.limit_method='ANGLE'
    o.data.materials.append(m); return o
def apply_all(o):
    bpy.context.view_layer.objects.active=o
    for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
def join(objs,name):
    for o in objs: apply_all(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join()
    o=objs[0]; o.name=name; return o
def shade(o,ang=40):
    for p in o.data.polygons: p.use_smooth=True
    try: bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.shade_auto_smooth(angle=math.radians(ang))
    except Exception: pass
def meta(name,elems,m,res=0.008,dec=None):
    mb=bpy.data.metaballs.new(name); mb.resolution=res; mb.render_resolution=res; mb.threshold=0.1
    ob=bpy.data.objects.new(name,mb); sc.collection.objects.link(ob)
    for (loc,rad,sz) in elems:
        e=mb.elements.new(); e.type='ELLIPSOID'; e.co=loc; e.radius=rad; e.size_x,e.size_y,e.size_z=sz; e.stiffness=1.0
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
    bpy.ops.object.convert(target='MESH'); o=bpy.context.object; o.name=name
    if dec:
        d=o.modifiers.new("d","DECIMATE"); d.ratio=dec; apply_all(o)
    o.data.materials.clear(); o.data.materials.append(m); shade(o,60); return o

W,DP,H=0.8,0.45,0.9; T=0.018; PL=0.07; TOP=0.025
# ---------- carcass (front faces +Y) ----------
parts=[]
parts.append(cube("s",(T,DP-0.01,H-TOP-0.0),(-(W/2-T/2),-0.005,(H-TOP)/2),M['wood']))
parts.append(cube("s2",(T,DP-0.01,H-TOP),((W/2-T/2),-0.005,(H-TOP)/2),M['wood']))
parts.append(cube("top",(W+0.03,DP+0.02,TOP),(0,0.005,H-TOP/2),M['wood'],bev=0.004,segs=3))
parts.append(cube("back",(W-2*T,0.008,H-TOP),(0,-DP/2+0.004+0.0,(H-TOP)/2),M['inner'],bev=0))
parts.append(cube("kick",(W-2*T,T,PL),(0,DP/2-0.01-T/2-0.004,PL/2),M['wood']))
parts.append(cube("bot",(W-2*T,DP-0.03,T),(0,0,PL-T/2+0.0),M['inner'],bev=0))
open_h=H-TOP-PL; gap=0.004; rail=0.016
fh=(open_h-2*rail)/3
zs=[]
for i in range(3):
    z0=PL+i*(fh+rail); zs.append(z0)
    if i<2: parts.append(cube("rail%d"%i,(W-2*T,DP-0.03,rail),(0,0,z0+fh+rail/2),M['wood']))
carcass=join(parts,"obj_dresser_body"); shade(carcass)
FRONT=DP/2-0.005
# ---------- drawers ----------
drawers=[]
iw=W-2*T-0.012; idp=DP-0.06; ih=fh-0.05
for i in range(3):
    n=3-i  # drawer 1 = top
    z0=zs[i]
    p=[]
    p.append(cube("f",(W-2*T-2*gap,0.02,fh-2*gap),(0,FRONT-0.01,z0+fh/2),M['wood'],bev=0.003,segs=3))
    yb=FRONT-0.02-idp/2
    p.append(cube("l",(0.012,idp,ih),(-iw/2+0.006,yb,z0+0.012+ih/2),M['inner'],bev=0.001,segs=1))
    p.append(cube("r",(0.012,idp,ih),(iw/2-0.006,yb,z0+0.012+ih/2),M['inner'],bev=0.001,segs=1))
    p.append(cube("bk",(iw-0.024,0.012,ih),(0,FRONT-0.02-idp+0.006,z0+0.012+ih/2),M['inner'],bev=0.001,segs=1))
    p.append(cube("bt",(iw,idp,0.008),(0,yb,z0+0.012),M['inner'],bev=0))
    for sx in (-0.2,0.2):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=0.016,location=(sx,FRONT+0.016,z0+fh/2))
        k=bpy.context.object; k.scale=(1,0.75,1); bpy.ops.object.transform_apply(scale=True)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=0.006,depth=0.014,location=(sx,FRONT+0.004,z0+fh/2),rotation=(math.pi/2,0,0))
        st=bpy.context.object
        for o in (k,st): o.data.materials.append(M['brass']); p.append(o)
    d=join(p,"obj_dresser_drawer_%d"%n); shade(d,35)
    # pivot at front-bottom-center of drawer
    piv=Vector((0,FRONT,z0))
    d.data.transform(__import__('mathutils').Matrix.Translation(-piv)); d.location=piv
    drawers.append((n,d,z0+0.016,yb))
dr={n:(d,zb,yb) for n,d,zb,yb in drawers}

def parent(o,n):
    d=dr[n][0]; mw=o.matrix_world.copy(); o.parent=d; o.matrix_parent_inverse=d.matrix_world.inverted(); 
# ---------- drawer 1: gloves + wraps ----------
d,zb,yb=dr[1]
def glove(x,side,rot):
    s=side
    el=[((0,0.04,0.06),0.075,(1.0,1.15,0.85)),
        ((0,0.10,0.055),0.065,(1.05,0.8,0.85)),
        ((0,0.03,0.085),0.06,(1.0,1.1,0.55)),
        ((s*0.068,0.0,0.05),0.036,(0.75,1.5,0.9)),
        ((0,-0.03,0.058),0.068,(1.0,1.0,0.85)),
        ((0,-0.07,0.055),0.06,(1.0,1.0,0.88)),
        ((0,-0.105,0.055),0.058,(1.0,0.6,0.88))]
    o=meta("obj_dresser_glove_"+("R" if s>0 else "L"),el,M['glove'],res=0.007,dec=0.35)
    o.location=(x,yb+0.01,zb-0.005); o.rotation_euler=(0,0,rot)
    # strap band
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=0.061,depth=0.045,location=(0,-0.085,0.055),rotation=(math.pi/2,0,0))
    b=bpy.context.object; b.scale=(1.0,1.0,0.88); b.name=o.name+"_strap"; b.data.materials.append(M['white'])
    sol=b.modifiers.new("sol","SOLIDIFY"); sol.thickness=0.003
    b.parent=o
    # seam ridge along top
    bpy.ops.mesh.primitive_torus_add(major_radius=0.075,minor_radius=0.0025,major_segments=32,minor_segments=4,location=(0,0.04,0.06),rotation=(0,math.pi/2,0))
    t=bpy.context.object; t.scale=(1,1.3,1.05); t.name=o.name+"_seam"; t.data.materials.append(M['glove']); t.parent=o
    return [o,b,t]
gl=glove(-0.16,1,math.radians(8))+glove(0.03,-1,math.radians(-12))
gl[0].location.z=zb+0.0; gl[3].location.z=zb+0.0
for o in gl:
    if o.parent is None: parent(o,1)
for j,(x,m) in enumerate([(0.24,M['wrap']),(0.29,M['wrap2'])]):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=0.032,depth=0.055,location=(x,yb-0.05+j*0.09,zb+0.032),rotation=(0,math.pi/2,0.3*j))
    w=bpy.context.object; w.name="obj_dresser_handwrap_%d"%(j+1); w.data.materials.append(m)
    bv=w.modifiers.new("b","BEVEL"); bv.width=0.004; bv.segments=2; shade(w); parent(w,1)
# ---------- drawer 2: shoes, bib, medal ----------
d,zb,yb=dr[2]
def shoe(x,rot,flip):
    el=[((0,-0.08,0.045),0.045,(0.9,1.0,1.0)),  # heel counter
        ((0,-0.01,0.05),0.05,(1.0,1.4,0.9)),    # midfoot / opening
        ((0,0.07,0.032),0.042,(1.0,1.5,0.7)),   # forefoot
        ((0,0.12,0.022),0.034,(0.95,1.0,0.6))]  # toe box
    o=meta("obj_dresser_shoe_upper_%s"%flip,el,M['mesh'],res=0.007,dec=0.4)
    o.data.transform(__import__('mathutils').Matrix.Translation((0,0,0.02)))
    sole=cube("obj_dresser_shoe_midsole_%s"%flip,(0.095,0.29,0.03),(0,0.0,0.017),M['foam'],bev=0.012,segs=3)
    out=cube("obj_dresser_shoe_outsole_%s"%flip,(0.093,0.288,0.006),(0,0.0,0.003),M['rubber'],bev=0.003,segs=2)
    ls=[]
    for k in range(5):
        yy=-0.02+k*0.022; zz=0.105-k*0.009
        bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=0.0025,depth=0.05,location=(0,yy,zz),rotation=(math.radians(10),math.pi/2,0))
        l=bpy.context.object; l.data.materials.append(M['lace']); ls.append(l)
    lace=join(ls,"obj_dresser_shoe_laces_%s"%flip)
    for q in (sole,out,lace): q.parent=o
    o.location=(x,yb+0.0,zb); o.rotation_euler=(0,0,rot)
    parent(o,2); return o
s1=shoe(-0.2,math.radians(4),"L"); s2=shoe(-0.08,math.radians(-7),"R")
# bib draped over shoes
bpy.ops.mesh.primitive_plane_add(size=1,location=(-0.14,yb-0.085,zb+0.105),rotation=(math.radians(10),math.radians(-4),math.pi-0.12))
bib=bpy.context.object; bib.scale=(0.2,0.15,1); bpy.ops.object.transform_apply(scale=True)
bib.name="obj_dresser_bib"; bib.data.materials.append(M['bib'])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=6); bpy.ops.object.mode_set(mode='OBJECT')
for v in bib.data.vertices: v.co.z-= 0.02*(v.co.x*5)**2  # drape
sol=bib.modifiers.new("s","SOLIDIFY"); sol.thickness=0.0008; parent(bib,2)
for (px,py) in [(-0.09,0.065),(0.09,0.065)]:
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=0.0025,depth=0.002,location=bib.matrix_world@Vector((px,py,0.002)))
    pn=bpy.context.object; pn.name="obj_dresser_bib_pin"; pn.data.materials.append(M['brass']); parent(pn,2)
# medal + ribbon
bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.035,depth=0.005,location=(0.18,yb-0.03,zb+0.0025))
md=bpy.context.object; md.name="obj_dresser_medal"; md.data.materials.append(M['gold'])
bv=md.modifiers.new("b","BEVEL"); bv.width=0.0012; bv.segments=2
bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.024,depth=0.002,location=(0.18,yb-0.03,zb+0.0055))
inn=bpy.context.object; inn.name="obj_dresser_medal_relief"; inn.data.materials.append(M['gold']); parent(md,2); parent(inn,2)
for k,(ang) in enumerate([0.35,-0.25]):
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0.18+0.04*(k*2-1)+0.0,yb+0.08,zb+0.001),rotation=(0,0,ang))
    r=bpy.context.object; r.scale=(0.025,0.2,1); bpy.ops.object.transform_apply(scale=True)
    r.name="obj_dresser_ribbon_%d"%k; r.data.materials.append(M['ribbon']); r.modifiers.new("s","SOLIDIFY").thickness=0.0008; parent(r,2)
# ---------- drawer 3: goggles, cap, towel ----------
d,zb,yb=dr[3]
tw=cube("obj_dresser_towel",(0.24,0.18,0.06),(-0.17,yb-0.02,zb+0.03),M['towel'],bev=0.022,segs=4)
tw.rotation_euler.z=math.radians(5); parent(tw,3)
cr=cube("obj_dresser_towel_fold",(0.24,0.02,0.055),(-0.17,yb+0.075,zb+0.03),M['towel'],bev=0.009,segs=3); cr.rotation_euler.z=math.radians(5); parent(cr,3)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=0.1,location=(0.07,yb-0.02,zb))
cap=bpy.context.object; cap.scale=(1.0,0.65,0.18); bpy.ops.object.transform_apply(scale=True)
bm=bmesh.new(); bm.from_mesh(cap.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-0.002],context='VERTS'); bm.to_mesh(cap.data); bm.free()
cap.name="obj_dresser_swimcap"; cap.data.materials.append(M['cap']); cap.rotation_euler.z=math.radians(-10); shade(cap); parent(cap,3)
gx,gy=0.23,yb+0.03
gg=[]
for s in (-1,1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.022,minor_radius=0.006,major_segments=24,minor_segments=8,location=(gx+s*0.03,gy,zb+0.008))
    rim=bpy.context.object; rim.scale=(1.2,0.8,1); bpy.ops.object.transform_apply(scale=True); rim.data.materials.append(M['sil']); gg.append(rim)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,radius=0.022,location=(gx+s*0.03,gy,zb+0.01))
    ln=bpy.context.object; ln.scale=(1.15,0.78,0.35); bpy.ops.object.transform_apply(scale=True)
    ln.name="obj_dresser_goggle_lens_%d"%(s+1); ln.data.materials.append(M['lens']); shade(ln); parent(ln,3)
bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=0.003,depth=0.012,location=(gx,gy,zb+0.01),rotation=(0,math.pi/2,0))
br=bpy.context.object; br.data.materials.append(M['sil']); gg.append(br)
gog=join(gg,"obj_dresser_goggles"); shade(gog); parent(gog,3)
bpy.ops.mesh.primitive_torus_add(major_radius=0.075,minor_radius=0.004,major_segments=32,minor_segments=4,location=(gx,gy-0.05,zb+0.003))
st=bpy.context.object; st.scale=(1,0.6,0.5); bpy.ops.object.transform_apply(scale=True); st.name="obj_dresser_goggle_strap"; st.data.materials.append(M['sil']); parent(st,3)

# apply modifiers on all meshes (keep parenting)
for o in list(sc.objects):
    if o.type=='MESH' and o.modifiers: apply_all(o)
allobj=[o for o in sc.objects if o.type=='MESH']
tris=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in allobj)
print("TRIS",tris)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D,"dresser.blend"))
preview.export_glb(allobj,os.path.join(D,"dresser.glb"))
# open drawers for preview
for n,(d,_,_) in dr.items(): d.location.y+=0.30 - 0.04*(n-1)
_o=preview._setup_scene
preview._setup_scene=lambda samples=24,res=(480,270): _o(24,(480,270))
pv=bpy.data.objects.new("PV_turn",None); sc.collection.objects.link(pv)
for o in allobj:
    if o.parent is None: o.parent=pv
pv.rotation_euler.z=math.pi; bpy.context.view_layer.update()
if "--norender" not in sys.argv:
    preview.render_previews(allobj,D,samples=24)
