import numpy as np
from PIL import Image
from scipy import ndimage
S=1024; rng=np.random.default_rng(5)
fu,fv=np.load('flow.npy')   # unit flow in UV (u right, v down), pixels
def sample(img,x,y):
    return ndimage.map_coordinates(img,[y,x],order=1,mode='wrap')
def lic(noise,steps,step=1.0):
    gy,gx=np.mgrid[0:S,0:S].astype(np.float64); acc=np.zeros((S,S)); wsum=0
    for sgn in (1,-1):
        x,y=gx.copy(),gy.copy()
        for k in range(steps):
            u=sample(fu,x,y); v=sample(fv,x,y)
            x+=sgn*u*step; y+=sgn*v*step
            w=1-k/steps; acc+=w*sample(noise,x,y); wsum+=w
    return acc/wsum
def norm(a,lo=2,hi=98):
    p0,p1=np.percentile(a,[lo,hi]); return np.clip((a-p0)/(p1-p0),0,1)
# fine strands: white noise, long thin streaks
fine=norm(lic(rng.random((S,S)),28,1.0))
# clumps: blurred noise (blob size ~10 px) streaked further along the flow
cn=0.65*ndimage.gaussian_filter(rng.random((S,S)),6.5)+0.35*ndimage.gaussian_filter(rng.random((S,S)),2.5)
clump=norm(lic(cn/cn.std(),45,1.8))
# clump gaps: thin dark separation lines between clumps (ridges of a mid-scale streak field)
gn=ndimage.gaussian_filter(rng.random((S,S)),4.0)
g=norm(lic(gn,40,1.8)); gap=np.clip(1-np.abs(g-0.5)*2.2,0,1)**3
img=np.dstack([clump,fine,gap])
Image.fromarray((img*255).astype(np.uint8)).save('hair_clump.png')
Image.fromarray((img*255).astype(np.uint8)).save('hair_clump.webp',quality=92)
# preview over the hair area
Image.fromarray((img*255).astype(np.uint8)).crop((0,0,400,300)).resize((800,600)).save('/tmp/clump_crop.png')
print('ok')
