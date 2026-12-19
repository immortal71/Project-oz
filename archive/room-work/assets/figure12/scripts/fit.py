import sys; sys.path.insert(0,'/home/agent/fig12')
import json, numpy as np
import bpy
from mathutils import Vector, Matrix
from common import load_joe, verts
bpy.ops.wm.read_factory_settings(use_empty=True)
J=load_joe()
P={k:np.array(v) for k,v in json.load(open('joints0.json')).items()}
UA=verts(J['Arms_Hand_0']); HA=verts(J['Arms_Torso_0']); LG=verts(J['Legs_Legs_0'])
SH=verts(J['Shorts_Shorts_0']); SHO=verts(J['Shoes_Shoes_0']); FACE=verts(J['Face_Face_0'])
def pca(X):
    c=X.mean(0); u,s,vt=np.linalg.svd(X-c,full_matrices=False); return c,vt,s
FING=['Thumb','Index','Middle','Ring','Pinky']
for side,sg in (('Left',1),('Right',-1)):
    ua=UA[UA[:,0]*sg>0.1]; ha=HA[HA[:,0]*sg>0.1]
    # wrist = centroid of the upper-arm mesh's lowest 1.5cm (its boundary at the wrist)
    zmin=ua[:,2].min(); W=ua[ua[:,2]<zmin+0.015].mean(0)
    S=P[f'{side}Arm'].copy()
    # shoulder: centroid of upper-arm verts near the top, x inset
    S=np.array([sg*0.165,0.0,1.32])
    ax=(W-S)/np.linalg.norm(W-S)
    tl=np.linalg.norm(P[f'{side}ForeArm']-P[f'{side}Arm'])/np.linalg.norm(P[f'{side}Hand']-P[f'{side}Arm'])
    t=np.dot(ua-S,ax); L=np.linalg.norm(W-S)
    sl=ua[np.abs(t-tl*L)<0.012]; E=sl.mean(0)
    dS=S-P[f'{side}Arm']
    P[f'{side}Shoulder']=P[f'{side}Shoulder']+dS*np.array([0.5,1,1])
    P[f'{side}Arm']=S; P[f'{side}ForeArm']=E
    for k,f in (('ForeArm1',1/3),('ForeArm2',2/3)): P[f'{side}{k}']=E+(W-E)*f
    # hand frame
    c,vt,s=pca(ha); fd=vt[0]
    if np.dot(fd, c-W)<0: fd=-fd
    nrm=vt[2]
    # thumb side: hand verts farthest from axis line
    rel=ha-W; along=rel@fd; perp=rel-np.outer(along,fd)
    th=vt[1] if np.dot(vt[1],np.array([0,-1,0]))>0 else -vt[1]   # thumb forward (-y) in A-pose
    nrm=np.cross(fd,th); nrm/=np.linalg.norm(nrm)
    # teenager hand frame
    tW=P[f'{side}Hand']; tfd=(P[f'{side}HandMiddle1']-tW); tfd/=np.linalg.norm(tfd)
    tth=P[f'{side}HandThumb2']-tW; tth=tth-np.dot(tth,tfd)*tfd; tth/=np.linalg.norm(tth)
    tn=np.cross(tfd,tth)
    R=np.stack([fd,th,nrm],1)@np.stack([tfd,tth,tn],1).T
    tlen=np.linalg.norm(P[f'{side}HandMiddle4']-tW); jlen=along.max()
    sc=jlen/tlen*0.97
    for k in list(P):
        if k.startswith(f'{side}Hand') and k!=f'{side}Hand':
            P[k]=W+sc*(R@(P[k]-tW))
    P[f'{side}Hand']=W
    # refine each finger: fit line to nearby verts
    for it in range(3):
        for f in FING:
            ch=[f'{side}Hand{f}{i}' for i in (1,2,3,4)]
            base=P[ch[0]]; tip=P[ch[3]]; d=(tip-base); Lf=np.linalg.norm(d); d/=Lf
            r=ha-base; a=r@d; pp=r-np.outer(a,d); dist=np.linalg.norm(pp,axis=1)
            m=(a>0.2*Lf)&(a<1.25*Lf)&(dist<0.012)
            if m.sum()<20: print('few',side,f,m.sum()); continue
            c2,vt2,_=pca(ha[m]); d2=vt2[0]*np.sign(np.dot(vt2[0],d))
            # tip = farthest projection
            a2=(ha[m]-c2)@d2; tipn=c2+d2*a2.max()
            # keep base, shift rest along new direction
            # move base toward line too
            bp=c2+d2*np.dot(base-c2,d2)
            newbase=base*0.5+bp*0.5 if f!='Thumb' else base*0.7+bp*0.3
            seg=[np.linalg.norm(P[ch[i+1]]-P[ch[i]]) for i in range(3)]; tot=sum(seg)
            Lnew=np.linalg.norm(tipn-newbase)-0.003; dn=(tipn-newbase)/np.linalg.norm(tipn-newbase)
            acc=0; P[ch[0]]=newbase
            for i in range(3): acc+=seg[i]/tot*Lnew; P[ch[i+1]]=newbase+dn*acc
    print(side,'S',S.round(3),'E',E.round(3),'W',W.round(3),'handscale',round(sc,3))
    # legs
    lg=LG[LG[:,0]*sg>0]
    def ring(z,src=lg,h=0.01): s_=src[np.abs(src[:,2]-z)<h]; return s_.mean(0)
    K=P[f'{side}Leg'].copy(); 
    # knee: z ~ from teenager, centre of leg slice; ankle ~ slice at z of teen ankle
    P[f'{side}Leg']=ring(K[2]); A=ring(min(max(P[f'{side}Foot'][2],0.15),0.2))
    P[f'{side}Foot']=np.array([A[0],A[1]+0.01,P[f'{side}Foot'][2]])
    sho=SHO[SHO[:,0]*sg>0]; P[f'{side}ToeBase']=np.array([sho[:,0].mean(), sho[:,1].min()+0.06, 0.03]); P[f'{side}Toe_End']=np.array([sho[:,0].mean(), sho[:,1].min()+0.01,0.03])
    sh=SH[SH[:,0]*sg>0]; P[f'{side}UpLeg'][0]=sg*0.09; P[f'{side}UpLeg'][1]=sh[:,1].mean()
# spine: straight above hips, centre of torso y
for k in ('Hips','Spine','Spine1','Spine2'): P[k][1]=SH[:,1].mean()+0.0
# neck/head: from face mesh: neck centroid at chin height and head centre
neck=FACE[np.abs(FACE[:,2]-1.43)<0.01]; P['Neck']=neck.mean(0)*[1,1,0]+[0,0,P['Neck'][2]]
for k in ('Neck1','Neck2','Head','HeadTop_End'): P[k][1]=FACE[np.abs(FACE[:,2]-1.55)<0.01][:,1].mean()+0.01
P['Neck'][1]=FACE[np.abs(FACE[:,2]-1.45)<0.01][:,1].mean()
eyes=verts(J['Eyes_Eyes_0'])
for side,sg in (('Left',1),('Right',-1)): e=eyes[eyes[:,0]*sg>0]; P[f'{side}Eye']=e.mean(0)
json.dump({k:list(map(float,v)) for k,v in P.items()},open('joints1.json','w'),indent=0)
