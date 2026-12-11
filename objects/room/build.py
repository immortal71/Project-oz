import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); T=HERE+"/tex/"
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
COL=bpy.data.collections.new("room"); bpy.context.scene.collection.children.link(COL)
PH=bpy.data.collections.new("layout_placeholders"); bpy.context.scene.collection.children.link(PH)
def img(n,nc=False):
    i=bpy.data.images.load(T+n,check_existing=True)
    if nc: i.colorspace_settings.name="Non-Color"
    return i
def mat(name,col=None,color=(0.5,0.5,0.5),rgh=None,rough=0.6,nrm=None,ns=1.0,metal=0.0,trans=0.0,emis=None,es=0.0,sheen=0.0,alpha=1.0):
    m=bpy.data.materials.new("M_room_"+name); m.use_nodes=True; nt=m.node_tree; p=nt.nodes["Principled BSDF"]
    if col:
        t=nt.nodes.new("ShaderNodeTexImage"); t.image=img(col); nt.links.new(t.outputs[0],p.inputs["Base Color"])
    else: p.inputs["Base Color"].default_value=(*color,1)
    if rgh:
        t=nt.nodes.new("ShaderNodeTexImage"); t.image=img(rgh,True); s=nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(t.outputs[0],s.inputs[0]); nt.links.new(s.outputs[1],p.inputs["Roughness"])
    else: p.inputs["Roughness"].default_value=rough
    if nrm:
        t=nt.nodes.new("ShaderNodeTexImage"); t.image=img(nrm,True); n=nt.nodes.new("ShaderNodeNormalMap"); n.inputs[0].default_value=ns
        nt.links.new(t.outputs[0],n.inputs[1]); nt.links.new(n.outputs[0],p.inputs["Normal"])
    p.inputs["Metallic"].default_value=metal; p.inputs["Transmission Weight"].default_value=trans
    if trans: p.inputs["IOR"].default_value=1.5
    if sheen: p.inputs["Sheen Weight"].default_value=sheen
    if emis:
        t=nt.nodes.new("ShaderNodeTexImage"); t.image=img(emis); t.interpolation="Closest"
        nt.links.new(t.outputs[0],p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value=es
        nt.links.new(t.outputs[0],p.inputs["Base Color"])
    return m
M=dict(plaster=mat("wall_plaster","plaster_col.jpg",rgh="plaster_rgh.jpg",nrm="plaster_nrm.jpg",ns=0.22),
 cut=mat("cutface",color=(0.60,0.56,0.50),rough=0.85),
 floor=mat("floor_planks","floor_col.jpg",rgh="floor_rgh.jpg",nrm="floor_nrm.jpg",ns=0.7),
 woodA=mat("wood","woodA_col.jpg",rgh="woodA_rgh.jpg",nrm="woodA_nrm.jpg",ns=0.5),
 woodB=mat("wood_dark","woodB_col.jpg",rgh="woodB_rgh.jpg",nrm="woodB_nrm.jpg",ns=0.5),
 glass=mat("glass",color=(0.85,0.9,0.92),rough=0.04,trans=1.0),
 brass=mat("brass",color=(0.75,0.55,0.25),rough=0.3,metal=1.0),
 curtain=mat("curtain",color=(0.62,0.55,0.44),rough=0.85,nrm="weave_nrm.jpg",ns=0.4,sheen=0.6),
 duvet=mat("duvet","duvet_col.jpg",rough=0.85,nrm="weave_nrm.jpg",ns=0.5,sheen=0.5),
 sheet=mat("sheet",color=(0.80,0.78,0.73),rough=0.85,nrm="weave_nrm.jpg",ns=0.4,sheen=0.5),
 bag=mat("backpack",color=(0.05,0.07,0.06),rough=0.75,nrm="weave_nrm.jpg",ns=0.5),
 rug=mat("rug","rug_col.jpg",rough=0.9,nrm="rug_nrm.jpg",ns=0.8,sheen=0.4),
 cal=mat("calendar","calendar_col.jpg",rough=0.6),
 doc=mat("doc","doc_col.jpg",rough=0.75),
 card=mat("cardboard","cardboard_col.jpg",rough=0.85),
 label=mat("label","label_col.jpg",rough=0.6),
 tape=mat("tape",color=(0.55,0.40,0.20),rough=0.2),
 arc_body=mat("arcade_body",color=(0.05,0.06,0.10),rough=0.45),
 arc_side=mat("arcade_side",color=(0.12,0.10,0.35),rough=0.4),
 screen=mat("arcade_screen",emis="arcade_screen.png",es=2.5,rough=0.1),
 marquee=mat("arcade_marquee",emis="arcade_marquee.png",es=2.0,rough=0.2),
 marquee2=mat("arcade_marquee_cip",emis="arcade_marquee2.png",es=3.2,rough=0.25),
 tag=mat("pennant_tag","pennant_tag.png",rough=0.85),
 brass2=mat("pennant_brass",color=(0.72,0.52,0.22),rough=0.32,metal=1.0),
 twine=mat("pennant_twine",color=(0.55,0.45,0.30),rough=0.9),
 red=mat("button_red",color=(0.7,0.06,0.05),rough=0.3),
 metal=mat("rod",color=(0.30,0.28,0.26),rough=0.35,metal=1.0),
 book1=mat("book1",color=(0.35,0.10,0.08),rough=0.6),book2=mat("book2",color=(0.12,0.22,0.30),rough=0.6),book3=mat("book3",color=(0.62,0.52,0.34),rough=0.6))
def uvbox(o,scale=1.0,fit=None):
    me=o.data; bm=bmesh.new(); bm.from_mesh(me); uv=bm.loops.layers.uv.verify(); mw=o.matrix_world
    for f in bm.faces:
        n=f.normal; a=max(range(3),key=lambda i:abs(n[i]))
        for l in f.loops:
            w=mw@l.vert.co
            if fit: l[uv].uv=((w.x-fit[0])/fit[2],(w.y-fit[1])/fit[3]); continue
            c=(w.y,w.z) if a==0 else (w.x,w.z) if a==1 else (w.x,w.y)
            l[uv].uv=(c[0]/scale,c[1]/scale)
    bm.to_mesh(me); bm.free()
def box(name,mn,mx,m,bev=0.002,scale=1.0,parent=None,coll=COL):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector([mn[i]+(v.co[i]+0.5)*(mx[i]-mn[i]) for i in range(3)])
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); coll.objects.link(o); me.materials.append(m)
    uvbox(o,scale)
    if bev: b=o.modifiers.new("bev","BEVEL"); b.width=bev; b.segments=2; b.limit_method="ANGLE"
    return o
