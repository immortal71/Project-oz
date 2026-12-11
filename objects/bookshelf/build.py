# Rebuilds the bookshelf from scratch. Run: python build.py [--render]
import bpy, bmesh, math, random, json, sys, os
from mathutils import Vector, Matrix
D="/home/oz/project-oz/objects/bookshelf/"
R=random.Random(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
META=json.load(open(D+"atlas_meta.json"))

def img(name,cs="sRGB"):
    i=bpy.data.images.load(D+name,check_existing=True); i.colorspace_settings.name=cs; return i
def mat(name,col_img=None,rough_img=None,col=None,rough=0.6,sheen=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; p=nt.nodes["Principled BSDF"]
    if col_img:
        t=nt.nodes.new("ShaderNodeTexImage"); t.image=img(col_img); nt.links.new(t.outputs[0],p.inputs["Base Color"])
    else: p.inputs["Base Color"].default_value=col
    if rough_img:
        t=nt.nodes.new("ShaderNodeTexImage"); t.image=img(rough_img,"Non-Color"); nt.links.new(t.outputs[0],p.inputs["Roughness"])
    else: p.inputs["Roughness"].default_value=rough
    p.inputs["Sheen Weight"].default_value=sheen
    return m
M_wood=mat("M_bookshelf_wood","tex_wood_col.jpg","tex_wood_rough.jpg")
M_spine=mat("M_bookshelf_spines","tex_spine_atlas.jpg",None,rough=0.62,sheen=0.15)
M_pages=mat("M_bookshelf_pages","tex_paper.jpg",None,rough=0.8)
M_own=mat("M_bookshelf_ownbook","tex_spine_atlas.jpg",None,rough=0.75,sheen=0.3)

def add_box(bm,uvl,size,mat_idx_fn,uv_fn,M=Matrix()):
    sx,sy,sz=size; vs=[]
    for z in (0,sz):
        for y in (-sy/2,sy/2):
            for x in (-sx/2,sx/2): vs.append(bm.verts.new(M@Vector((x,y,z))))
    F=[(0,1,3,2,'-z'),(4,6,7,5,'+z'),(0,4,5,1,'-y'),(2,3,7,6,'+y'),(0,2,6,4,'-x'),(1,5,7,3,'+x')]
    loc=[Vector((x,y,z)) for z in (0,sz) for y in (-sy/2,sy/2) for x in (-sx/2,sx/2)]
    faces=[]
    for a,b,c,d,n in F:
        f=bm.faces.new([vs[a],vs[b],vs[c],vs[d]]); f.material_index=mat_idx_fn(n)
        for l,k in zip(f.loops,(a,b,c,d)): l[uvl].uv=uv_fn(n,loc[k],size)
        faces.append(f)
    return vs

def finish(bm,name,mats,bevel=0.0015,origin_world=Vector((0,0,0))):
    bm.normal_update()
    if bevel>0:
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=1,affect='EDGES',profile=0.5,clamp_overlap=True)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for p in me.polygons: p.use_smooth=False
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.location=origin_world
    return o

# ---------------- shelf carcass ----------------
W,DP,H=0.8,0.3,1.8; T=0.018; PL=0.07; BK=0.006
def wood_uv(n,p,s):
    # grain along longest local axis
    sx,sy,sz=s; ax=max(range(3),key=lambda i:s[i]); q=[p.x,p.y,p.z]
    other=[i for i in range(3) if i!=ax and not (n[1]=='xyz'[i])]
    o=other[0] if other else (ax+1)%3
    return (q[o]*1.3+sx*3.1+sz*1.7, q[ax]*0.9+sy*2.3)
bm=bmesh.new(); uvl=bm.loops.layers.uv.new("UVMap")
parts=[]
parts.append(((T,DP,H),Vector((-W/2+T/2,0,0))))
parts.append(((T,DP,H),Vector((W/2-T/2,0,0))))
IW=W-2*T
parts.append(((IW,DP,T),Vector((0,0,H-T))))          # top
parts.append(((IW,T,PL),Vector((0,-DP/2+T/2+0.012,0)))) # kick board, recessed 12mm
parts.append(((IW,DP-BK,T),Vector((0,BK/2,PL))))      # bottom shelf
levels=[PL+T]; inner=(H-T)-(PL+T); ch=(inner-4*T)/5
for k in range(1,5):
    z=PL+T+k*ch+(k-1)*T; parts.append(((IW,DP-BK-0.004,T),Vector((0,BK/2+0.002,z)))); levels.append(z+T)
parts.append(((W-0.004,BK,H-0.004),Vector((0,DP/2-BK/2,0.002))))  # back panel
for s,c in parts:
    add_box(bm,uvl,s,lambda n:0,wood_uv,Matrix.Translation(c))
shelf=finish(bm,"obj_bookshelf_frame",[M_wood],bevel=0.002)

# ---------------- books ----------------
SW,SH,SPH=64/2048,512/2048,440/2048
def slot_uv(slot):
    c,r=slot%32,slot//32; u0=c*SW; vtop=1-r*SH
    def f(n,p,s):
        sx,sy,sz=s
        if n=='-y':  # spine: u across thickness, v along height (top of book = top of slot)
            return (u0+(p.x/sx+0.5)*SW, vtop-SPH+(p.z/sz)*SPH)
        if n in('-x','+x'):
            return (u0+(p.y/sy+0.5)*SW*0.9+SW*0.05, vtop-SPH-(SH-SPH)*(0.1+0.8*p.z/sz))
        a,b=(p.x,p.y) if n in('-z','+z') else (p.x,p.z)
        return (a*2+slot*0.07, b*2+0.3)
    return f
def midx(n): return 0 if n in('-y','-x','+x') else 1

books=bmesh.new(); buv=books.loops.layers.uv.new("UVMap")
count=0; slots=list(range(126)); R.shuffle(slots)
def nextslot():
    global count; s=slots[count%len(slots)]; count+=1; return s
def book_dims(slot):
    paper=META[slot]["paper"]
    if paper: return (R.uniform(0.014,0.03),R.uniform(0.11,0.135),R.uniform(0.178,0.2))
    big=R.random()<0.25
    if big: return (R.uniform(0.04,0.07),R.uniform(0.2,0.24),R.uniform(0.26,0.29))
    return (R.uniform(0.02,0.045),R.uniform(0.14,0.17),R.uniform(0.21,0.245))
FRONT=-DP/2+0.012
def place(bm_,uvl_,slot,dims,M):
    add_box(bm_,uvl_,dims,midx,slot_uv(slot),M)
own_spots=[]
x_min,x_max=-IW/2+0.002,IW/2-0.002
for li,z0 in enumerate(levels):
    x=x_min+R.uniform(0,0.01); row=[]  # (xr, height)
    maxh=ch-0.006
    while x<x_max-0.03:
        r=R.random()
        if li==2 and not own_spots and x>-0.1:
            own_spots.append(x); x+=0.026*2+0.003; row.append((x,0.21)); continue
        if r<0.07 and x<x_max-0.25:  # horizontal stack
            n=R.randint(3,5); zz=z0; wmax=0
            for k in range(n):
                s=nextslot(); t,d,h=book_dims(s); h=min(h,0.23)
                if zz+t>z0+maxh: break
                rot=Matrix.Rotation(math.radians(90+R.uniform(-3,3)),4,'Y')
                cx=x+0.125+R.uniform(-0.01,0.01)
                M=Matrix.Translation((cx-0*h,FRONT+d/2+R.uniform(0,0.01),zz+t/2))@Matrix.Rotation(math.radians(-90),4,'Y')@Matrix.Translation((0,0,-h/2))
                M=Matrix.Translation((cx,FRONT+d/2+R.uniform(0,0.01),zz+t/2))@Matrix.Rotation(math.radians(R.uniform(-4,4)),4,'Z')@Matrix.Rotation(math.radians(-90),4,'Y')@Matrix.Translation((0,0,-h/2))
                place(books,buv,s,(t,d,h),M); zz+=t
            x+=0.25+0.004; row.append((x,zz-z0)); continue
        if r<0.16 and row and x<x_max-0.08:  # leaning book
            s=nextslot(); t,d,h=book_dims(s); h=min(h,maxh-0.01)
            xr,hr=row[-1]; a=math.radians(R.uniform(8,18))
            if hr*math.tan(a)>0.05 or hr<0.15: a=math.radians(8)
            x0=xr+hr*math.tan(a)+0.0005
            M=Matrix.Translation((x0,FRONT+d/2+R.uniform(0,0.01),z0))@Matrix.Rotation(-a,4,'Y')@Matrix.Translation((t/2,0,0))
            place(books,buv,s,(t,d,h),M)
            x=x0+t*math.cos(a)+h*0+0.0 + max(0,h*math.sin(a)*0)  # bottom right corner
            x+=0.06; row.append((x,0)); continue  # gap after lean
        s=nextslot(); t,d,h=book_dims(s); h=min(h,maxh)
        if x+t>x_max: break
        M=Matrix.Translation((x+t/2,FRONT+d/2+R.uniform(-0.002,0.012),z0))@Matrix.Rotation(math.radians(R.uniform(-0.8,0.8)),4,'Y')
        place(books,buv,s,(t,d,h),M); x+=t+R.uniform(0.0003,0.0015); row.append((x,h))
    # flat books laid on top of the row (overflow)
    tall=[(i,hh) for i,(xx,hh) in enumerate(row) if hh>0.2]
    if len(row)>8 and R.random()<0.75:
        i=R.randrange(2,len(row)-4); xs=row[i-1][0] if i>0 else x_min
        top=max(hh for _,hh in row[i:i+5]); zz=z0+top
        for k in range(R.randint(1,2)):
            s=nextslot(); t,d,h=book_dims(s); t=min(t,0.035)
            if zz+t>z0+ch-0.004: break
            xs=min(xs,x_max-h-0.02)
            M=Matrix.Translation((xs+h/2+0.01,FRONT+d/2+0.005,zz+t/2))@Matrix.Rotation(math.radians(R.uniform(-5,5)),4,'Z')@Matrix.Rotation(math.radians(-90),4,'Y')@Matrix.Translation((0,0,-h/2))
            place(books,buv,s,(t,d,h),M); zz+=t
# books on top of the cabinet: a short pile
zz=H
for k in range(4):
    s=nextslot(); t,d,h=book_dims(s); t=min(t,0.04)
    M=Matrix.Translation((0.12+R.uniform(-0.01,0.01),R.uniform(-0.01,0.01),zz+t/2))@Matrix.Rotation(math.radians(R.uniform(-8,8)),4,'Z')@Matrix.Rotation(math.radians(-90),4,'Y')@Matrix.Translation((0,0,-h/2))
    place(books,buv,s,(t,d,h),M); zz+=t
nbooks=count+0
bk=finish(books,"obj_bookshelf_books",[M_spine,M_pages],bevel=0.0008)

# own handmade notebooks: separate objects, origin at their own bottom-centre
own=[]
for j,slot in enumerate((126,127)):
    b=bmesh.new(); u=b.loops.layers.uv.new("UVMap")
    t,d,h=(0.026,0.152,0.215) if j==0 else (0.024,0.148,0.21)
    add_box(b,u,(t,d,h),midx,slot_uv(slot))
    x=own_spots[0]+0.013+j*0.0275
    o=finish(b,f"obj_bookshelf_ownbook_{j+1}",[M_own,M_pages],bevel=0.0012,origin_world=Vector((x,FRONT+d/2+0.004*j,levels[2])))
    own.append(o)
objs=[shelf,bk]+own
tris=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in objs)
print("BOOKS",nbooks+2,"TRIS",tris)
bpy.ops.wm.save_as_mainfile(filepath=D+"bookshelf.blend")
sys.path.insert(0,"/home/oz/project-oz/tools")
import preview
preview.export_glb(objs,D+"bookshelf.glb")
if "--render" in sys.argv:
    orig=preview._setup_scene
    preview._setup_scene=lambda samples=24,res=(480,270): orig(24,(480,270))
    preview.render_previews(objs,D,samples=24)
