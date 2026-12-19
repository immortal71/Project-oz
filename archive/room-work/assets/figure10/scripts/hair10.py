# figure10 hair: strand albedo/normal/roughness/anisotropy for the hair region of the AvatarHead atlas
import sys; sys.path.insert(0,'.'); from glbio import *
R=2048; rng=np.random.default_rng(7)
g=GLB(sys.argv[1]); OUT=sys.argv[2]
d=np.load('/home/agent/work/f10/headmaps.npz'); M=d['M']; mask=d['mask']
Pm=M[...,:3]; Nm=M[...,3:6]; Nm/=np.linalg.norm(Nm,axis=2,keepdims=True)+1e-9
alb=np.asarray(g.image(3).resize((R,R),Image.BICUBIC)).astype(np.float32)/255
lum=alb@[0.3,0.59,0.11]; y=Pm[...,1]; z=Pm[...,2]; x=Pm[...,0]
hair=mask&(blur(lum,2)<0.16)&(y>1.2)&~((z>0.15)&(y<1.383))
hair=(blur(hair.astype(np.float32),3)>0.5)&mask
# --- 3D strand direction: radial from crown on the surface + gravity, whorl at crown
C=np.array([-0.045,1.455,0.07],np.float32)
r=Pm-C; dist=np.linalg.norm(r,axis=2,keepdims=True)
dvec=r/(dist+1e-6)+np.array([0,-0.55,0])*np.clip((1.43-y)/0.08,0,1)[...,None]
dvec+=np.cross(Nm,r/(dist+1e-6))*(0.9*np.exp(-dist/0.035))
dvec-=Nm*np.sum(dvec*Nm,2,keepdims=True)
# uv jacobian (pixel units): solve d = a*Pu + b*Pv
Pu=(np.roll(Pm,-1,1)-np.roll(Pm,1,1))/2; Pv=(np.roll(Pm,-1,0)-np.roll(Pm,1,0))/2
g11=(Pu*Pu).sum(2); g12=(Pu*Pv).sum(2); g22=(Pv*Pv).sum(2); b1=(Pu*dvec).sum(2); b2=(Pv*dvec).sum(2)
det=g11*g22-g12*g12+1e-14; du=(g22*b1-g12*b2)/det; dv=(g11*b2-g12*b1)/det
nrm=np.sqrt(du*du+dv*dv)+1e-9; du/=nrm; dv/=nrm
# smooth the field a bit (seams/edges)
du=blur(du*hair,3); dv=blur(dv*hair,3); nrm=np.sqrt(du*du+dv*dv)+1e-9; du/=nrm; dv/=nrm
# --- LIC
fine=rng.random((R,R)).astype(np.float32)
clump=blur(rng.random((R,R)).astype(np.float32),4); clump=(clump-clump.mean())/clump.std()
ys,xs=np.nonzero(hair); acc1=np.zeros(len(ys),np.float32); acc2=np.zeros(len(ys),np.float32); wsum=0
for sgn in (1,-1):
    px=xs.astype(np.float32); py=ys.astype(np.float32)
    for k in range(36):
        w=np.exp(-(k/22)**2); acc1+=w*bilinear(fine,px,py); acc2+=w*bilinear(clump,px,py); wsum+=w
        ix=np.clip(px.round().astype(int),0,R-1); iy=np.clip(py.round().astype(int),0,R-1)
        px=px+sgn*du[iy,ix]; py=py+sgn*dv[iy,ix]
F=np.zeros((R,R),np.float32); Cl=np.zeros((R,R),np.float32)
F[ys,xs]=acc1/wsum; Cl[ys,xs]=acc2/wsum
f=F[ys,xs]; F[ys,xs]=(f-f.mean())/f.std(); c=Cl[ys,xs]; Cl[ys,xs]=(c-c.mean())/c.std()
h=0.7*F+0.45*Cl                     # strand height (zero mean)
u=np.clip(0.5+0.22*h,0,1)           # strand rank 0..1
# --- coverage: taper fade at nape/sides, soft hairline
edge=blur((hair|~mask).astype(np.float32),10)  # UV-island borders count as hair (no seam line)
top=np.clip((y-1.30)/0.12,0,1)                        # 0 at low nape/side, 1 on top
side=np.clip((np.abs(x+0.038)-0.04)/0.04,0,1)*np.clip((1.43-y)/0.06,0,1)
back=np.clip((0.09-z)/0.05,0,1)*np.clip((1.40-y)/0.10,0,1)
cov=np.clip(edge*1.6-0.45,0,1)*np.clip(1-0.55*np.maximum(side,back*(1-top*0.5)),0,1)
hairAmt=np.clip((cov-(1-u))*3.5+0.5,0,1)*np.clip(cov*3,0,1)
# --- albedo
low=blur(rng.random((R,R)).astype(np.float32),40); low=(low-low.mean())/(low.std()+1e-6)
t=np.clip(0.30+0.28*h+0.10*low,0,1)[...,None]
dark=np.array([11,9,8])/255; light=np.array([40,30,24])/255
hc=dark*(1-t)+light*t
scalp=np.array([112,84,68])/255*0.85
# scalp keeps a little of the original painted shading
scalpc=scalp*0.7+np.clip(alb*1.8,0,1)*0.3*np.array([1,0.85,0.75])
newc=scalpc*(1-hairAmt[...,None])+hc*hairAmt[...,None]
feather=blur(hair.astype(np.float32),3)[...,None]
outA=alb*(1-feather)+newc*feather
Image.fromarray((np.clip(outA,0,1)*255).astype(np.uint8)).save(OUT+'_albedo.jpg',quality=85)
# --- normal: merge with original head normal
on=np.asarray(g.image(2).resize((R,R),Image.BICUBIC)).astype(np.float32)/255*2-1
hh=(h*hairAmt)*0.9
gx=(np.roll(hh,-1,1)-np.roll(hh,1,1))/2; gy=(np.roll(hh,-1,0)-np.roll(hh,1,0))/2
nx=on[...,0]-gx*feather[...,0]; ny=on[...,1]+gy*feather[...,0]; nz=on[...,2]
L=np.sqrt(nx*nx+ny*ny+nz*nz); n=np.stack([nx,ny,nz],2)/L[...,None]
Image.fromarray(((n*0.5+0.5)*255).astype(np.uint8)).save(OUT+'_normal.jpg',quality=85)
# --- roughness (G) 0.48 skin, hair ~0.55-0.63, scalp 0.5
rough=0.48*(1-feather[...,0])+feather[...,0]*(0.50*(1-hairAmt)+hairAmt*(0.58+0.08*(1-u)))
mr=np.stack([np.ones_like(rough),rough,np.zeros_like(rough)],2)
Image.fromarray((mr*255).astype(np.uint8)).resize((1024,1024),Image.BILINEAR).save(OUT+'_mr.jpg',quality=85)
# --- anisotropy direction (tangent space: +x = +u, +y = image up = -v) and strength
an=np.stack([du*0.5+0.5,-dv*0.5+0.5,feather[...,0]*np.clip(hairAmt*1.2,0,1)],2)
Image.fromarray((np.clip(an,0,1)*255).astype(np.uint8)).resize((1024,1024),Image.BILINEAR).save(OUT+'_aniso.png')
Image.fromarray((np.clip(outA,0,1)*255).astype(np.uint8)).resize((900,900)).save('/home/agent/work/f10/hair_prev.png')
print('ok', hair.mean())
