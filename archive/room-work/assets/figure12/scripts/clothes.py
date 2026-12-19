import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
TEX='/home/agent/fig12/tex/'
def denim_mat(scale):
    m=bpy.data.materials.new('Jeans'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    uv=nt.nodes.new('ShaderNodeUVMap'); uv.uv_map='UVMap'
    mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,scale,1); nt.links.new(uv.outputs[0],mp.inputs[0])
    def tex(f,nc):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(TEX+f); 
        if nc: t.image.colorspace_settings.name='Non-Color'
        nt.links.new(mp.outputs[0],t.inputs[0]); return t
    nt.links.new(tex('denim_albedo.png',False).outputs[0],b.inputs['Base Color'])
    nt.links.new(tex('denim_rough.png',True).outputs[0],b.inputs['Roughness'])
    nm=nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=0.8
    nt.links.new(tex('denim_normal.png',True).outputs[0],nm.inputs['Color']); nt.links.new(nm.outputs[0],b.inputs['Normal'])
    b.inputs['Specular IOR Level'].default_value=0.25
    return m
def texel_scale(o):
    # metres per UV unit (median over faces)
    me=o.data; uv=me.uv_layers[0].data; r=[]
    for p in me.polygons[:2000]:
        if len(p.loop_indices)<3: continue
        l0,l1=p.loop_indices[0],p.loop_indices[1]
        v0,v1=me.vertices[me.loops[l0].vertex_index].co,me.vertices[me.loops[l1].vertex_index].co
        du=(Vector(uv[l1].uv)-Vector(uv[l0].uv)).length
        if du>1e-6: r.append((v1-v0).length/du)
    return float(np.median(r))
def make_trousers(J):
    legs=J['Legs_Legs_0']; shorts=J['Shorts_Shorts_0']
    tr=legs.copy(); tr.data=legs.data.copy(); tr.name='Trousers'; bpy.context.scene.collection.objects.link(tr)
    bm=bmesh.new(); bm.from_mesh(tr.data)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
    # smooth away muscle detail, then inflate
    for i in range(12):
        bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=0.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.normal_update()
    for v in bm.verts:
        z=v.co.z; d=0.011+0.010*min(max((0.50-z)/0.35,0),1)
        v.co+=v.normal*d
    # delete above 0.66
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>0.665],context='VERTS')
    # extend hem: bottom boundary verts down 2.5 cm and slightly out
    bot=[v for v in bm.verts if v.is_boundary and v.co.z<0.3]
    ret=bmesh.ops.extrude_edge_only(bm,edges=[e for e in bm.edges if e.is_boundary and all(v.co.z<0.3 for v in e.verts)])
    nv=[g for g in ret['geom'] if isinstance(g,bmesh.types.BMVert)]
    for v in nv: v.co.z-=0.03
    bm.to_mesh(tr.data); bm.free()
    tr.data.materials.clear()
    # shorts: delete cuff, shrink lower part onto trousers
    bm=bmesh.new(); bm.from_mesh(shorts.data)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<0.615],context='VERTS')
    bm.to_mesh(shorts.data); bm.free()
    bvh=BVHTree.FromObject(tr,bpy.context.evaluated_depsgraph_get())
    for v in shorts.data.vertices:
        w=min(max((0.80-v.co.z)/0.12,0),1)
        if w<=0: continue
        loc,n,i,d=bvh.find_nearest(v.co)
        if loc is None: continue
        tgt=loc+n*0.003
        v.co=v.co.lerp(tgt,w*0.95)
    s_tr=texel_scale(tr); s_sh=texel_scale(shorts)
    tile=0.12  # metres per denim tile
    tr.data.materials.append(denim_mat(s_tr/tile)); shorts.data.materials.clear(); shorts.data.materials.append(denim_mat(s_sh/tile))
    print('texel m/uv',s_tr,s_sh)
    for n in ('Legs_Legs_0','Legs_Feet_0'):
        bpy.data.objects.remove(J[n]); J.pop(n)
    J['Trousers']=tr
    return J

