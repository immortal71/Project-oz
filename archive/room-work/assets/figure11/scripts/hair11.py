# figure11 hair (figure10 + clean tapered nape hairline, skin-coloured neck, no dark halo): strand albedo/normal/roughness/anisotropy for the hair region of the AvatarHead atlas
import sys; sys.path.insert(0,'.'); from glbio import *
R=2048; rng=np.random.default_rng(7)
g=GLB(sys.argv[1]); OUT=sys.argv[2]; HL=float(sys.argv[3]) if len(sys.argv)>3 else 1.272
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
# --- figure11: neat tapered nape line on the back of the head
bk=np.clip((0.105-z)/0.035,0,1)*mask
xc=(x+0.038)/0.055
yl=HL+0.016*np.clip(xc*xc,0,1.5)
nape=np.clip((y-yl)/0.008,0,1); nape=nape*nape*(3-2*nape)
cov=cov*(1-bk)+bk*nape*np.clip(edge*1.6-0.45,0,1)*np.clip(1-0.55*side,0,1)
skinzone=bk*(1-np.clip((y-yl+0.001)/0.004,0,1))
# skin layer: fill from clean skin (outside hair + its dark halo), multi-scale normalised blur
hd=blur(hair.astype(np.float32),34)>0.01
sk=(mask&~hd&(lum>0.28)&(y<1.42)).astype(np.float32)
skin=np.zeros_like(alb); wacc=np.zeros((R,R),np.float32)
for rr in (12,40,120):
    w=blur(sk,rr); c=blur(alb*sk[...,None],rr)/(w[...,None]+1e-6)
    take=np.clip(w*8,0,1)*(1-wacc); skin+=c*take[...,None]; wacc+=take
skin=skin+(1-np.clip(wacc,0,1))[...,None]*(alb[sk>0].mean(0))
skin=skin/np.maximum(wacc+(1-np.clip(wacc,0,1)),1e-3)[...,None]
skin=skin*(1+0.03*blur(rng.random((R,R)).astype(np.float32)-0.5,1)[...,None]*4)
lumS=skin@[0.3,0.59,0.11]
# remove the grey halo around the hair on neck/back/behind ears
hd2=blur(hair.astype(np.float32),34)>0.01
hz=mask&hd2&~hair&(y<1.38)&(z<0.15)
dk=np.clip((lumS-lum)/0.06,0,1)*blur(hz.astype(np.float32),2)
alb=alb*(1-dk[...,None])+skin*dk[...,None]
hairAmt=np.clip((cov-(1-u))*3.5+0.5,0,1)*np.clip(cov*3,0,1)
# --- albedo
low=blur(rng.random((R,R)).astype(np.float32),40); low=(low-low.mean())/(low.std()+1e-6)
t=np.clip(0.30+0.28*h+0.10*low,0,1)[...,None]
dark=np.array([11,9,8])/255; light=np.array([40,30,24])/255
hc=dark*(1-t)+light*t
scalp=np.array([112,84,68])/255*0.85
# scalp keeps a little of the original painted shading
scalpc=scalp*0.7+np.clip(alb*1.8,0,1)*0.3*np.array([1,0.85,0.75])
lowb=(bk*np.clip((1.37-y)/0.05,0,1))[...,None]   # nape: scalp under the fade is skin, slightly shaded
scalpc=scalpc*(1-lowb)+skin*np.array([0.62,0.58,0.58])*lowb
newc=scalpc*(1-hairAmt[...,None])+hc*hairAmt[...,None]
feather=blur(hair.astype(np.float32),3)[...,None]
outA=alb*(1-feather)+newc*feather
skinzone=skinzone*blur(hd.astype(np.float32),8)
outA=outA*(1-skinzone[...,None])+skin*skinzone[...,None]
# dark seam/edge pixels on the neck -> skin; pad outside the islands so mips/seams don't pull dark texels in
lo=outA@[0.3,0.59,0.11]; dz=(bk>0)*(y<yl)*np.clip((lumS-lo-0.04)/0.05,0,1)
outA=outA*(1-dz[...,None])+skin*dz[...,None]
mk=mask.astype(np.float32); pad=blur(outA*mk[...,None],3)/(blur(mk,3)[...,None]+1e-6); pw=np.clip(blur(mk,3)*20,0,1)
outA=np.where(mask[...,None],outA,pad*pw[...,None]+outA*(1-pw[...,None]))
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
Image.fromarray((np.clip(outA,0,1)*255).astype(np.uint8)).resize((900,900)).save('/home/agent/work/f11/hair_prev.png')
print('ok', hair.mean())