def join(objs,name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); objs[0].name=name; return objs[0]
def set_origin(o,pt):
    c=bpy.context.scene.cursor; c.location=pt; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
# ---- shell
walls=[box("w_back",(-1.95,1.6,-0.022),(-0.2,1.75,2.7),M["plaster"],0,2.0),
       box("w_b2",(0.8,1.6,-0.022),(1.95,1.75,2.7),M["plaster"],0,2.0),box("w_b3",(-0.2,1.6,-0.022),(0.8,1.75,0.9),M["plaster"],0,2.0),
       box("w_b4",(-0.2,1.6,2.1),(0.8,1.75,2.7),M["plaster"],0,2.0),
       box("w_left",(-1.95,-1.6,-0.022),(-1.8,1.6,2.7),M["plaster"],0,2.0),
       box("w_right",(1.8,-1.6,-0.022),(1.95,1.6,2.7),M["plaster"],0,2.0)]
W=join(walls,"obj_room_walls"); W.data.materials.append(M["cut"])
for f in W.data.polygons:  # cut material on top, front ends and exterior
    c=f.center; n=f.normal
    if (n.z>0.9 and c.z>2.69) or (n.y<-0.9 and c.y<-1.59) or (n.y>0.9 and c.y>1.74) or (abs(n.x)>0.9 and abs(c.x)>1.94) or n.z<-0.9: f.material_index=1
uvbox(W,2.0)
slab=box("obj_room_slab",(-1.95,-1.6,-0.2),(1.95,1.75,-0.022),M["cut"],0.0)
fl=box("obj_room_floor",(-1.8,-1.6,-0.022),(1.8,1.6,0.0),M["floor"],0.0); uvbox(fl,fit=(-1.8,-1.6,3.6,3.2))
# skirting
for nm,mn,mx in [("sk_b",(-1.8,1.585,0),(1.8,1.6,0.085)),("sk_l",(-1.8,-1.6,0),(-1.785,1.6,0.085)),("sk_r",(1.785,-1.6,0),(1.8,1.6,0.085))]:
    box("obj_room_"+nm,mn,mx,M["woodB"],0.003,0.5)
# window frame
fr=[box("f1",(-0.2,1.64,0.9),(-0.14,1.71,2.1),M["woodA"]),box("f2",(0.74,1.64,0.9),(0.8,1.71,2.1),M["woodA"]),
    box("f3",(-0.14,1.64,2.04),(0.74,1.71,2.1),M["woodA"]),box("f4",(-0.14,1.64,0.9),(0.74,1.71,0.96),M["woodA"]),
    box("sill",(-0.28,1.50,0.885),(0.88,1.64,0.915),M["woodA"],0.003)]
join(fr,"obj_room_window_frame")
def sash(name,x0,x1,hx):
    parts=[box(name+"a",(x0,1.645,0.96),(x0+0.05,1.69,2.04),M["woodA"]),box(name+"b",(x1-0.05,1.645,0.96),(x1,1.69,2.04),M["woodA"]),
      box(name+"c",(x0+0.05,1.645,0.96),(x1-0.05,1.69,1.01),M["woodA"]),box(name+"d",(x0+0.05,1.645,1.99),(x1-0.05,1.69,2.04),M["woodA"]),
      box(name+"e",(x0+0.05,1.655,1.66),(x1-0.05,1.68,1.685),M["woodA"]),box(name+"g",(x0+0.05,1.665,1.01),(x1-0.05,1.669,1.99),M["glass"],0)]
    o=join(parts,name); set_origin(o,(hx,1.645,0.96)); return o