def neck_filler(J):
    f=J['Face_Face_0']; bm=bmesh.new(); bm.from_mesh(f.data)
    bnd=[e for e in bm.edges if e.is_boundary and all(v.co.z<1.42 for v in e.verts)]
    vs={v for e in bnd for v in e.verts}
    c=sum((v.co for v in vs),Vector())/len(vs)
    print('neck boundary verts',len(vs),'centre',c)
    cur=bnd
    for step,(dz,sc) in enumerate(((0.025,1.2),(0.035,1.45),(0.04,1.7))):
        ret=bmesh.ops.extrude_edge_only(bm,edges=cur)
        nv=[g for g in ret['geom'] if isinstance(g,bmesh.types.BMVert)]
        for v in nv:
            d=v.co-c; d.z=0
            v.co=Vector((c.x+d.x*sc/(1 if step==0 else [1,1.25,1.6][step]), c.y+d.y*sc/(1 if step==0 else [1,1.25,1.6][step]), v.co.z-dz))
        cur=[g for g in ret['geom'] if isinstance(g,bmesh.types.BMEdge) and g.is_boundary]
    bm.to_mesh(f.data); bm.free()

def tuck_filler(J):
    f=J['Face_Face_0']; sh=J['TShirt_T-shirt_0']
    bvh=BVHTree.FromObject(sh,bpy.context.evaluated_depsgraph_get())
    n=0
    for v in f.data.vertices:
        if v.co.z>1.40: continue
        loc,nrm,i,d=bvh.find_nearest(v.co)
        if loc is None: continue
        if (v.co-loc).dot(nrm)>-0.008:
            v.co=loc-nrm*0.008; n+=1
    print('tucked',n)

def tee_colour(J,rgb=(0.19,0.18,0.155)):
    for n in ('TShirt_T-shirt_0','TShirt_T-shirt_0.001'):
        for m in J[n].data.materials:
            b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
            for l in list(b.inputs['Base Color'].links): m.node_tree.links.remove(l)
            b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=0.9
            nt=m.node_tree; uvn=nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map=J[n].data.uv_layers[0].name
            mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(6,6,1); nt.links.new(uvn.outputs[0],mp.inputs[0])
            t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.get('tee_heather.png') or bpy.data.images.load(TEX+'tee_heather.png')
            nt.links.new(mp.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],b.inputs['Base Color'])
            try: b.inputs['Sheen Weight'].default_value=0.3
            except Exception: pass

