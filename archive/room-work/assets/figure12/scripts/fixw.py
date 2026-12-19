# post-process weights: weld seams across meshes, smooth shirt weights spatially
import bpy, numpy as np
from mathutils.kdtree import KDTree
def get_w(o, names):
    W=np.zeros((len(o.data.vertices),len(names)))
    gi={vg.index:names.index(vg.name) for vg in o.vertex_groups if vg.name in names}
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in gi: W[v.index,gi[g.group]]=g.weight
    return W
def set_w(o, names, W):
    for vg in list(o.vertex_groups): o.vertex_groups.remove(vg)
    W=W/np.maximum(W.sum(1,keepdims=True),1e-9)
    for j,n in enumerate(names):
        idx=np.where(W[:,j]>1e-3)[0]
        if len(idx)==0: continue
        vg=o.vertex_groups.new(name=n)
        for i in idx: vg.add([int(i)],float(W[i,j]),'REPLACE')
def run(objs, names, shirt_names, radius=0.03, iters=3):
    data=[(o,np.array([o.matrix_world@v.co for v in o.data.vertices]),get_w(o,names)) for o in objs]
    allP=np.concatenate([d[1] for d in data]); allW=np.concatenate([d[2] for d in data])
    owner=np.concatenate([[i]*len(d[1]) for i,d in enumerate(data)])
    kd=KDTree(len(allP))
    for i,p in enumerate(allP): kd.insert(p,i)
    kd.balance()
    # fill unweighted verts from nearest weighted vert
    tot=allW.sum(1); good=np.where(tot>1e-3)[0]; bad=np.where(tot<=1e-3)[0]
    if len(bad):
        kg=KDTree(len(good))
        for j,i in enumerate(good): kg.insert(allP[i],j)
        kg.balance()
        for i in bad:
            hits=kg.find_n(allP[i],6); ws=np.array([1/(h[2]+1e-3) for h in hits])
            allW[i]=(allW[[good[h[1]] for h in hits]]*ws[:,None]).sum(0)/ws.sum()
    print('filled',len(bad))
    # weld coincident verts across meshes
    newW=allW.copy()
    for i,p in enumerate(allP):
        hits=kd.find_range(p,0.002)
        if len(hits)>1:
            newW[i]=np.mean([allW[h[1]] for h in hits],axis=0)
    allW=newW
    # spatial smoothing on shirt pieces (neighbours from shirt pieces only)
    shirt_idx=[i for i,d in enumerate(data) if d[0].name in shirt_names]
    sm=np.isin(owner,shirt_idx)
    kd2=KDTree(int(sm.sum())); ids=np.where(sm)[0]
    for j,i in enumerate(ids): kd2.insert(allP[i],j)
    kd2.balance()
    for it in range(iters):
        nw=allW.copy()
        for i in ids:
            hits=kd2.find_range(allP[i],radius)
            ws=np.array([np.exp(-(h[2]/(radius*0.5))**2) for h in hits]); js=[ids[h[1]] for h in hits]
            nw[i]=(allW[js]*ws[:,None]).sum(0)/ws.sum()
        allW=nw
    # shirt collar follows the neck/filler
    fi=[i for i,d in enumerate(data) if d[0].name.startswith('Face')]
    if fi:
        fm=np.where((owner==fi[0])&(allP[:,2]<1.42))[0]; kf=KDTree(len(fm))
        for j,i in enumerate(fm): kf.insert(allP[i],j)
        kf.balance()
        for i in np.where(np.isin(owner,shirt_idx))[0]:
            co,j,dist=kf.find(allP[i])
            w=min(max((0.05-dist)/0.03,0),1)
            if w>0: allW[i]=allW[i]*(1-w)+allW[fm[j]]*w
    # shorts lower part follows the trousers exactly
    ti=[i for i,d in enumerate(data) if d[0].name=='Trousers']; si=[i for i,d in enumerate(data) if d[0].name.startswith('Shorts')]
    if ti and si:
        tm=np.where(owner==ti[0])[0]; kt=KDTree(len(tm))
        for j,i in enumerate(tm): kt.insert(allP[i],j)
        kt.balance()
        for i in np.where(owner==si[0])[0]:
            z=allP[i][2]; w=min(max((0.86-z)/0.12,0),1)
            if w<=0: continue
            hits=kt.find_n(allP[i],4); ws=np.array([1/(h[2]+1e-3) for h in hits])
            tw=(allW[[tm[h[1]] for h in hits]]*ws[:,None]).sum(0)/ws.sum()
            allW[i]=allW[i]*(1-w)+tw*w
    off=0
    for o,P,W in data:
        set_w(o,names,allW[off:off+len(P)]); off+=len(P)