sL=sash("obj_room_sash_L",-0.14,0.299,-0.14); sR=sash("obj_room_sash_R",0.301,0.74,0.74)
h=box("handle",(0.31,1.625,1.45),(0.325,1.645,1.56),M["brass"],0.002); h.parent=sR; h.matrix_parent_inverse=sR.matrix_world.inverted(); h.name="obj_room_sash_R_handle"
# curtain rod + curtain
box("obj_room_curtain_rod",(-0.38,1.535,2.19),(0.98,1.55,2.205),M["metal"],0.004)
me=bpy.data.meshes.new("curtain"); bm=bmesh.new(); nx,nz=26,24; V=[]
for j in range(nz+1):
    z=2.19-j*(2.19-0.82)/nz; t=j/nz; row=[]
    for i in range(nx+1):
        u=i/nx; x=0.97-u*(0.24-0.06*t)-0.0*t; y=1.52-0.025*math.sin(u*math.pi*7)*(1+0.3*t)-0.01*t
        row.append(bm.verts.new((x,y,z)))
    V.append(row)
for j in range(nz):
    for i in range(nx): bm.faces.new((V[j][i],V[j][i+1],V[j+1][i+1],V[j+1][i]))
bm.to_mesh(me); bm.free(); cu=bpy.data.objects.new("obj_room_curtain",me); COL.objects.link(cu); me.materials.append(M["curtain"]); uvbox(cu,0.5)
cu.modifiers.new("s","SOLIDIFY").thickness=0.003; [setattr(p,"use_smooth",True) for p in me.polygons]
# bed: x -1.8..0.1, y -1.55..-0.65
bp=[box("hb",(-1.8,-1.57,0),(-1.76,-0.63,0.95),M["woodA"],0.004,0.5),box("fb",(0.06,-1.57,0),(0.1,-0.63,0.6),M["woodA"],0.004,0.5),
    box("r1",(-1.76,-1.57,0.2),(0.06,-1.54,0.34),M["woodA"],0.003,0.5),box("r2",(-1.76,-0.66,0.2),(0.06,-0.63,0.34),M["woodA"],0.003,0.5)]
for x in (-1.8,0.06):
    for y in (-1.6,-0.65): bp.append(box("post",(x,y,0),(x+0.05 if x>0 else x+0.05,y+0.05,1.0 if x<0 else 0.65),M["woodA"],0.004,0.5))
join(bp,"obj_room_bed_frame")
box("obj_room_mattress",(-1.755,-1.535,0.27),(0.055,-0.665,0.45),M["sheet"],0.03)
# duvet grid draped
me=bpy.data.meshes.new("duvet"); bm=bmesh.new(); nu,nv=34,26; V=[]; rnd=random.Random(5)
for i in range(nu+1):
    u=i/nu; x=-1.15+u*1.24; row=[]
    for j in range(nv+1):
        s=(j/nv)*2-1; L=0.45+0.22; d=s*L
        if abs(d)<=0.45: y=-1.1+d; z=0.48
        else: e=abs(d)-0.45; y=-1.1+math.copysign(0.47+0.02*min(e/0.03,1),d); z=0.48-e
        if x>0.07: x2=0.07+0.02; z=min(z,0.48-(x-0.07)*0.0); 
        wr=0.018*math.sin(x*23+s*4)*math.sin(s*7+1.3)+0.012*math.sin(x*41-s*9)
        fold=0.035*math.exp(-((x+1.08)/0.06)**2)  # turned-down roll at head end
        row.append(bm.verts.new((min(x,0.085),y,z+wr*(1 if abs(d)<=0.45 else 0.4)+fold)))
    V.append(row)
for i in range(nu):
    for j in range(nv): bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
bm.to_mesh(me); bm.free(); du=bpy.data.objects.new("obj_room_duvet",me); COL.objects.link(du); me.materials.append(M["duvet"]); uvbox(du,0.6)
du.modifiers.new("s","SOLIDIFY").thickness=0.02; [setattr(p,"use_smooth",True) for p in me.polygons]
# pillow parametric
me=bpy.data.meshes.new("pillow"); bm=bmesh.new(); n=14; top=[]; bot=[]
for side,arr in ((1,top),(-1,bot)):
    for i in range(n+1):
        r=[]
        for j in range(n+1):
            u=i/n*2-1; v=j/n*2-1; h=0.065*(1-abs(u)**2.5)*(1-abs(v)**2.5)
            if side>0: h-=0.02*math.exp(-(u*u+v*v)*3)
            r.append(bm.verts.new((-1.6+u*0.19,-1.1+v*0.3,0.45+0.065+side*h)))
        arr.append(r)
