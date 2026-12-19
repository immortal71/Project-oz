# builds improved textures into /home/agent/work/fig4_out/tex4/
import numpy as np, os
from PIL import Image, ImageFilter
T='/home/agent/work/fig4_out/tex/'; O='/home/agent/work/fig4_out/tex4/'; os.makedirs(O, exist_ok=True)
rng=np.random.default_rng(7)
def load(n): return np.asarray(Image.open(T+n).convert('RGB')).astype(np.float32)/255
def save(a,n): Image.fromarray((np.clip(a,0,1)*255+0.5).astype(np.uint8)).save(O+n)
def blur(a, r):
    return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
def lowfreq_noise(h,w,scale,seed):
    r=np.random.default_rng(seed); small=r.random((max(2,h//scale),max(2,w//scale)))
    return np.asarray(Image.fromarray((small*255).astype(np.uint8)).resize((w,h),Image.BICUBIC)).astype(np.float32)/255
# ---------- head albedo
A=load('AvatarHead_Image_2_BSDF_PRINCIPLED.png'); H,W,_=A.shape
yy,xx=np.mgrid[0:H,0:W]
lum=A.mean(2)
# hair mask: dark, low-saturation strands outside the face oval (texture is upside-down: face centre ~ (512,600))
face=((xx-512)/235.)**2+((yy-610)/300.)**2<1.0
ears=(((xx-225)/70.)**2+((yy-575)/110.)**2<1)|(((xx-800)/70.)**2+((yy-575)/110.)**2<1)
skin_ref=np.median(A[face & (lum>0.5)],axis=0)
dark=np.clip((skin_ref.mean()-blur(lum[...,None].repeat(3,2),3)[...,0]-0.10)/0.25,0,1)
hair=np.clip(dark*(~face)*(~ears)*(yy>380),0,1)
hair=blur(hair[...,None].repeat(3,2),2)[...,0]
# hair: deeper, cooler near-black brown, keep strand detail
hcol=np.array([0.10,0.075,0.06]); k=np.clip(lum/0.32,0.45,1.9)[...,None]
A=A*(1-hair[...,None]*0.18)
# beard/stubble zone (chin+upper lip): lift dark stubble 55% toward skin -> younger
beard=((xx-512)/225.)**2+((yy-400)/170.)**2<1
bmask=blur((beard&(lum<skin_ref.mean()-0.02)).astype(np.float32)[...,None].repeat(3,2),6)[...,0]*0.75
A=A*(1-bmask[...,None])+skin_ref*bmask[...,None]
# skin life: warm cheeks/nose/ears, low-frequency blotch, fine mottling (only where skin)
skin=(1-hair)*(lum>0.35)
cheeks=np.exp(-(((xx-380)/70.)**2+((yy-560)/60.)**2))+np.exp(-(((xx-644)/70.)**2+((yy-560)/60.)**2))+0.8*np.exp(-(((xx-512)/40.)**2+((yy-570)/45.)**2))
ear=np.exp(-(((xx-225)/60.)**2+((yy-575)/90.)**2))+np.exp(-(((xx-800)/60.)**2+((yy-575)/90.)**2))
red=np.array([1.0,0.86,0.84])
A=A*(1-(0.22*cheeks+0.25*ear)[...,None]*skin[...,None]*(1-red))
blot=(lowfreq_noise(H,W,24,1)-0.5)*0.06+(lowfreq_noise(H,W,6,2)-0.5)*0.035
A=A*(1+blot[...,None]*skin[...,None]*np.array([0.6,1.0,1.1]))
A=A*np.array([1.02,1.0,0.97])  # slightly warmer overall
# local contrast (unsharp)
A=np.clip(A+0.6*(A-blur(A,2.0)),0,1)
save(A,'head_albedo.png')
# ---------- head normal: 2048, original + pores
N=np.asarray(Image.open(T+'AvatarHead_Image_3_NORMAL_MAP.png').convert('RGB').resize((1024,1024),Image.BICUBIC)).astype(np.float32)/255*2-1
h2=1024
r=np.random.default_rng(3)
pn=r.random((h2,h2)).astype(np.float32)
pores=np.asarray(Image.fromarray((pn*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32)/255
pores=(pores-pores.mean())
fine=np.asarray(Image.fromarray((r.random((h2,h2))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5))).astype(np.float32)/255-0.5
hgt=pores*1.0+fine*0.35
hm=np.asarray(Image.fromarray((hair*255).astype(np.uint8)).resize((h2,h2))).astype(np.float32)/255
st=0.45*(1-hm)
gx=np.roll(hgt,-1,1)-np.roll(hgt,1,1); gy=np.roll(hgt,-1,0)-np.roll(hgt,1,0)
n2=np.stack([-gx*st,gy*st,np.ones_like(gx)],-1)
out=np.concatenate([N[...,:2]+n2[...,:2], (N[...,2:3]*n2[...,2:3])],-1)
out/=np.linalg.norm(out,axis=-1,keepdims=True)
save(out*0.5+0.5,'head_normal.png')
# ---------- sweater: knit (stockinette V columns) normal at 2048 merged with original folds
N=np.asarray(Image.open(T+'outfit_top_Image_15_NORMAL_MAP.png').convert('RGB').resize((2048,2048),Image.BICUBIC)).astype(np.float32)/255*2-1
yy,xx=np.mgrid[0:2048,0:2048].astype(np.float32)
px,py=7.0,6.0
cx=(xx/px)%1.0; cyv=(yy/py+0.55*np.abs(2*cx-1))%1.0
lobe=np.sin(np.pi*cx)**0.7*(0.5+0.5*np.cos(2*np.pi*(cyv-0.5)))
yarn=0
hk=lobe+yarn
gx=np.roll(hk,-1,1)-np.roll(hk,1,1); gy=np.roll(hk,-1,0)-np.roll(hk,1,0)
st=0.9
n2=np.stack([-gx*st,gy*st,np.ones_like(gx)],-1)
out=np.concatenate([N[...,:2]*1.4+n2[...,:2], (N[...,2:3]*n2[...,2:3])],-1)
out/=np.linalg.norm(out,axis=-1,keepdims=True)
save(out*0.5+0.5,'top_normal.png')
# sweater albedo: navy (heathered), knit grooves darker, uses original's shading
A=load('outfit_top_Image_14_BSDF_PRINCIPLED.png'); A=np.asarray(Image.fromarray((A*255).astype(np.uint8)).resize((2048,2048),Image.BICUBIC)).astype(np.float32)/255
l=A.mean(2); k=np.clip(l/np.percentile(l,55),0.55,1.4)**0.6
heather=1+(r.random((2048,2048))-0.5)*0.10
navy=np.array([0.085,0.11,0.19])
col=navy*(k*(0.80+0.22*lobe)*heather)[...,None]
save(col,'top_albedo.png')
print('ok')