def scalp_paint(J):
    import numpy as np
    f=J['Face_Face_0']; hair=J['Hair_Hair_0']
    bvh=BVHTree.FromObject(hair,bpy.context.evaluated_depsgraph_get())
    k=np.zeros(len(f.data.vertices))
    for v in f.data.vertices:
        if v.co.z<1.50: continue
        loc,n,i,d=bvh.find_nearest(v.co)
        if loc is None or not (v.co.z>1.65 or v.co.y>-0.02): continue
        k[v.index]=min(max((0.016-d)/0.008,0),1)*min(max((v.co.z-1.50)/0.04,0),1)
    ca=f.data.color_attributes.new('Col','FLOAT_COLOR','CORNER')
    dark=np.array([0.30,0.24,0.21])
    for l in f.data.loops:
        t=k[l.vertex_index]; c=(1-t)*np.ones(3)+t*dark; ca.data[l.index].color=(*c,1)
    m=f.data.materials[0]; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
    tex=b.inputs['Base Color'].links[0].from_node
    va=nt.nodes.new('ShaderNodeVertexColor'); va.layer_name='Col'
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1.0
    nt.links.new(tex.outputs[0],mx.inputs[6]); nt.links.new(va.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    print('scalp verts darkened',(k>0).sum())

def neck_slim(J,k=0.11):
    f=J['Face_Face_0']
    for v in f.data.vertices:
        z=v.co.z; h=z-0.5*(v.co.y+0.04)
        if not (1.33<z<1.49) or h>1.50: continue
        t=min((z-1.33)/0.04,1)*min((1.49-z)/0.03,1)*min((1.50-h)/0.02,1)
        c=Vector((0,-0.035,z)); d=v.co-c; d.z=0
        v.co=c+d*(1-k*max(t,0))+Vector((0,0,0))

def skin_mats():
    for n in ('Hand','Torso','Face'):
        m=bpy.data.materials[n]; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
        if not b.inputs['Roughness'].links: b.inputs['Roughness'].default_value=0.5 if n!='Face' else b.inputs['Roughness'].default_value
        b.inputs['Specular IOR Level'].default_value=0.35
        for x in m.node_tree.nodes:
            if x.type=='NORMAL_MAP' and n!='Face': x.inputs['Strength'].default_value=0.45
    m=bpy.data.materials['T-shirt_0']
    for l in list(m.node_tree.links):
        if l.to_socket.name=='Normal': m.node_tree.links.remove(l)

def trim_hair(J):
    h=J['Hair_Hair_0']; bm=bmesh.new(); bm.from_mesh(h.data)
    # remove connected hair pieces whose lowest point hangs below the nape line
    bm.verts.ensure_lookup_table(); seen=set(); kill=[]
    for v in bm.verts:
        if v.index in seen: continue
        comp=[]; st=[v]; seen.add(v.index)
        while st:
            x=st.pop(); comp.append(x)
            for e in x.link_edges:
                o=e.other_vert(x)
                if o.index not in seen: seen.add(o.index); st.append(o)
        zmin=min(c.co.z for c in comp); yav=sum(c.co.y for c in comp)/len(comp)
        if zmin<1.505 and yav>-0.02 and len(comp)<400: kill+=comp
    print('hair verts trimmed',len(kill))
    bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(h.data); bm.free()

def round2(J):
    # J1: drop hair faces hanging at the nape
    h=J['Hair_Hair_0']; bm=bmesh.new(); bm.from_mesh(h.data)
    kill=[] if True else [f for f in bm.faces if all(v.co.z<1.535 and v.co.y>-0.04 for v in f.verts)]
    bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(h.data); bm.free(); print('nape hair faces removed',len(kill))
    # J2: brown iris
    m=bpy.data.materials['Eyes']; t=next(x for x in m.node_tree.nodes if x.type=='TEX_IMAGE')
    t.image=bpy.data.images.load(TEX+'eye_brown.png'); t.image.pack()
    b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=0.08
    # J4: weaker tee normal (pocket patch / seams)
    for n in ('T-shirt',):
        mm=bpy.data.materials[n]
        for x in mm.node_tree.nodes:
            if x.type=='NORMAL_MAP': x.inputs['Strength'].default_value=0.35
    # J5: join forearm + hand skin and weld the wrist seam
    a=J['Arms_Hand_0']; c=J['Arms_Torso_0']
    for o in bpy.context.selected_objects: o.select_set(False)
    a.select_set(True); c.select_set(True); bpy.context.view_layer.objects.active=a
    bpy.ops.object.join(); J.pop('Arms_Torso_0')
    bm=bmesh.new(); bm.from_mesh(a.data); n0=len(bm.verts)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=0.0008); print('arm verts welded',n0-len(bm.verts))
    bm.to_mesh(a.data); bm.free()
    for p in a.data.polygons: p.use_smooth=True

def uv_wrap_fix(J):
    # polygons straddling the cylindrical u-wrap sample the whole texture width (skin strip down the nape)
    for name in ('Face_Face_0','Hair_Hair_0'):
        me=J[name].data
        for layer in me.uv_layers:
            uv=layer.data; n=0
            for p in me.polygons:
                for ax in (0,1):
                    vals=[uv[i].uv[ax] for i in p.loop_indices]
                    if max(vals)-min(vals)>0.5:
                        m=(max(vals)+min(vals))/2
                        for i in p.loop_indices:
                            if uv[i].uv[ax]<m: c=uv[i].uv; c[ax]+=1.0; uv[i].uv=c
                        n+=1
            print('uv wrap fixed',name,layer.name,n)