for arr,fl_ in ((top,False),(bot,True)):
    for i in range(n):
        for j in range(n):
            q=(arr[i][j],arr[i+1][j],arr[i+1][j+1],arr[i][j+1]); bm.faces.new(q[::-1] if fl_ else q)
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bm.to_mesh(me); bm.free()
pw=bpy.data.objects.new("obj_room_pillow",me); COL.objects.link(pw); me.materials.append(M["sheet"]); uvbox(pw,0.5); [setattr(p,"use_smooth",True) for p in me.polygons]
pw.rotation_euler.z=math.radians(-6)
# backpack leaning on footboard
bk=[box("bb",(-0.085,-0.15,0),(0.085,0.15,0.44),M["bag"],0.04,0.3),box("bp",(0.085,-0.12,0.04),(0.13,0.12,0.24),M["bag"],0.02,0.3),
    box("bh",(-0.02,-0.04,0.44),(0.02,0.04,0.47),M["bag"],0.008,0.3),box("bz",(0.128,-0.10,0.20),(0.135,0.10,0.21),M["metal"],0.001)]
bag=join(bk,"obj_room_backpack"); set_origin(bag,(0,0,0)); bag.location=(0.24,-1.05,0.0); bag.rotation_euler=(0,math.radians(-12),math.radians(8))
# rug
rg=box("obj_room_rug",(-0.75,-0.5,0),(0.75,0.5,0.006),M["rug"],0.002); uvbox(rg,fit=(-0.75,-0.5,1.5,1.0)); set_origin(rg,(0,0,0)); rg.location=(-0.85,0.45,0); rg.rotation_euler.z=math.radians(3)
# calendar on left wall
cl=box("obj_room_calendar",(-1.8,1.13,1.2),(-1.797,1.43,1.65),M["cal"],0); 
for p in cl.data.polygons: pass
bmc=bmesh.new(); bmc.from_mesh(cl.data); uv=bmc.loops.layers.uv.verify()
for f in bmc.faces:
    for l in f.loops: w=l.vert.co; l[uv].uv=((w.y-1.13)/0.30,(w.z-1.2)/0.45)
bmc.to_mesh(cl.data); bmc.free()
box("obj_room_calendar_nail",(-1.8,1.275,1.66),(-1.79,1.285,1.67),M["metal"],0)
# wall shelves + books
def shelf(name,mn,mx,brk):
    ps=[box(name+"b",mn,mx,M["woodA"],0.003,0.5)]+[box(name+"k",a,b_,M["metal"],0.002) for a,b_ in brk]; return join(ps,name)
shelf("obj_room_shelf_A",(-1.25,1.42,1.53),(-0.75,1.6,1.55),[((-1.17,1.58,1.4),(-1.15,1.6,1.53)),((-0.85,1.58,1.4),(-0.83,1.6,1.53))])
shelf("obj_room_shelf_B",(1.62,-0.85,1.53),(1.8,-0.35,1.55),[((1.78,-0.77,1.4),(1.8,-0.75,1.53)),((1.78,-0.45,1.4),(1.8,-0.43,1.53))])
bks=[];x=-1.22
for i,(w,hh,m) in enumerate([(0.03,0.22,"book1"),(0.025,0.2,"book2"),(0.035,0.24,"book3"),(0.028,0.19,"book2")]):
    bks.append(box("bk",(x,1.44,1.55),(x+w,1.59,1.55+hh),M[m],0.002)); x+=w+0.002
bks.append(box("bk",(1.64,-0.83,1.55),(1.79,-0.6,1.58),M["book1"],0.002)); bks.append(box("bk",(1.645,-0.82,1.58),(1.785,-0.62,1.605),M["book3"],0.002))
join(bks,"obj_room_shelf_books")
# ---- STAIRCASE (straight flight down from the open front edge, x 0.10..1.00)
M.update(tread=mat("stair_tread","tread_col.jpg",rgh="tread_rgh.jpg",nrm="woodA_nrm.jpg",ns=0.4),
         riser=mat("stair_riser",color=(0.72,0.68,0.60),rough=0.55),
         terrazzo=mat("terrazzo","terrazzo_col.jpg",rough=0.3),
         dark=mat("stairwell_dark",color=(0.03,0.032,0.04),rough=0.9),
         rail=mat("handrail","woodB_col.jpg",rgh="woodB_rgh.jpg",nrm="woodB_nrm.jpg",ns=0.3),
         paper=mat("poster_paper_back",color=(0.80,0.78,0.72),rough=0.8),
         plastic=mat("switch_plastic",color=(0.82,0.80,0.74),rough=0.35),
         hole=mat("socket_hole",color=(0.04,0.04,0.04),rough=0.6),
         alu=mat("frame_black",color=(0.04,0.04,0.045),rough=0.38,metal=1.0),
         ptape=mat("poster_tape",color=(0.86,0.82,0.62),rough=0.25,alpha=0.6))
def amat(name,tex,alpha=None,rough=0.6):
    m=mat(name,tex,rough=rough); nt=m.node_tree; p=nt.nodes["Principled BSDF"]; t=[n for n in nt.nodes if n.type=="TEX_IMAGE"][0]
    if alpha: nt.links.new(t.outputs["Alpha"],p.inputs["Alpha"])
    if alpha is not None or m.name.endswith("tape"):
        if hasattr(m,"surface_render_method"): m.surface_render_method="BLENDED"
        else: m.blend_method="BLEND"
    return m
