import sys; sys.path.insert(0,'/home/agent/fig12')
import bpy, json, numpy as np
from common import load_joe, verts
bpy.ops.wm.read_factory_settings(use_empty=True)
J=load_joe()
o=J['Arms_Torso_0']; V0=verts(o); E0=np.array([e.vertices[:] for e in o.data.edges])
key=np.round(V0/2e-4).astype(np.int64); _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
V=V0[first]; E=inv[E0]; E=E[E[:,0]!=E[:,1]]
P={k:np.array(v) for k,v in json.load(open('joints1.json')).items()}
def comps(mask):
    idx=np.where(mask)[0]; par={i:i for i in idx}
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for a,b in E:
        if mask[a] and mask[b]:
            ra,rb=f(a),f(b)
            if ra!=rb: par[ra]=rb
    g={}
    for i in idx: g.setdefault(f(i),[]).append(i)
    return [np.array(v) for v in g.values() if len(v)>15]
for side,sg in (('Left',1),('Right',-1)):
    W=P[f'{side}Hand']; m=V[:,0]*sg>0.3
    hv=V[m]; ids=np.where(m)[0]
    fd=hv.mean(0)-W; fd/=np.linalg.norm(fd)
    a=(V-W)@fd
    print(side,'amax',a[m].max())
    best=None
    for lev in np.arange(0.06,0.16,0.005):
        cs=comps(m&(a>lev))
        print(side,round(lev,3),len(cs),[len(c) for c in cs])
        if len(cs)>=5 and best is None: best=(lev,cs)
    lev,cs=best
    # thumb: separate at lower level - find component with largest offset toward -y (forward)
    fingers=[]
    for c in cs:
        X=V[c]; cen=X.mean(0); u,s,vt=np.linalg.svd(X-cen); d=vt[0]*np.sign(vt[0]@fd)
        t=(X-cen)@d; tip=cen+d*t.max(); fingers.append((cen,d,tip,c))
    np.save(f'fing_{side}.npy',np.array([np.concatenate([f[0],f[1],f[2]]) for f in fingers]))
    for f in fingers: print(side,'cen',f[0].round(3),'tip',f[2].round(3),'n',len(f[3]))