def nape_fix(J):
    # dark under-hair scalp texture is exposed below the hairline at the nape: fade it to skin
    import numpy as np
    f=J['Face_Face_0']; me=f.data; hair=J['Hair_Hair_0']
    bvh=BVHTree.FromObject(hair,bpy.context.evaluated_depsgraph_get())
    m=me.materials[0]; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
    img=bpy.data.images['Image_14']; W,H=img.size
    px=np.array(img.pixels[:]).reshape(H,W,4)[:,:,:3]
    uv=me.uv_layers.active.data
    lum=np.ones(len(me.vertices)); cnt=np.zeros(len(me.vertices))
    acc=np.zeros(len(me.vertices))
    for l in me.loops:
        u,v=uv[l.index].uv; x=int((u%1)*W)%W; y=int((v%1)*H)%H
        acc[l.vertex_index]+=px[y,x].mean(); cnt[l.vertex_index]+=1
    lum=acc/np.maximum(cnt,1)
    k=np.zeros(len(me.vertices))
    for v in me.vertices:
        c=v.co
        if c.y<-0.045 or c.z<1.38 or c.z>1.62: continue
        loc,n,i,d=bvh.find_nearest(c)
        if d is None: continue
        cover=d<0.004 and c.z>1.50
        if lum[v.index]<0.12 and not cover: k[v.index]=1
    # grow + smooth
    adj=[[] for _ in me.vertices]
    for e in me.edges: a,bb=e.vertices; adj[a].append(bb); adj[bb].append(a)
    for _ in range(4): k=np.maximum(k,np.array([max([k[j] for j in adj[i]]+[k[i]])*0.85 for i in range(len(k))]))
    for _ in range(3): k=np.array([(k[i]+sum(k[j] for j in adj[i]))/(1+len(adj[i])) if adj[i] else k[i] for i in range(len(k))])
    ref=[]
    for l in me.loops:
        c=me.vertices[l.vertex_index].co
        if c.y>-0.03 and 1.39<c.z<1.43:
            u,v=uv[l.index].uv; ref.append(px[int((v%1)*H)%H,int((u%1)*W)%W])
    skin=np.median(np.array(ref),0)*0.9
    print('nape verts',int((k>0.5).sum()),'skin',skin)
    out=px.copy()
    for p in me.polygons:
        kk=[k[me.loops[i].vertex_index] for i in p.loop_indices]
        if max(kk)<=0.01: continue
        U=np.array([uv[i].uv[:] for i in p.loop_indices]); U[:,0]-=np.floor(U[:,0].min()); U[:,1]-=np.floor(U[:,1].min())
        P=U*np.array([W,H])
        for t in range(1,len(P)-1):
            tri=P[[0,t,t+1]]; kv=np.array([kk[0],kk[t],kk[t+1]])
            x0,y0=np.floor(tri.min(0)).astype(int)-1; x1,y1=np.ceil(tri.max(0)).astype(int)+1
            xs,ys=np.meshgrid(np.arange(x0,x1+1)+0.5,np.arange(y0,y1+1)+0.5)
            a,bq,c=tri; d=(bq[1]-c[1])*(a[0]-c[0])+(c[0]-bq[0])*(a[1]-c[1])
            if abs(d)<1e-9: continue
            l1=((bq[1]-c[1])*(xs-c[0])+(c[0]-bq[0])*(ys-c[1]))/d
            l2=((c[1]-a[1])*(xs-c[0])+(a[0]-c[0])*(ys-c[1]))/d
            l3=1-l1-l2; ins=(l1>=-0.02)&(l2>=-0.02)&(l3>=-0.02)
            w=np.clip(l1*kv[0]+l2*kv[1]+l3*kv[2],0,1)
            yy=(ys[ins]-0.5).astype(int)%H; xx=(xs[ins]-0.5).astype(int)%W; ww=w[ins][:,None]
            out[yy,xx]=px[yy,xx]*(1-ww)+skin*ww
    full=np.array(img.pixels[:]).reshape(H,W,4); full[:,:,:3]=out
    img.pixels=full.ravel().tolist(); img.pack()