pt=M["ptape"]; pt.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value=0.6
if hasattr(pt,"surface_render_method"): pt.surface_render_method="BLENDED"
R_,G_,N,Y0=0.175,0.27,10,-1.6; K=R_/G_
zt=lambda i:-R_*i; ybk=lambda i:Y0-G_*(i-1); yfr=lambda i:Y0-G_*i
yE=yfr(N); zL=zt(N+1)
def prism(name,prof,x0,x1,m,scale=0.5):
    me=bpy.data.meshes.new(name); bm=bmesh.new()
    a=[bm.verts.new((x0,y,z)) for y,z in prof]; b=[bm.verts.new((x1,y,z)) for y,z in prof]
    bm.faces.new(a); bm.faces.new(b)
    for k in range(len(a)): bm.faces.new((a[k],a[(k+1)%len(a)],b[(k+1)%len(a)],b[k]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); COL.objects.link(o); me.materials.append(m); uvbox(o,scale); return o
def beam(name,p0,p1,w,h,m,bev=0.0):
    p0=Vector(p0); p1=Vector(p1); d=(p1-p0).normalized(); sx=Vector((1,0,0)); up=d.cross(sx)
    if up.z<0: up=-up
    me=bpy.data.meshes.new(name); bm=bmesh.new(); vs=[]
    for p in (p0,p1):
        for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)): vs.append(bm.verts.new(p+sx*a*w/2+up*b*h/2))
    for f in ((0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)): bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); COL.objects.link(o); me.materials.append(m); uvbox(o,0.5)
    if bev: b_=o.modifiers.new("bev","BEVEL"); b_.width=bev; b_.segments=3; b_.limit_method="ANGLE"
    return o
def arc(cy,cz,r,a0,a1,n=4): return [(cy+r*math.cos(math.radians(a0+(a1-a0)*k/n)),cz+r*math.sin(math.radians(a0+(a1-a0)*k/n))) for k in range(n+1)]
XT0,XT1=0.14,0.96   # treads housed between the stringers
for i in range(1,N+1):
    z=zt(i); yb=ybk(i); yn=yfr(i)-0.02; r1,r2,TH=0.013,0.006,0.04   # 2 cm nosing past the riser face
    prof=[(yb,z),(yb,z-TH)]+arc(yn+r2,z-TH+r2,r2,270,180)+arc(yn+r1,z-r1,r1,180,90)
    tr=prism("t",prof,XT0,XT1,M["tread"])
    bm=bmesh.new(); bm.from_mesh(tr.data); uv=bm.loops.layers.uv.verify(); flip=(i%2==0)
    for f in bm.faces:
        if f.normal.z>0.5:
            for l in f.loops:
                u=(l.vert.co.x-XT0)/(XT1-XT0); l[uv].uv=((1-u) if flip else u,1-(l.vert.co.y-yn)/(yb-yn))
    bm.to_mesh(tr.data); bm.free()
    b_=tr.modifiers.new("bev","BEVEL"); b_.width=0.002; b_.segments=2; b_.limit_method="ANGLE"
    ri=box("r",(XT0,yfr(i),zt(i+1)-0.04),(XT1,yfr(i)+0.02,z-TH),M["riser"],0.0015,0.5)
    st=join([tr,ri],"step_%02d"%i); set_origin(st,(0.55,(yb+yfr(i))/2,z))
# structure: plastered RCC waist slab, two closed wooden stringers, plastered side wall below the right stringer
zline=lambda y:-0.215+K*(y-Y0); ztop=lambda y:min(K*(y-Y0)+0.075,0.0)
prism("obj_room_stair_soffit",[(Y0,zline(Y0)),(yE,zline(yE)),(yE,zline(yE)-0.17),(Y0,zline(Y0)-0.17)],0.10,1.00,M["plaster"],2.0)
sprof=[(Y0,0.0),(Y0-0.075/K,0.0),(yE,ztop(yE)),(yE,zline(yE)-0.17),(Y0,zline(Y0)-0.17)]
for nm,x0 in (("L",0.10),("R",0.96)):
    s_=prism("obj_room_stair_stringer_"+nm,sprof,x0,x0+0.04,M["woodB"])
    b_=s_.modifiers.new("bev","BEVEL"); b_.width=0.003; b_.segments=2; b_.limit_method="ANGLE"
sw=prism("obj_room_stair_sidewall",[(Y0,0.0),(Y0-0.075/K,0.0),(yE,ztop(yE)),(yE-1.3,ztop(yE)),(yE-1.3,zL-0.25),(Y0,zL-0.25)],1.00,1.12,M["plaster"],2.0)
# lower landing: terrazzo, fades to darkness away from the flight
ld=box("obj_room_stair_landing",(-0.40,yE-1.3,zL-0.25),(1.00,yE+0.3,zL),M["dark"],0.0)
ld.data.materials.append(M["terrazzo"]); bm=bmesh.new(); bm.from_mesh(ld.data); uv=bm.loops.layers.uv.verify()
for f in bm.faces:
    if f.normal.z>0.5:
        f.material_index=1
        for l in f.loops: l[uv].uv=((l.vert.co.x+0.40)/1.4,(l.vert.co.y-(yE-1.3))/1.6)
