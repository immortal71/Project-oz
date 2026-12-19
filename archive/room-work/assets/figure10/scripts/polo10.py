# figure10 polo: heathered navy albedo + fabric normal (pique, sitting folds, seams/hems) at 2048
import sys; sys.path.insert(0,'.'); from glbio import *
R=2048; rng=np.random.default_rng(11)
g=GLB(sys.argv[1]); OUT=sys.argv[2]
pr=g.mesh_prim('outfit_top_outfit_top_0'); a=pr['attributes']
M,mask=raster(g.acc(a['TEXCOORD_0']),[g.acc(a['POSITION']),g.acc(a['NORMAL'])],g.acc(pr['indices']),R)
P=M[...,:3]; x,y,z=P[...,0],P[...,1],P[...,2]
mf=mask.astype(np.float32)
# distance-ish to island edge (px): blurred mask
e1=blur(mf,3); e2=blur(mf,8)
seam=mask*np.exp(-((e1-0.62)/0.10)**2)            # ridge a few px inside each island edge (side seams, hems, collar edge)
stitch=mask*np.exp(-((e2-0.78)/0.05)**2)*(np.sin(np.arange(R)[None,:]*0.9+np.arange(R)[:,None]*0.9)>0.2)
# pique knit micro texture (honeycomb-ish cells, ~4px)
ii,jj=np.mgrid[0:R,0:R].astype(np.float32)
pique=(np.cos(ii*2*np.pi/4.2)*np.cos(jj*2*np.pi/4.2+np.pi*(np.floor(ii/4.2)%2)))*0.5
# sitting folds (3D space, so they continue across UV seams)
nz=lambda s: (lambda b:(b-b.mean())/(b.std()+1e-6))(blur(rng.random((R,R)).astype(np.float32),s))
warp=nz(25)*0.012
waist=np.clip((0.86-y)/0.16,0,1)                  # bunching above the waist / lower back
folds_back=np.sin((y+warp)*2*np.pi/0.035)*waist*(0.6+0.4*nz(30))
# diagonal drag folds from the armpits toward the waist, on the back and sides
cx=-0.04
sideK=np.clip((np.abs(x-cx)-0.06)/0.12,0,1)*np.clip((y-0.85)/0.15,0,1)*np.clip((1.12-y)/0.08,0,1)
diag=np.sin(((y-0.95)+0.6*np.abs(x-cx)+warp)*2*np.pi/0.05)*sideK
# shoulder blade / upper back soft folds
upper=np.sin((x*0.7+y+warp*1.5)*2*np.pi/0.09)*np.clip((y-1.0)/0.1,0,1)*0.5
H=(0.9*folds_back+0.8*diag+0.5*upper)*mask
H=blur(H,1)
on=np.asarray(g.image(12).resize((R,R),Image.BICUBIC)).astype(np.float32)/255*2-1
hgt=H*1.6+seam*1.4-stitch*0.6+pique*0.35*mask
gx=(np.roll(hgt,-1,1)-np.roll(hgt,1,1))/2; gy=(np.roll(hgt,-1,0)-np.roll(hgt,1,0))/2
nx=on[...,0]-gx*0.9; ny=on[...,1]+gy*0.9; nzz=on[...,2]
L=np.sqrt(nx*nx+ny*ny+nzz*nzz); n=np.stack([nx,ny,nzz],2)/L[...,None]
Image.fromarray(((n*0.5+0.5)*255).astype(np.uint8)).save(OUT+'_normal.jpg',quality=85)
# heathered navy albedo: lighter base, fibre streaks, cavity darkening, lighter stitches
base=np.array([27,35,62])/255
fib=blur(rng.random((R,R)).astype(np.float32),1); fib=(fib-fib.mean())/fib.std()
streak=nz(2)
heather=1+0.07*fib+0.05*streak+0.05*nz(60)
cav=1-0.18*np.clip(-blur(H,6)*0.8,0,1)+0.06*np.clip(blur(H,6),0,1)
A=base[None,None,:]*(heather*cav)[...,None]
A=A*(1-stitch[...,None]*0.5)+np.array([70,80,112])/255*stitch[...,None]*0.5
A=A*(1-0.12*seam[...,None])
old=np.asarray(g.image(13).resize((R,R),Image.BICUBIC)).astype(np.float32)/255
A=np.where(mask[...,None],A,old*1.9)
Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)).save(OUT+'_albedo.jpg',quality=80)
Image.fromarray(((n*0.5+0.5)*255).astype(np.uint8)).resize((900,900)).save('/home/agent/work/f10/polo_prev.png')
print('ok',mask.mean())
