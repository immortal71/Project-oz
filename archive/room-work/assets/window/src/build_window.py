import bpy, bmesh, math, random, sys
from mathutils import Vector
random.seed(11)
D='/home/agent/work/w2_window/win/'
OUT='/mnt/project-files/room-work/assets/window/'
ORG=Vector((0.3,1.6,0))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
COLS={}
def coll(n):
    c=bpy.data.collections.new(n); sc.collection.children.link(c); COLS[n]=c; return c
for n in ('window','curtain','view','lightpane'): coll(n)
def img(p,cs='sRGB'):
    i=bpy.data.images.load(D+p); i.colorspace_settings.name=cs; return i
def newmat(name,base=(0.5,0.5,0.5,1),rough=0.5,metal=0.0,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=base; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for k,v in kw.items():
        if k in b.inputs: b.inputs[k].default_value=v
    return m
def tex_to(m,inp,image,cs='sRGB',scale=None):
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=image
    nt.links.new(t.outputs['Color'],b.inputs[inp]); return t
# ---- materials
M={}
M['alu']=newmat('M_window_alu_black',(0.018,0.018,0.020,1),0.42,0.25)
M['gasket']=newmat('M_window_gasket',(0.01,0.01,0.01,1),0.75,0.0)
M['hw']=newmat('M_window_hardware_black',(0.012,0.012,0.014,1),0.30,0.6)
M['rod']=newmat('M_curtain_rod_black',(0.014,0.014,0.016,1),0.38,0.7)
M['rope']=newmat('M_curtain_tieback_rope',(0.62,0.55,0.43,1),0.85,0.0)
M['stone']=newmat('M_window_sill_stone',(1,1,1,1),0.4,0.0); tex_to(M['stone'],'Base Color',img('sill_stone.png')); tex_to(M['stone'],'Roughness',img('sill_rough.png','Non-Color'))
g=newmat('M_window_glass',(0.93,0.98,0.97,1),0.02,0.0); g.blend_method='BLEND' if hasattr(g,'blend_method') else None
gb=g.node_tree.nodes['Principled BSDF']; gb.inputs['Alpha'].default_value=0.14; gb.inputs['IOR'].default_value=1.45
M['glass']=g
M['curtain']=newmat('M_curtain_linen_sheer',(1,1,1,1),0.9,0.0); t=tex_to(M['curtain'],'Base Color',img('linen_sheer.png')); M['curtain'].node_tree.links.new(t.outputs['Alpha'],M['curtain'].node_tree.nodes['Principled BSDF'].inputs['Alpha'])
M['hem']=newmat('M_curtain_linen_hem',(1,1,1,1),0.9,0.0); t=tex_to(M['hem'],'Base Color',img('linen_hem.png')); M['hem'].node_tree.links.new(t.outputs['Alpha'],M['hem'].node_tree.nodes['Principled BSDF'].inputs['Alpha'])
for k in ('curtain','hem','glass'):
    M[k].surface_render_method='BLENDED' if hasattr(M[k],'surface_render_method') else None
def emis(name,image,strength=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(0,0,0,1)
    t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=image
    m.node_tree.links.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=strength; return m
M['view']=emis('M_outside_view_backdrop',img('backdrop_2048x1024.png'))
M['ground']=emis('M_outside_view_ground',img('ground_1024.png'))
M['pane']=bpy.data.materials.new('M_window_lightpane'); M['pane'].use_nodes=True
pb=M['pane'].node_tree.nodes['Principled BSDF']; pb.inputs['Base Color'].default_value=(0,0,0,1); pb.inputs['Emission Color'].default_value=(1.0,0.93,0.80,1); pb.inputs['Emission Strength'].default_value=1.0; pb.inputs['Alpha'].default_value=0.35
# ---- helpers
def link(o,cn):
    for c in o.users_collection: c.objects.unlink(o)
    COLS[cn].objects.link(o)
def mk(name,bm,mat,cn,smooth=False):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); COLS[cn].objects.link(o)
    if mat: me.materials.append(mat)
    for p in me.polygons: p.use_smooth=smooth
    return o
def box(name,mn,mx,mat,cn='window',bev=0.0015,parts=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector([mn[i]+(v.co[i]+0.5)*(mx[i]-mn[i]) for i in range(3)])
    # box UV
    uv=bm.loops.layers.uv.verify()
    for f in bm.faces:
        n=f.normal; a=max(range(3),key=lambda i:abs(n[i]))
        for l in f.loops:
            w=l.vert.co; c=(w.y,w.z) if a==0 else (w.x,w.z) if a==1 else (w.x,w.y); l[uv].uv=(c[0]/0.5,c[1]/0.5)
    o=mk(name,bm,mat,cn)
    if bev:
        b=o.modifiers.new('bev','BEVEL'); b.width=bev; b.segments=2; b.limit_method='ANGLE'
    return o
def apply_mods(o):
    bpy.context.view_layer.objects.active=o
    for m in list(o.modifiers): 
        with bpy.context.temp_override(object=o): bpy.ops.object.modifier_apply(modifier=m.name)
def join(objs,name):
    for o in objs: apply_mods(o)
    with bpy.context.temp_override(active_object=objs[0],selected_editable_objects=objs): bpy.ops.object.join()
    objs[0].name=name; objs[0].data.name=name; return objs[0]
def cyl(name,p0,p1,r,mat,cn,seg=24,caps=True):
    p0=Vector(p0); p1=Vector(p1); bm=bmesh.new()
    d=(p1-p0); L=d.length
    bmesh.ops.create_cone(bm,cap_ends=caps,segments=seg,radius1=r,radius2=r,depth=L)
    q=Vector((0,0,1)).rotation_difference(d.normalized()); bmesh.ops.rotate(bm,verts=bm.verts,matrix=q.to_matrix(),cent=(0,0,0))
    bmesh.ops.translate(bm,verts=bm.verts,vec=(p0+p1)/2)
    o=mk(name,bm,mat,cn,smooth=True); return o
def sphere(name,c,r,mat,cn):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=12,radius=r); bmesh.ops.translate(bm,verts=bm.verts,vec=c)
    return mk(name,bm,mat,cn,smooth=True)
# ================= WINDOW =================
X0,X1=-0.204,0.804; Z0,Z1=0.93,2.104; YF,YB=1.68,1.74   # frame depth room side YF .. outer YB
fw=0.045
parts=[box('jL',(X0,YF,Z0),(X0+fw+0.004,YB,Z1),M['alu']),box('jR',(X1-fw-0.004,YF,Z0),(X1,YB,Z1),M['alu']),
       box('head',(X0,YF,Z1-fw),(X1,YB,Z1),M['alu']),box('bot',(X0,YF,Z0),(X1,YB,Z0+fw+0.01),M['alu']),
       box('mull',(0.345,YF,Z0+fw),(0.388,YB,Z1-fw),M['alu'])]
# sash
SX0,SX1=0.391,0.752; SZ0,SZ1=Z0+fw+0.0035,Z1-fw-0.0035; sy0,sy1=1.676,1.735; sw=0.038
gk=0.004
parts+=[box('gk_a',(SX0-gk,1.70,SZ0-gk),(SX1+gk,1.72,SZ0),M['gasket'],bev=0),box('gk_b',(SX0-gk,1.70,SZ1),(SX1+gk,1.72,SZ1+gk),M['gasket'],bev=0),
        box('gk_c',(SX0-gk,1.70,SZ0),(SX0,1.72,SZ1),M['gasket'],bev=0),box('gk_d',(SX1,1.70,SZ0),(SX1+gk,1.72,SZ1),M['gasket'],bev=0)]
parts+=[box('sL',(SX0,sy0,SZ0),(SX0+sw,sy1,SZ1),M['alu']),box('sR',(SX1-sw,sy0,SZ0),(SX1,sy1,SZ1),M['alu']),
        box('sT',(SX0+sw,sy0,SZ1-sw),(SX1-sw,sy1,SZ1),M['alu']),box('sB',(SX0+sw,sy0,SZ0),(SX1-sw,sy1,SZ0+sw+0.012),M['alu'])]
# inner step lines (rebate shadow gaps) on fixed frame: glazing bead
for nm,mn,mx in [('bd1',(-0.159,YF-0.002,Z0+fw),(-0.153,YF+0.004,Z1-fw)),('bd2',(0.345,YF-0.002,Z0+fw),(0.351,YF+0.004,Z1-fw))]:
    parts.append(box(nm,mn,mx,M['gasket'],bev=0))
frame=join(parts,'window_frame_aluminium')
# glazing: double sheets (4 mm) with cavity
gl=[]
for nm,x0,x1,z0,z1 in [('fix',-0.150,0.348,Z0+0.040,Z1-0.040),('sash',SX0+0.026,SX1-0.026,SZ0+0.026,SZ1-0.026)]:
    gl+= [box('g_%s_in'%nm,(x0,1.697,z0),(x1,1.701,z1),M['glass'],bev=0),box('g_%s_out'%nm,(x0,1.717,z0),(x1,1.721,z1),M['glass'],bev=0)]
    gl+= [box('sp_%s'%nm,(x0,1.701,z0),(x1,1.717,z0+0.012),M['hw'],bev=0),box('sp2_%s'%nm,(x0,1.701,z1-0.012),(x1,1.717,z1),M['hw'],bev=0)]
glass_in=[o for o in gl if o.name.startswith('g_')]; spac=[o for o in gl if o.name.startswith('sp')]
glass=join(glass_in,'window_glass'); spc=join(spac,'window_glass_spacer')
# handle (tilt-turn lever) on sash left stile
hx=SX0+sw*0.5
hw=[box('ros',(hx-0.014,sy0-0.006,1.405),(hx+0.014,sy0,1.545),M['hw'],bev=0.003),
    cyl('spin',(hx,sy0-0.006,1.475),(hx,sy0-0.022,1.475),0.006,M['hw'],'window'),
    box('lev',(hx-0.007,sy0-0.032,1.36),(hx+0.007,sy0-0.016,1.482),M['hw'],bev=0.004)]
hw=[o for o in hw]; handle=join(hw,'window_handle')
# sill (stone): extends 5 cm into room
sill=box('window_sill_stone',(-0.235,1.55,0.895),(0.835,1.775,0.93),M['stone'],bev=0.003)
# light pane (emissive, in opening just outside the glazing)
bm=bmesh.new(); 
for (x,z) in [(-0.15,0.975),(0.752+0.0,0.975),(0.752,2.059),(-0.15,2.059)]: bm.verts.new((x,1.745,z))
pf=bm.faces.new(list(bm.verts)); uvl=bm.loops.layers.uv.verify()
for l,(u,v) in zip(pf.loops,[(0,0),(1,0),(1,1),(0,1)]): l[uvl].uv=(u,v)
pane=mk('window_lightpane',bm,M['pane'],'lightpane'); 
for o,cn in ((frame,'window'),(glass,'window'),(spc,'window'),(handle,'window'),(sill,'window')): pass
# ================= OUTSIDE VIEW =================
def cylinder_view():
    cx,cy=0.3,1.75; R=7.0; A=math.radians(38.4); z0,z1=-1.5,3.2; n=96
    bm=bmesh.new(); uv=bm.loops.layers.uv.verify(); rows=[]
    for i in range(n+1):
        a=-A+2*A*i/n; x=cx+R*math.sin(a); y=cy+R*math.cos(a)
        rows.append((bm.verts.new((x,y,z0)),bm.verts.new((x,y,z1)),i/n))
    for i in range(n):
        a,b=rows[i],rows[i+1]
        f=bm.faces.new((a[0],b[0],b[1],a[1]))   # winding => normal toward axis (-Y side)
        for l in f.loops:
            u=[a[2],b[2]][0 if l.vert in (a[0],a[1]) else 1]; v=0 if l.vert.co.z<0 else 1; l[uv].uv=(u,v)
    # sky skirt above the textured band (repeats the top texel row) so high rays never see the void
    up=[]
    for i in range(n+1):
        a=-A+2*A*i/n; x=cx+R*math.sin(a); y=cy+R*math.cos(a); up.append((bm.verts.new((x,y,z1)),bm.verts.new((x,y,14.0)),i/n))
    for i in range(n):
        a,b=up[i],up[i+1]; f=bm.faces.new((a[0],b[0],b[1],a[1]))
        for l in f.loops:
            u=[a[2],b[2]][0 if l.vert in (a[0],a[1]) else 1]; l[uv].uv=(u,0.999)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    return mk('outside_view_cylinder',bm,M['view'],'view',smooth=True)
cv=cylinder_view()
# check normals point toward axis (-y)
nz=sum(p.normal.y for p in cv.data.polygons)
if nz>0:
    bm=bmesh.new(); bm.from_mesh(cv.data); bmesh.ops.reverse_faces(bm,faces=bm.faces); bm.to_mesh(cv.data); bm.free()
bm=bmesh.new(); uvl=bm.loops.layers.uv.verify(); R=7.0
vs=[bm.verts.new((0.3+x,1.75+y,-1.5)) for x,y in [(-R,-R),(R,-R),(R,R),(-R,R)]]
f=bm.faces.new(vs)
for l,(u,v) in zip(f.loops,[(0,0),(1,0),(1,1),(0,1)]): l[uvl].uv=(u,v)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
gd=mk('outside_view_ground',bm,M['ground'],'view')
if gd.data.polygons[0].normal.z<0:
    b2=bmesh.new(); b2.from_mesh(gd.data); bmesh.ops.reverse_faces(b2,faces=b2.faces); b2.to_mesh(gd.data); b2.free()
# ================= CURTAIN =================
ROD_Z=2.225; ROD_Y=1.50; rodx0,rodx1=-0.34,0.985
rod=[cyl('rod',(rodx0,ROD_Y,ROD_Z),(rodx1,ROD_Y,ROD_Z),0.0125,M['rod'],'curtain')]
for x in (rodx0,rodx1): rod.append(sphere('fin',(x+(-0.012 if x<0 else 0.012),ROD_Y,ROD_Z),0.024,M['rod'],'curtain'))
for x in (-0.30,0.30,0.935):
    rod.append(box('br_arm',(x-0.008,ROD_Y,ROD_Z-0.011),(x+0.008,1.6,ROD_Z+0.011),M['rod'],'curtain',bev=0.003))
    rod.append(cyl('br_cap',(x,1.600,ROD_Z),(x,1.592,ROD_Z),0.026,M['rod'],'curtain',32))
    rod.append(cyl('br_sc',(x,ROD_Y,ROD_Z-0.018),(x,ROD_Y,ROD_Z-0.011),0.004,M['rod'],'curtain',8))
# --- fold surface
L_FLAT=0.86; ZT=2.19; ZB=0.018; ZC=1.08
NS,NZ=112,72
def sstep(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def prof(z):
    if z>=ZC:
        t=(ZT-z)/(ZT-ZC)           # 0 top .. 1 cinch
        e=t**1.5
        w=0.46+(0.19-0.46)*e; cx=0.75+(0.875-0.75)*e
    else:
        t=(ZC-z)/(ZC-ZB); e=sstep(0,1,t)**0.9
        w=0.19+(0.50-0.19)*e; cx=0.875+(0.73-0.875)*e
    return w,cx
def nfold(z):
    w,_=prof(z); return max(3.3,w*19.0)
def shape(s,N,ph,z):
    th=2*math.pi*(N*s)+ph
    return math.sin(th)+0.28*math.sin(2.1*th+1.3+3*ph)+0.10*math.sin(5.3*th+ph)
def arc(a,w,N,ph,z,ns=120):
    L=0; py=0; px=0
    for i in range(ns+1):
        s=i/ns; y=a*shape(s,N,ph,z); x=w*s
        if i: L+=math.hypot(x-px,y-py)
        px,py=x,y
    return L
seed=[random.uniform(0,6.28) for _ in range(8)]
amps=[random.uniform(0.85,1.15) for _ in range(40)]
bm=bmesh.new(); uvl=bm.loops.layers.uv.verify(); V=[]; rows_info=[]
Lcur=L_FLAT
for j in range(NZ+1):
    z=ZT-(ZT-ZB)*j/NZ
    w,cx=prof(z); N=nfold(z)
    ph=0.45*math.sin(z*2.2+seed[0])+0.10*z          # slow twist of the folds with height
    # amplitude for arc-length conservation (bisection)
    target=Lcur*(1.0 if z>1.0 else 1.0)
    lo,hi=0.0,0.12
    for _ in range(26):
        mid=(lo+hi)/2
        if arc(mid,w,N,ph,z)<target: lo=mid
        else: hi=mid
    a=(lo+hi)/2
    a=min(a,0.075)
    # soften to fabric weight towards the hem: folds relax a bit
    row=[]
    for i in range(NS+1):
        s=i/NS
        y_off=a*shape(s,N,ph,z)*(1+0.18*math.sin(s*9+seed[1]+z*3))   # irregular fold depth
        x=cx-w/2+w*s+0.012*math.sin(z*6+seed[2]+s*5)
        # hem sweep and slight outward belly below the tie
        yb=1.485-(0.012*sstep(ZC,ZB,z) if z<ZC else 0)
        row.append(bm.verts.new((x,yb-y_off,z)))
    V.append(row)
for j in range(NZ):
    for i in range(NS):
        f=bm.faces.new((V[j][i],V[j][i+1],V[j+1][i+1],V[j+1][i]))
        z=ZT-(ZT-ZB)*(j+0.5)/NZ
        f.material_index=1 if (z>ZT-0.07 or z<ZB+0.05) else 0
        for l in f.loops:
            # u along fabric (arc ~ s*L), v along height
            l[uvl].uv=((l.vert.co.x*0+ (V[0].index(l.vert) if l.vert in V[0] else 0)),0)
# proper UVs by vertex grid
idx={}
for j,row in enumerate(V):
    for i,v in enumerate(row): idx[v]=(i,j)
for f in bm.faces:
    for l in f.loops:
        i,j=idx[l.vert]; l[uvl].uv=(i/NS*L_FLAT/0.5, (ZT-l.vert.co.z)/0.5)
cm=bpy.data.meshes.new('curtain'); bm.to_mesh(cm); bm.free()
Vc=[[cm.vertices[j*(NS+1)+i].co.copy() for i in range(NS+1)] for j in range(NZ+1)]
cu=bpy.data.objects.new('curtain_sheer_linen',cm); COLS['curtain'].objects.link(cu)
cm.materials.append(M['curtain']); cm.materials.append(M['hem'])
for p in cm.polygons: p.use_smooth=True
# top row crest positions for rings
rings=[]
top=Vc[0]; ys=[v.y for v in top]
crest=[i for i in range(1,NS) if ys[i]<ys[i-1] and ys[i]<ys[i+1]]
for i in crest:
    c=top[i]
    bm2=bmesh.new(); bmesh.ops.create_torus if False else None
    # ring torus via circle sweep (approx with cyl segments)
    ring=[]
    n=20; Rr=0.0205
    for k in range(n):
        a0=2*math.pi*k/n; a1=2*math.pi*(k+1)/n
        p0=(c.x,ROD_Y+Rr*math.cos(a0)*0+0,ROD_Z+Rr*math.sin(a0)); 
    # torus around X axis
    bmt=bmesh.new(); seg=24; tube=8
    for a in range(seg):
        for b in range(tube):
            pass
    bmt.free()
    rings.append(c.x)
# build rings with Blender torus primitive
for x in rings:
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0215,minor_radius=0.0028,major_segments=28,minor_segments=8,location=(x,ROD_Y,ROD_Z),rotation=(0,math.radians(90),0))
    # torus default axis Z; rotate about Y 90 => axis along X: ring wraps the rod
    t=bpy.context.object; t.data.materials.append(M['rod']); link(t,'curtain'); rod.append(t)
rodobj=join(rod,'curtain_rod_black')
# tieback rope around the cinch + wall hook
zr=1.10
pts=[v for row in Vc for v in row if abs(v.z-zr)<0.012]
xs=[p.x for p in pts]; ysv=[p.y for p in pts]
cxr=(min(xs)+max(xs))/2; cyr=(min(ys_ for ys_ in ysv)+max(ysv))/2
rx=(max(xs)-min(xs))/2+0.006; ry=(max(ysv)-min(ysv))/2+0.006
cu_c=bpy.data.curves.new('tie','CURVE'); cu_c.dimensions='3D'; cu_c.bevel_depth=0.0065; cu_c.bevel_resolution=3
sp=cu_c.splines.new('POLY'); n=40; sp.points.add(n-1)
for k in range(n):
    a=2*math.pi*k/n; sp.points[k].co=(cxr+rx*math.cos(a),cyr+ry*math.sin(a),zr+0.004*math.sin(a*3),1)
sp.use_cyclic_u=True
tb=bpy.data.objects.new('tieback_rope',cu_c); COLS['curtain'].objects.link(tb)
# second wrap slightly higher, rope tail to hook
cu_c2=bpy.data.curves.new('tie2','CURVE'); cu_c2.dimensions='3D'; cu_c2.bevel_depth=0.0065; cu_c2.bevel_resolution=3
sp2=cu_c2.splines.new('POLY'); sp2.points.add(n-1)
for k in range(n):
    a=2*math.pi*k/n; sp2.points[k].co=(cxr+(rx+0.004)*math.cos(a),cyr+(ry+0.004)*math.sin(a),zr+0.016+0.004*math.sin(a*3+1),1)
sp2.use_cyclic_u=True
tb2=bpy.data.objects.new('tieback_rope2',cu_c2); COLS['curtain'].objects.link(tb2)
hook=[cyl('hook_stem',(0.995,1.6,zr+0.01),(0.995,1.545,zr+0.01),0.007,M['rod'],'curtain',16),
      sphere('hook_knob',(0.995,1.543,zr+0.01),0.016,M['rod'],'curtain'),cyl('hook_plate',(0.995,1.6,zr+0.01),(0.995,1.595,zr+0.01),0.024,M['rod'],'curtain',32)]
# rope tail from ring to hook
cu_c3=bpy.data.curves.new('tail','CURVE'); cu_c3.dimensions='3D'; cu_c3.bevel_depth=0.0055; cu_c3.bevel_resolution=3
sp3=cu_c3.splines.new('BEZIER'); sp3.bezier_points.add(1)
p0=sp3.bezier_points[0]; p1=sp3.bezier_points[1]
p0.co=(cxr+rx,cyr,zr+0.01); p0.handle_left=p0.co+Vector((-0.01,0,0)); p0.handle_right=p0.co+Vector((0.01,-0.01,-0.005))
p1.co=(0.995,1.545,zr+0.01); p1.handle_left=p1.co+Vector((-0.012,0,-0.012)); p1.handle_right=p1.co+Vector((0.01,0,0))
tb3=bpy.data.objects.new('tieback_tail',cu_c3); COLS['curtain'].objects.link(tb3)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); conv=[]
for o in (tb,tb2,tb3):
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); no=bpy.data.objects.new(o.name+'_m',me); COLS['curtain'].objects.link(no)
    me.materials.append(M['rope']); [setattr(p,'use_smooth',True) for p in me.polygons]; conv.append(no)
    bpy.data.objects.remove(o)
tb,tb2,tb3=conv
rope=join([tb,tb2,tb3],'curtain_tieback_rope'); hookobj=join(hook,'curtain_tieback_hook')
# triangle report
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
sets={'window':[frame,glass,spc,handle,sill],'curtain':[cu,rodobj,rope,hookobj],'view':[cv,gd],'lightpane':[pane]}
for k,v in sets.items(): print(k,'tris',sum(tris(o) for o in v))
# ================= EXPORT =================
if '--export' in sys.argv:
    # shift to local origin
    for o in bpy.data.objects: o.location-=ORG
    bpy.context.view_layer.update()
    for name,objs in sets.items():
        fn={'window':'window_assembly','curtain':'window_curtain','view':'window_outside_view','lightpane':'window_lightpane'}[name]
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=OUT+fn+'.glb',use_selection=True,export_format='GLB',export_yup=True,export_apply=True,export_image_format='AUTO',export_cameras=False,export_lights=False)
        print('exported',fn)
else:
    bpy.ops.wm.save_as_mainfile(filepath=D+'window_dev.blend')
