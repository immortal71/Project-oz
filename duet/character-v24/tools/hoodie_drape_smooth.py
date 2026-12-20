import json,numpy as np,sys
d=json.load(open('hood.json'))
P=np.array(d['pos']).reshape(-1,3); N0=np.array(d['nor']).reshape(-1,3); I=np.array(d['idx']).reshape(-1,3)
M=np.array(d['mw']).reshape(4,4).T; R=M[:3,:3]; t=M[:3,3]
W=P@R.T+t; n=len(P)
args=dict(a.split('=') for a in sys.argv[1:])
YT=float(args.get('yt',0.86)); YB=float(args.get('yb',0.79)); IT=int(args.get('it',30)); LAM=float(args.get('lam',0.5)); MU=float(args.get('mu',-0.53)); MAXD=float(args.get('maxd',0.02))
y=W[:,1]; s=np.clip((YT-y)/(YT-YB),0,1); w=s*s*(3-2*s)
# adjacency (cotangent-free uniform; use edge-length inverse weights for stability)
e=np.vstack([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); e=np.unique(np.sort(e,1),axis=0)
import scipy.sparse as sp
A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr()
deg=np.array(A.sum(1)).ravel()
def lap(X): return (A@X)/deg[:,None]-X
X=W.copy()
for k in range(IT):
  X=X+(LAM*w)[:,None]*lap(X)
  X=X+(MU*w)[:,None]*lap(X)
# rim pass: the torn-paper teeth along the free edges of the sleeves (also a little above the main zone)
RT=float(args.get('rt',0.885)); RB=float(args.get('rb',0.82)); RIT=int(args.get('rit',0))
if RIT:
  a=W[I[:,1]]-W[I[:,0]]; b=W[I[:,2]]-W[I[:,0]]; fn=np.cross(a,b); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
  E=np.vstack([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); fid=np.tile(np.arange(len(I)),3)
  Es=np.sort(E,1); order=np.lexsort((Es[:,1],Es[:,0])); Es=Es[order]; fid=fid[order]
  same=np.all(Es[1:]==Es[:-1],1); i0=np.where(same)[0]
  dots=np.sum(fn[fid[i0]]*fn[fid[i0+1]],1); sharp=Es[i0][dots<0.2]
  rim=np.zeros(n,bool); rim[sharp.ravel()]=True
  sr=np.clip((RT-W[:,1])/(RT-RB),0,1); wr=sr*sr*(3-2*sr)*rim
  Ar=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr()
  Ar=Ar.multiply(rim[None,:]).tocsr(); dr=np.maximum(np.array(Ar.sum(1)).ravel(),1)
  for k in range(RIT):
    L=(Ar@X)/dr[:,None]-X; X=X+(0.5*wr)[:,None]*L
    L=(Ar@X)/dr[:,None]-X; X=X+(-0.52*wr)[:,None]*L
  near=rim|((A@rim.astype(float))>0); near=near|((A@near.astype(float))>0)
  wb=np.clip(sr*sr*(3-2*sr),0,1)*0.6*near
  for k in range(6):
    X=X+(0.5*wb)[:,None]*lap(X); X=X+(-0.53*wb)[:,None]*lap(X)
  w=np.maximum(w,np.clip(sr*sr*(3-2*sr),0,1)*(np.linalg.norm(X-W,axis=1)>1e-5))
  print('rim verts',rim.sum(),'in zone',(wr>0).sum())
# limit displacement
D=X-W; L=np.linalg.norm(D,axis=1); f=np.minimum(1,MAXD/np.maximum(L,1e-9)); X=W+D*f[:,None]
# soft gravity folds: a z offset that depends only on (x, y), so both skins of the shell move together
FA=float(args.get('fa',0.006)); FT=float(args.get('ft',0.80)); FB=float(args.get('fb',0.50))
sf=np.clip((FT-W[:,1])/(FT-FB),0,1); wf=w*sf*sf*(3-2*sf)
xx=W[:,0]; yy=W[:,1]
f=0.6*np.sin(2*np.pi*xx/float(args.get('fw1',0.07))+1.2*np.sin(2*np.pi*yy/0.33))+0.4*np.sin(2*np.pi*xx/float(args.get('fw2',0.115))+0.7+3.0*yy)
X[:,2]+=FA*wf*f
# chair constraint: keep each vertex on its original side of the backrest
C=np.array(d['chair']).reshape(-1,3)
bx=(C[:,0]>-1.08)&(C[:,0]<-0.64)&(C[:,1]>0.37)&(C[:,2]>-0.65)&(C[:,2]<-0.45)
Cb=C[bx]
def zr(yy,xx):
  m=(np.abs(Cb[:,1]-yy)<0.03)&(np.abs(Cb[:,0]-xx)<0.08)
  if m.sum()<2: m=(np.abs(Cb[:,1]-yy)<0.03)
  if m.sum()<2: return None
  return Cb[m,2].min(),Cb[m,2].max(),Cb[m,0].min(),Cb[m,0].max()
fixed=0
for i in np.where(w>0)[0]:
  yy=W[i,1]
  if yy<0.37 or yy>0.92: continue
  r=zr(yy,W[i,0])
  if r is None: continue
  zmin,zmax,xmin,xmax=r
  if not (xmin-0.01<X[i,0]<xmax+0.01): continue
  if W[i,2]>=zmax and X[i,2]<zmax+0.002: X[i,2]=zmax+0.002; fixed+=1
  elif W[i,2]<=zmin and X[i,2]>zmin-0.002: X[i,2]=zmin-0.002; fixed+=1
# normals
def vn(X):
  a=X[I[:,1]]-X[I[:,0]]; b=X[I[:,2]]-X[I[:,0]]; fn=np.cross(a,b)
  V=np.zeros_like(X); 
  for j in range(3): np.add.at(V,I[:,j],fn)
  return V/np.maximum(np.linalg.norm(V,axis=1,keepdims=True),1e-12)
N0w=N0@R.T
Vo=vn(W); print('orig normal agreement (upper)', np.mean(np.sum(Vo[w==0]*N0w[w==0],1)))
Vn=vn(X)
Nn=(1-w)[:,None]*N0w+w[:,None]*Vn; Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)
# metric: mean dihedral roughness in lower part (angle between adjacent face normals)
def rough(X,mask):
  a=X[I[:,1]]-X[I[:,0]]; b=X[I[:,2]]-X[I[:,0]]; fn=np.cross(a,b); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
  # face adjacency via vertex-sharing approx: compare face normal with vertex normal
  V=vn(X); dev=np.degrees(np.arccos(np.clip(np.sum(fn[:,None,:]*V[I],2),-1,1))).mean(1)
  fm=mask[I].all(1); return dev[fm].mean(), np.percentile(dev[fm],95)
low=w>0.99
print('lower rough before', rough(W,low), 'after', rough(X,low), 'moved mean %.4f max %.4f'%(np.linalg.norm(X-W,axis=1)[low].mean(),np.linalg.norm(X-W,axis=1).max()), 'chair fixes',fixed)
print('bbox before',W.min(0).round(3),W.max(0).round(3),'after',X.min(0).round(3),X.max(0).round(3))
# back to local
Ri=np.linalg.inv(R); Xl=(X-t)@Ri.T; Nl=Nn@Ri.T
out=np.hstack([Xl,Nl]).astype(np.float32)
np.save('smooth_out.npy',out); np.save('smooth_w.npy',w)
if RIT:
  m=rim&(W[:,1]>0.70)&(W[:,1]<0.86)
  dd=np.linalg.norm(X-W,axis=1)
  print('rim 0.70-0.86 n',m.sum(),'moved mean %.4f max %.4f'%(dd[m].mean(),dd[m].max()))
  for xs in [(-1.13,-0.95),(-0.75,-0.58)]:
    mm=m&(W[:,0]>xs[0])&(W[:,0]<xs[1]); print(xs,mm.sum(),'moved %.4f'%dd[mm].mean())
