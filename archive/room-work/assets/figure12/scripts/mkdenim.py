# procedural tileable denim (albedo, normal, roughness) 1024
import numpy as np
from PIL import Image
N=1024; rng=np.random.default_rng(3)
y,x=np.mgrid[0:N,0:N].astype(np.float32)
def tile_noise(scale,oct=4):
    out=np.zeros((N,N),np.float32); amp=1
    for o in range(oct):
        f=scale*2**o; g=rng.standard_normal((f,f)).astype(np.float32)
        from numpy.fft import fft2,ifft2
        # upsample periodic via fourier
        G=np.fft.fft2(g); big=np.zeros((N,N),complex)
        h=f//2; big[:h,:h]=G[:h,:h]; big[:h,-h:]=G[:h,-h:]; big[-h:,:h]=G[-h:,:h]; big[-h:,-h:]=G[-h:,-h:]
        out+=amp*np.real(np.fft.ifft2(big))*(N*N/(f*f)); amp*=0.5
    out-=out.mean(); out/=out.std()+1e-6; return out
P=12   # twill period px (repeats 1024/12 ~ 85 lines per tile)
tw=np.sin(2*np.pi*((x+y*0.5)/P))   # diagonal twill (3/1 like)
tw=np.sign(tw)*np.abs(tw)**0.6
warp=np.sin(2*np.pi*x/(P/3))*0.3
slub=tile_noise(4,3)            # vertical slub streaks: stretch noise along y
streak=np.repeat(np.repeat(tile_noise(64,1)[:, :],1,0),1,1)
vs=np.roll(tile_noise(128,1),0,0)
# vertical streaks: average noise along y
vstreak=np.tile(tile_noise(256,1).mean(0,keepdims=True),(N,1)); vstreak/=vstreak.std()+1e-6
fine=tile_noise(256,2)
h=0.55*tw+0.15*warp+0.1*fine
light=0.5+0.5*tw
base=np.array([0.018,0.03,0.07]); white=np.array([0.22,0.26,0.34])
mix=np.clip(0.07+0.17*light+0.035*vstreak+0.015*slub+0.03*fine,0,1)[...,None]
alb=base*(1-mix)+white*mix
alb*=(1+0.02*slub)[...,None]
Image.fromarray((np.clip(alb,0,1)**(1/2.2)*255).astype(np.uint8)).save('/home/agent/fig12/tex/denim_albedo.png')
# normal from height (periodic gradients)
gx=(np.roll(h,-1,1)-np.roll(h,1,1))*0.5; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*0.5
s=1.6; n=np.dstack([-gx*s,gy*s,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
Image.fromarray(((n*0.5+0.5)*255).astype(np.uint8)).save('/home/agent/fig12/tex/denim_normal.png')
r=np.clip(0.82+0.06*fine-0.04*light,0,1)
Image.fromarray((r*255).astype(np.uint8)).save('/home/agent/fig12/tex/denim_rough.png')
