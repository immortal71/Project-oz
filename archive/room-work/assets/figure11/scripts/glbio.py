import json,struct,io,numpy as np
from PIL import Image
CT={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
class GLB:
    def __init__(s,path):
        d=open(path,'rb').read(); n=struct.unpack('<I',d[12:16])[0]
        s.j=json.loads(d[20:20+n]); bl=struct.unpack('<I',d[20+n:24+n])[0]; s.bin=bytearray(d[28+n:28+n+bl])
    def acc(s,i):
        a=s.j['accessors'][i]; bv=s.j['bufferViews'][a['bufferView']]
        off=bv.get('byteOffset',0)+a.get('byteOffset',0); nc=NC[a['type']]; dt=np.dtype(CT[a['componentType']])
        st=bv.get('byteStride',nc*dt.itemsize)
        raw=np.frombuffer(bytes(s.bin[off:off+st*(a['count']-1)+nc*dt.itemsize]),dtype=np.uint8)
        out=np.lib.stride_tricks.as_strided(raw,(a['count'],nc*dt.itemsize),(st,1)).copy().view(dt).reshape(a['count'],nc)
        return out if nc>1 else out[:,0]
    def image(s,i):
        bv=s.j['bufferViews'][s.j['images'][i]['bufferView']]; o=bv.get('byteOffset',0)
        return Image.open(io.BytesIO(bytes(s.bin[o:o+bv['byteLength']]))).convert('RGB')
    def mesh_prim(s,name):
        m=[m for m in s.j['meshes'] if m['name']==name][0]; return m['primitives'][0]
    def add_image(s,img,name,fmt='JPEG',q=90):
        b=io.BytesIO(); img.save(b,fmt,quality=q) if fmt=='JPEG' else img.save(b,fmt,optimize=True)
        data=b.getvalue()
        while len(s.bin)%4: s.bin.append(0)
        s.j['bufferViews'].append({'buffer':0,'byteOffset':len(s.bin),'byteLength':len(data)}); s.bin+=data
        s.j['images'].append({'name':name,'mimeType':'image/jpeg' if fmt=='JPEG' else 'image/png','bufferView':len(s.j['bufferViews'])-1})
        s.j.setdefault('samplers',[{}])
        s.j['textures'].append({'sampler':0,'source':len(s.j['images'])-1}); return len(s.j['textures'])-1
    def save(s,path):
        # compact: drop unreferenced bufferViews data by rebuilding
        used=set()
        for a in s.j['accessors']:
            if 'bufferView' in a: used.add(a['bufferView'])
        for im in s.j['images']: used.add(im['bufferView'])
        used_tex=set()
        for m in s.j['materials']:
            def walk(o):
                if isinstance(o,dict):
                    for k,v in o.items():
                        if k=='index' and isinstance(v,int) and ('texCoord' in o or len(o)<=3): used_tex.add(v)
                        else: walk(v)
            walk(m)
        newbin=bytearray(); remap={}; views=[]
        for i,bv in enumerate(s.j['bufferViews']):
            if i not in used: continue
            while len(newbin)%4: newbin.append(0)
            o=bv.get('byteOffset',0); nb=dict(bv); nb['byteOffset']=len(newbin); newbin+=s.bin[o:o+bv['byteLength']]
            remap[i]=len(views); views.append(nb)
        for a in s.j['accessors']:
            if 'bufferView' in a: a['bufferView']=remap[a['bufferView']]
        for im in s.j['images']: im['bufferView']=remap[im['bufferView']]
        s.j['bufferViews']=views
        while len(newbin)%4: newbin.append(0)
        s.j['buffers']=[{'byteLength':len(newbin)}]
        js=json.dumps(s.j,separators=(',',':')).encode()
        while len(js)%4: js+=b' '
        out=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(newbin))+struct.pack('<I',len(js))+b'JSON'+js+struct.pack('<I',len(newbin))+b'BIN\x00'+bytes(newbin)
        open(path,'wb').write(out); return len(out)

def raster(uv,attrs,idx,R):
    """rasterize per-vertex attrs (list of (N,k)) into RxR UV maps (glTF uv: row = v*R). returns maps, mask"""
    A=np.concatenate(attrs,1).astype(np.float32); K=A.shape[1]
    out=np.zeros((R,R,K),np.float32); mask=np.zeros((R,R),bool)
    P=uv*R-0.5; T=idx.reshape(-1,3)
    for t in T:
        p=P[t]; x0=int(max(0,np.floor(p[:,0].min()))); x1=int(min(R-1,np.ceil(p[:,0].max())))
        y0=int(max(0,np.floor(p[:,1].min()))); y1=int(min(R-1,np.ceil(p[:,1].max())))
        if x1<x0 or y1<y0: continue
        xs,ys=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
        (ax,ay),(bx,by),(cx,cy)=p
        den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(den)<1e-12: continue
        w0=((by-cy)*(xs-cx)+(cx-bx)*(ys-cy))/den; w1=((cy-ay)*(xs-cx)+(ax-cx)*(ys-cy))/den; w2=1-w0-w1
        e=-0.6/ max(1.0,np.sqrt(abs(den)))  # small dilation
        ins=(w0>=e)&(w1>=e)&(w2>=e)
        if not ins.any(): continue
        v=w0[...,None]*A[t[0]]+w1[...,None]*A[t[1]]+w2[...,None]*A[t[2]]
        sub=out[y0:y1+1,x0:x1+1]; sub[ins]=v[ins]; mask[y0:y1+1,x0:x1+1]|=ins
    return out,mask

def blur(a,r):
    """box blur repeated (approx gaussian), edge-clamped, separable via cumsum"""
    a=a.astype(np.float32)
    for _ in range(3):
        for ax in (0,1):
            p=np.pad(a,[(r+1,r) if i==ax else (0,0) for i in range(a.ndim)],mode='edge')
            c=np.cumsum(p,axis=ax); a=(np.take(c,range(2*r+1,c.shape[ax]),axis=ax)-np.take(c,range(0,c.shape[ax]-2*r-1),axis=ax))/(2*r+1)
    return a

def bilinear(img,x,y):
    H,W=img.shape[:2]; x=np.clip(x,0,W-1.001); y=np.clip(y,0,H-1.001)
    x0=x.astype(int); y0=y.astype(int); fx=x-x0; fy=y-y0
    if img.ndim==3: fx=fx[...,None]; fy=fy[...,None]
    return (img[y0,x0]*(1-fx)+img[y0,x0+1]*fx)*(1-fy)+(img[y0+1,x0]*(1-fx)+img[y0+1,x0+1]*fx)*fy
