# refine hand joints from finger segmentation -> joints2.json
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
def nrm(v): return v/np.linalg.norm(v)
def pca_dir(X,ref):
    c=X.mean(0); u,s,vt=np.linalg.svd(X-c); d=vt[0]; return c, d*np.sign(d@ref)
LEN={'Index':0.093,'Middle':0.102,'Ring':0.097,'Pinky':0.078}
SPL=(0.50,0.28,0.22)
for side,sg in (('Left',1),('Right',-1)):
    W=P[f'{side}Hand']; m=V[:,0]*sg>0.3
    fd=nrm(V[m].mean(0)-W); a=(V-W)@fd
    cs=comps(m&(a>0.14)); cs.sort(key=lambda c:V[c].mean(0)[1])   # by y: forward(-y) first
    thumb_small=cs[0]; fingers=cs[1:5]
    names=['Index','Middle','Ring','Pinky']
    mid=None
    for nm,c in zip(names,fingers):
        # grow component: take the finger comp at lower level containing these verts
        X=V[c]; cen,d=pca_dir(X,fd)
        t=(X-cen)@d; tip=cen+d*t.max()
        # centerline points by slice near given distance from tip
        def cl(dist):
            q=tip-d*dist; sel=np.abs((X-q)@d)<0.004
            return X[sel].mean(0) if sel.sum()>8 else q
        L=LEN[nm]
        j4=tip-d*0.004; j3=cl(L*SPL[2]); j2=cl(L*(SPL[2]+SPL[1]))
        # MCP: extrapolate from j3->j2 direction
        dd=nrm(j2-j3); j1=j2+dd*L*SPL[0]
        # pull MCP slightly toward palm centre (dorsal knuckles are at top surface; joint is deeper)
        P[f'{side}Hand{nm}1'],P[f'{side}Hand{nm}2'],P[f'{side}Hand{nm}3'],P[f'{side}Hand{nm}4']=j1,j2,j3,j4
        if nm=='Middle': mid=(j1,d)
    # wrist: 9 cm behind middle MCP along forearm direction
    fa=nrm(W-P[f'{side}ForeArm'])
    Wn=mid[0]-nrm(fa*0.5+mid[1]*0.5)*0.088
    sel=np.abs((V-Wn)@fa)<0.006; sel&=(V[:,0]*sg>0.3)&(np.linalg.norm(V-Wn,axis=1)<0.06)
    if sel.sum()>10: Wn=V[sel].mean(0)
    print('wrist slice',sel.sum())
    P[f'{side}Hand']=Wn
    E_=P[f'{side}ForeArm']; P[f'{side}ForeArm1']=E_+(Wn-E_)/3; P[f'{side}ForeArm2']=E_+(Wn-E_)*2/3
    # thumb: component separating at a=0.11 with most forward y
    cs2=comps(m&(a>0.112)); th=next(c for c in cs2 if thumb_small[0] in set(c.tolist())); X=V[th]
    cen,d=pca_dir(X,fd); t=(X-cen)@d; tip=cen+d*t.max()
    def clt(dist):
        q=tip-d*dist; sel=np.abs((X-q)@d)<0.004
        return X[sel].mean(0) if sel.sum()>8 else q
    t4=tip-d*0.004; t3=clt(0.028); t2=clt(0.056) if t.max()-t.min()>0.05 else t3-d*0.03
    t1=Wn+ (t2-Wn)*0.25 + np.array([0,-0.012,0])   # CMC near wrist, thumb side
    P[f'{side}HandThumb1'],P[f'{side}HandThumb2'],P[f'{side}HandThumb3'],P[f'{side}HandThumb4']=t1,t2,t3,t4
    print(side,'wrist',Wn.round(3),'thumb tip',tip.round(3),'thumb comp len',round(t.max()-t.min(),3))
json.dump({k:list(map(float,v)) for k,v in P.items()},open('joints2.json','w'),indent=0)
