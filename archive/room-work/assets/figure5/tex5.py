import numpy as np
from PIL import Image, ImageFilter
T='/home/agent/work/f5/tex/'; O='/home/agent/work/f5/tex5/'
def load(n): return np.asarray(Image.open(T+n).convert('RGB')).astype(np.float32)/255
def save(a,n): Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(O+n)
# head: hair region = dark, low-saturation; recolour to near-black brown with contrast for strands
h = load('AvatarHead_Image_2.png')
lum = h@np.array([.3,.59,.11]); sat = h.max(-1)-h.min(-1)
m = np.clip((0.36-lum)/0.12,0,1)*np.clip((0.10-sat)/0.06,0,1)
m = np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)/255
detail = (lum/ (np.asarray(Image.fromarray((lum*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)/255+1e-3))
hair = np.array([0.045,0.032,0.024])[None,None,:]*np.clip(detail,0.4,2.2)[...,None]**1.6
h = h*(1-m[...,None]) + hair*m[...,None]
save(h,'head_albedo.png')
# eyes: dark brown iris
e = load('AvatarLeftEyeball_Image_5.png'); H,W,_=e.shape
yy,xx=np.mgrid[0:H,0:W]; r=np.hypot(xx-256,yy-201)
iris = np.clip((54-r)/3,0,1); pupil=np.clip((26-r)/3,0,1)
ang=np.arctan2(yy-201,xx-256); fib=0.85+0.15*np.sin(ang*60)*np.sin(r*0.7)
col=np.stack([0.20*fib,0.11*fib,0.05*fib],-1)*(0.6+0.8*np.clip(r/54,0,1))[...,None]
col=col*(1-pupil[...,None])+0.02*pupil[...,None]
e=e*(1-iris[...,None])+col*iris[...,None]
save(e,'eye_albedo.png')
def tint(n,rgb,out,keep_bright=None):
    a=load(n); l=a@np.array([.3,.59,.11]); ref=np.percentile(l,55)+1e-4
    k=np.clip(l/ref,0.45,1.6)**0.8; t=np.array(rgb)[None,None,:]*k[...,None]
    if keep_bright is not None:
        w=np.clip((l-keep_bright)/0.08,0,1)[...,None]; t=t*(1-w)+a*w
    save(t,out)
tint('outfit_top_Image_14.png',(0.055,0.075,0.15),'top_albedo.png')
tint('outfit_shoes_Image_12.png',(0.10,0.10,0.11),'shoes_albedo.png',keep_bright=0.62)
