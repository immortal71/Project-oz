import numpy as np
from PIL import Image
rng=np.random.default_rng(3)
def pnoise(n,sig):   # periodic gaussian-filtered noise
    a=rng.standard_normal((n,n)); f=np.fft.fft2(a); k=np.fft.fftfreq(n)
    g=np.exp(-(k[:,None]**2+k[None,:]**2)*(2*np.pi*sig)**2/2); r=np.real(np.fft.ifft2(f*g)); return (r-r.min())/(r.max()-r.min())
# ---- linen sheer RGBA 1024 (tile = 0.5 m)
N=1024
th=64   # threads per tile => 8 mm... 0.5m/64 = 7.8 mm (stylised coarse weave visible at close-up)
u=np.arange(N)
wv=0.5+0.5*np.sin(2*np.pi*u*th/N)       # warp thread profile
yy,xx=np.meshgrid(u,u,indexing='ij')
warp=0.5+0.5*np.sin(2*np.pi*xx*th/N); weft=0.5+0.5*np.sin(2*np.pi*yy*th/N)
chk=((xx*th//N+yy*th//N)%2==0)
weave=np.where(chk,warp,weft)
# slubs: per-thread random thickness variation, long streaks
row=np.repeat(rng.random(th),N//th); col=np.repeat(rng.random(th),N//th)
slubr=np.fft.ifft(np.fft.fft(rng.random(N))*np.exp(-(np.fft.fftfreq(N)*N/18.0)**2)).real
slubr=(slubr-slubr.min())/(slubr.max()-slubr.min())
slubc=np.fft.ifft(np.fft.fft(rng.random(N))*np.exp(-(np.fft.fftfreq(N)*N/18.0)**2)).real
slubc=(slubc-slubc.min())/(slubc.max()-slubc.min())
slub=np.where(chk,slubc[None,:]*0+row[None,:]*0.5+slubc[None,:]*0.5, 0)  # unused tidy
dens=0.55+0.30*weave+0.18*(np.where(chk,col[None,:],row[:,None])-0.5)+0.22*(pnoise(N,10)-0.5)
dens+=0.20*(np.where(chk,slubc[None,:],slubr[:,None])-0.5)
dens=np.clip(dens,0,1)
alpha=np.clip(0.30+0.55*dens,0,1)       # sheer: gaps in weave let light through
base=np.array([0.93,0.91,0.86])
tone=0.90+0.10*(dens)+0.04*(pnoise(N,40)-0.5)
rgb=base[None,None,:]*tone[...,None]
rgb=np.clip(rgb,0,1)
rgba=np.dstack([rgb**(1/2.2),alpha]); Image.fromarray((rgba*255).astype(np.uint8),'RGBA').save('linen_sheer.png')
# hem/heading: more opaque
rgba2=rgba.copy(); rgba2[...,3]=np.clip(0.80+0.2*dens,0,1); Image.fromarray((rgba2*255).astype(np.uint8),'RGBA').save('linen_hem.png')
# ---- stone sill 1024: honed warm-grey limestone with fine grain and faint veins
n1=pnoise(N,6); n2=pnoise(N,2); n3=rng.random((N,N))
vein=np.abs(np.sin((xx*0.012+yy*0.004+n2*5.0)))**14
stone=np.array([0.80,0.78,0.73])[None,None,:]*(0.90+0.16*n1[...,None]+0.05*(n3[...,None]-0.5))
stone=stone*(1-0.18*vein[...,None])+np.array([0.5,0.48,0.44])*0.18*vein[...,None]
sp=(rng.random((N,N))>0.9985)
stone[sp]*=0.55
Image.fromarray((np.clip(stone,0,1)**(1/2.2)*255).astype(np.uint8)).save('sill_stone.png')
# stone roughness (honed) 
rg=np.clip(0.42+0.18*pnoise(N,3)+0.05*n3,0,1); Image.fromarray((rg*255).astype(np.uint8)).save('sill_rough.png')