bm.to_mesh(ld.data); bm.free()
# balustrade on the open (left) side: newels, square balusters (2 per tread), sloped handrail
HR=0.90; hz=lambda y:K*(y-Y0)+HR
rail=[box("nt",(0.08,-1.70,-0.30),(0.16,-1.62,1.00),M["rail"],0.004,0.5),box("ntc",(0.072,-1.708,1.00),(0.168,-1.612,1.035),M["rail"],0.006,0.5),
      box("nb",(0.08,yE-0.08,zL),(0.16,yE,hz(yE)+0.10),M["rail"],0.004,0.5),box("nbc",(0.072,yE-0.088,hz(yE)+0.10),(0.168,yE+0.008,hz(yE)+0.135),M["rail"],0.006,0.5)]
rail.append(beam("hr",(0.12,-1.70,hz(-1.70)),(0.12,yE,hz(yE)),0.058,0.05,M["rail"],0.012))
for i in range(1,N+1):
    for f_ in (0.25,0.75):
        y=ybk(i)-G_*f_
        if y>-1.72: continue
        rail.append(box("bal",(0.106,y-0.015,ztop(y)-0.005),(0.134,y+0.015,hz(y)-0.02),M["rail"],0.003,0.5))
join(rail,"obj_room_stair_balustrade")
# ---- WALL DETAILS: scuff decals, switch plate (right wall near the stair head), socket + switch near the desk (left wall)
def decal(name,tex,x,y0,y1,z0,z1,nx):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); vs=[bm.verts.new((x,y,z)) for y,z in ((y0,z0),(y1,z0),(y1,z1),(y0,z1))]
    f=bm.faces.new(vs if nx>0 else vs[::-1]); uv=bm.loops.layers.uv.verify()
    for l in f.loops: l[uv].uv=((l.vert.co.y-y0)/(y1-y0),(l.vert.co.z-z0)/(z1-z0))
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); COL.objects.link(o); me.materials.append(amat(name,tex,alpha=True,rough=0.75)); return o
decal("obj_room_scuff_bed","scuff_bed.png",-1.7985,-1.50,-0.70,0.86,1.14,1)
decal("obj_room_scuff_switch","scuff_switch.png",1.7985,-1.48,-1.22,1.10,1.40,-1)
sp=[box("pl",(1.789,-1.41,1.19),(1.8,-1.29,1.31),M["plastic"],0.003)]
for yy in (-1.38,-1.335):
    sp.append(box("rk",(1.783,yy,1.232),(1.789,yy+0.035,1.268),M["plastic"],0.0015))
join(sp,"obj_room_switch_plate")
so=[box("pl",(-1.8,0.90,0.25),(-1.789,1.07,0.35),M["plastic"],0.003),box("rk",(-1.789,1.03,0.283),(-1.783,1.055,0.317),M["plastic"],0.0015)]
for yy,zz,s_ in ((0.955,0.318,0.006),(0.935,0.285,0.004),(0.975,0.285,0.004)):
    so.append(box("h",(-1.7895,yy-s_,zz-s_),(-1.7885,yy+s_,zz+s_),M["hole"],0))
join(so,"obj_room_socket")
# ---- POSTERS (local frame: wall at y=0, front faces -Y, origin bottom-centre; rot_z like layout.json)
def place(o,loc,rz,tilt):
    o.rotation_euler=(0,math.radians(tilt),math.radians(rz)); o.location=loc
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
def sheet(name,w,h,m,y,nu=1,nv=1,curl=None):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); V=[]
    for i in range(nu+1):
        r=[]
        for j in range(nv+1):
            u=i/nu; v=j/nv; d=0.0
            if curl: d=max(0.0,(u-curl)/(1-curl)+((1-curl)-v)/(1-curl)-1.0)
            r.append(bm.verts.new(((u-0.5)*w-0.004*d,y-0.045*d*d,v*h+0.006*d)))
        V.append(r)
    uv=bm.loops.layers.uv.verify()
    for i in range(nu):
        for j in range(nv):
            f=bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
            for l,(a,b) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))): l[uv].uv=(a/nu,b/nv)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for f in bm.faces:
        if f.normal.y>0: f.normal_flip()
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); COL.objects.link(o); me.materials.append(m)
    if nu>1: [setattr(p,"use_smooth",True) for p in me.polygons]
    return o
def framed(name,w,h,tex,fm,fw,fd,loc,rz,tilt):
    ps=[sheet(name+"_p",w,h,mat("poster_"+name,tex,rough=0.55),-0.008)]
    ps+=[box("fr",(-w/2-fw,-fd,-fw),(w/2+fw,0,0),fm,0.002,0.4),box("fr",(-w/2-fw,-fd,h),(w/2+fw,0,h+fw),fm,0.002,0.4),
         box("fr",(-w/2-fw,-fd,0),(-w/2,0,h),fm,0.002,0.4),box("fr",(w/2,-fd,0),(w/2+fw,0,h),fm,0.002,0.4),
         box("bk",(-w/2,-0.006,0),(w/2,-0.001,h),M["paper"],0),box("gl",(-w/2,-fd+0.004,0),(w/2,-fd+0.006,h),M["glass"],0)]
    o=join(ps,"obj_room_poster_"+name); set_origin(o,(0,0,-fw)); place(o,loc,rz,tilt); return o