def _ss(a,b,x):
    t=min(max((x-a)/(b-a),0.0),1.0); return t*t*(3-2*t)

def body_slim(P,a=0.09,b=0.12,c=0.14,cf=0.07):
    """Lean ~20-year-old build: narrower/thinner torso, slimmer deltoids, upper arms and forearms.
    Applied to every mesh and to the joint dict P (rest pose, before rigging)."""
    import numpy as np
    s=0.15
    def wt(z): return _ss(0.93,1.06,z)*(1-_ss(1.34,1.42,z))
    def armshrink(co):
        co=Vector(co)
        for sd in (1,-1):
            if co.x*sd<0.10: continue
            for (j0,j1,k,lo,hi,r) in ((('LeftArm','LeftForeArm'),None,c,-0.35,0.85,0.10),(('LeftForeArm','LeftHand'),None,cf,0.1,0.85,0.07)):
                A=P[j0[0].replace('Left','Left' if sd>0 else 'Right')]; B=P[j0[1].replace('Left','Left' if sd>0 else 'Right')]
                d=B-A; L=d.length; u=d/L; t=(co-A).dot(u)/L
                if t<lo-0.15 or t>hi+0.2: continue
                foot=A+u*(t*L); rad=co-foot
                if rad.length>r: continue
                w=_ss(lo-0.15,lo,t)*(1-_ss(hi,hi+0.2,t))
                if t<0: w*=1-_ss(0.0,0.6,abs(t*L)/0.1*0.6)*0  # keep deltoid cap included
                # don't pull torso verts: only verts lateral of the shoulder joint plane
                w*=_ss(0.10,0.15,co.x*sd)
                co=foot+rad*(1-k*w)
        return co
    def torso(co):
        x,y,z=co; w=wt(z)
        ax=abs(x); sg=1 if x>=0 else -1
        nx=x*(1-a*w) if ax<=s else x-sg*a*w*s
        inner=1-_ss(s,s+0.05,ax)
        ny=y*(1-b*w*inner)
        return Vector((nx,ny,z))
    for o in bpy.data.objects:
        if o.type!='MESH' or o.name.startswith(('Hair','Eyes','Mouth','Shoes','Trousers','Shorts')): continue
        n=0
        for v in o.data.vertices:
            c0=v.co.copy(); c1=torso(armshrink(c0))
            if (c1-c0).length>1e-6: n+=1
            v.co=c1
        o.data.update(); print('slimmed',o.name,n)
    for k in list(P.keys()): P[k]=torso(P[k])

def neck_soften(it=6):
    f=bpy.data.objects['Face_Face_0']; me=f.data
    adj=[[] for _ in me.vertices]
    for e in me.edges: a,b=e.vertices; adj[a].append(b); adj[b].append(a)
    bnd=set()
    import bmesh as _b
    bm=_b.new(); bm.from_mesh(me)
    for e in bm.edges:
        if e.is_boundary: bnd.update(v.index for v in e.verts)
    bm.free()
    w={}
    for v in me.vertices:
        z=v.co.z
        if 1.37<z<1.50 and v.co.y<0.02 and v.index not in bnd:
            w[v.index]=_ss(1.37,1.40,z)*(1-_ss(1.46,1.50,z))
    for _ in range(it):
        new={}
        for i,wi in w.items():
            avg=sum((me.vertices[j].co for j in adj[i]),Vector())/len(adj[i])
            new[i]=me.vertices[i].co.lerp(avg,0.5*wi)
        for i,c in new.items(): me.vertices[i].co=c
    me.update(); print('neck softened',len(w))