framed("neuron",0.40,0.60,"poster_neuron.jpg",M["woodA"],0.022,0.024,(-1.8,-1.10,1.30),90,0.7)
framed("chess",0.45,0.60,"poster_chess.jpg",M["alu"],0.012,0.018,(1.8,0.86,1.36),-90,-0.3)
# taped astronomy print, bottom-right corner curled off the wall, its tape left behind
st_=sheet("stars_p",0.36,0.54,mat("poster_stars","poster_stars.jpg",rough=0.6),-0.0009,12,18,curl=0.78)
tp=[]
for (x,z,a,peel) in ((-0.17,0.53,40,0),(0.17,0.53,-38,0),(-0.17,0.01,-42,0),(0.185,-0.005,35,1)):
    t=box("tape",(-0.03,-0.0016,-0.009),(0.03,-0.0012,0.009),M["ptape"],0)
    t.rotation_euler=(0,math.radians(a),0); t.location=(x,0,z+(0.0 if not peel else 0.0)); tp.append(t)
for t in tp:
    bpy.ops.object.select_all(action="DESELECT"); t.select_set(True); bpy.context.view_layer.objects.active=t; bpy.ops.object.transform_apply(location=True,rotation=True)
pc=join([st_]+tp,"obj_room_poster_stars"); set_origin(pc,(0,0,0)); place(pc,(-0.47,1.6,1.45),0,-1.1)
# props on steps
z1=-0.175; me=bpy.data.meshes.new("doc"); bm=bmesh.new(); nxd,nyd=6,8; V=[]
for i in range(nxd+1):
    r=[]
    for j in range(nyd+1):
        u=i/nxd; v=j/nyd; z=0.004*max(0,(u-0.7)/0.3)**2*max(0,(v-0.6)/0.4)*3
        r.append(bm.verts.new(((u-0.5)*0.21,(v-0.5)*0.297,0.0006+z)))
    V.append(r)
uvl=bm.loops.layers.uv.verify()
for i in range(nxd):
    for j in range(nyd):
        f=bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
for f in bm.faces:
    for l in f.loops: l[uvl].uv=(l.vert.co.x/0.21+0.5,l.vert.co.y/0.297+0.5)
bm.to_mesh(me); bm.free(); doc=bpy.data.objects.new("step_prop_bank_doc",me); COL.objects.link(doc); me.materials.append(M["doc"])
doc.location=(0.45,-1.735,z1); doc.rotation_euler.z=math.radians(78)
z2=-0.35; bx=[box("c",(-0.15,-0.11,0),(0.15,0.11,0.19),M["card"],0.004,0.4),box("tp",(-0.152,-0.025,0.188),(0.152,0.025,0.1915),M["tape"],0.0005),
    box("lb",(-0.12,-0.0,0.1912),(-0.02,0.07,0.1918),M["label"],0)]
lb=bx[2]; bml=bmesh.new(); bml.from_mesh(lb.data); uv=bml.loops.layers.uv.verify()
for f in bml.faces:
    for l in f.loops: w=l.vert.co; l[uv].uv=((w.x+0.12)/0.10,(w.y)/0.07)
bml.to_mesh(lb.data); bml.free(); lb.location.y=-0.08; lb.location.x=0.13
bxo=join(bx,"step_prop_box"); set_origin(bxo,(0,0,0)); bxo.location=(0.62,-2.005,z2); bxo.rotation_euler.z=math.radians(-9)
z3=-0.525; a=[box("sideL",(-0.065,-0.07,0),(-0.059,0.07,0.25),M["arc_side"],0.001),box("sideR",(0.059,-0.07,0),(0.065,0.07,0.25),M["arc_side"],0.001),
   box("back",(-0.059,0.05,0),(0.059,0.07,0.25),M["arc_body"],0.001),box("base",(-0.059,-0.06,0),(0.059,0.05,0.10),M["arc_body"],0.001),
   box("cp",(-0.059,-0.075,0.10),(0.059,0.0,0.115),M["arc_body"],0.001),box("scr",(-0.05,0.0,0.12),(0.05,0.004,0.20),M["screen"],0),
   box("mq",(-0.059,-0.01,0.21),(0.059,0.0,0.24),M["marquee"],0),box("top",(-0.059,-0.02,0.24),(0.059,0.07,0.25),M["arc_body"],0.001),
   box("mf",(-0.07,-0.015,0.25),(0.07,0.05,0.30),M["arc_body"],0.0015),box("mp",(-0.066,-0.0158,0.2515),(0.066,-0.015,0.2986),M["marquee2"],0),
   box("joy",(-0.03,-0.05,0.115),(-0.025,-0.045,0.135),M["metal"],0),box("knob",(-0.0335,-0.0515,0.133),(-0.0215,-0.0435,0.143),M["red"],0.003),
   box("b1",(0.01,-0.05,0.115),(0.02,-0.04,0.12),M["red"],0.002),box("b2",(0.03,-0.05,0.115),(0.04,-0.04,0.12),M["red"],0.002)]
for o in a:
    if o.name.startswith(("scr","mq")):
        bm=bmesh.new(); bm.from_mesh(o.data); uv=bm.loops.layers.uv.verify()
        for f in bm.faces:
            for l in f.loops: w=l.vert.co; l[uv].uv=((w.x+0.059)/0.118,(w.z-(0.12 if o.name.startswith("scr") else 0.21))/(0.08 if o.name.startswith("scr") else 0.03))
        bm.to_mesh(o.data); bm.free()
for o in a:
    if o.name.startswith("mp"):
        bm=bmesh.new(); bm.from_mesh(o.data); uv=bm.loops.layers.uv.verify()
        for f in bm.faces:
            for l in f.loops: w=l.vert.co; l[uv].uv=((w.x+0.066)/0.132,(w.z-0.2515)/0.0471)
        bm.to_mesh(o.data); bm.free()
ar=join(a,"step_prop_arcade"); set_origin(ar,(0,0,0)); ar.location=(0.40,-2.275,z3); ar.rotation_euler.z=math.radians(-14)
# ---- pennant hook (back wall above desk) + tag + empty slot
def cyl(name,p0,p1,r,m,n=12):
    p0=Vector(p0);p1=Vector(p1);d=p1-p0; bm=bmesh.new()
    bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r,depth=d.length,matrix=Vector((0,0,1)).rotation_difference(d).to_matrix().to_4x4())
    for v in bm.verts: v.co+= (p0+p1)/2
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); COL.objects.link(o); me.materials.append(m); return o
HX,HZ=-1.42,1.80   # wall point (back wall y=1.6, left of shelf_A which starts x -1.25)
hp=[cyl("plate",(0,0,0),(0,-0.0045,0),0.019,M["brass2"],24),cyl("boss",(0,-0.0045,0),(0,-0.0065,0),0.009,M["brass2"],16),
    cyl("arm",(0,-0.006,0),(0,-0.046,0),0.0028,M["brass2"],10),cyl("tip",(0,-0.046,0),(0,-0.046,0.026),0.0028,M["brass2"],10),
    cyl("knob",(0,-0.046,0.026),(0,-0.046,0.0295),0.0048,M["brass2"],12)]
for sx in (-0.012,0.012): hp.append(cyl("scr",(sx,-0.0045,0.0),(sx,-0.0056,0.0),0.0028,M["metal"],8))
hk=join(hp,"obj_room_pennant_hook"); set_origin(hk,(0,0,0)); hk.location=(HX,1.6,HZ)
hk.rotation_euler.z=math.radians(0.0)
# tag: twine loop over the arm, small kraft tag hanging, swung ~9 deg (built in world coords, origin then set to the loop top)
TX,TY,TZ=HX+0.0035,1.6-0.024,HZ
loop=cyl("loop",(TX,TY,TZ+0.0028),(TX,TY,TZ-0.030),0.0005,M["twine"],6)
tg=box("tagbody",(-0.011,-0.0004,-0.0165),(0.011,0.0004,0.0165),M["tag"],0.0002)
bm=bmesh.new(); bm.from_mesh(tg.data); uv=bm.loops.layers.uv.verify()
for f in bm.faces:
    for l in f.loops: w=l.vert.co; l[uv].uv=((w.x+0.011)/0.022,(w.z+0.0165)/0.033)
bm.to_mesh(tg.data); bm.free()
tg.rotation_euler=(math.radians(-4),0,math.radians(9)); tg.location=(TX,TY-0.0005,TZ-0.0465)
bpy.ops.object.select_all(action="DESELECT"); tg.select_set(True); bpy.context.view_layer.objects.active=tg
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
tag=join([tg,loop],"obj_room_pennant_tag"); set_origin(tag,(TX,TY,TZ))
sl=bpy.data.objects.new("obj_room_pennant_slot",None); sl.empty_display_type="ARROWS"; sl.empty_display_size=0.05; COL.objects.link(sl)
sl.location=(HX,1.6-0.0475,HZ+0.0265); sl["pennant_max_size_m"]=[0.32,0.12]; sl["note"]="top-centre of a pennant, hangs from the hook knob; pennant plane parallel to back wall, -Z down"
for ch in (tag,sl):
    ch.parent=hk; ch.matrix_parent_inverse=hk.matrix_world.inverted()
# placeholders
lay=json.load(open(HERE+"/layout.json"))
for k,v in lay["objects"].items():
    e=bpy.data.objects.new("ph_"+k,None); e.empty_display_type="ARROWS"; e.empty_display_size=0.2; PH.objects.link(e)
    e.location=v["pos"]; e.rotation_euler.z=math.radians(v["rot_z_deg"])
bpy.ops.object.select_all(action="DESELECT")
# tri count
dg=bpy.context.evaluated_depsgraph_get(); tris=0
for o in COL.all_objects:
    if o.type=="MESH": e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); tris+=len(m.loop_triangles); e.to_mesh_clear()
print("TRIS",tris)
bpy.ops.wm.save_as_mainfile(filepath=HERE+"/room.blend")
sys.path.insert(0,"/home/oz/project-oz/tools"); from preview import export_glb
export_glb(list(COL.all_objects)+list(PH.all_objects),HERE+"/room.glb")
