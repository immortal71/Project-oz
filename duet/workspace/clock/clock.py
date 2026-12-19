import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi
src=Image.open('/home/user/work/live/tex_x/w2_wall_clock_0.png').convert('RGB')
a=np.asarray(src).astype(np.float32)
bg=np.stack([ndi.gaussian_filter(ndi.grey_closing(a[...,c],size=(41,41)),10) for c in range(3)],-1)
N=1024; K=4; S=N*K
ink=Image.new('L',(S,S),0); d=ImageDraw.Draw(ink); c=S/2
R=478*K
for i in range(60):
    t=math.radians(i*6); major=i%5==0
    L=(70 if major else 26)*K; w=(13 if major else 4.5)*K
    if i%15==0: L=80*K; w=15*K
    x0,y0=c+R*math.sin(t),c-R*math.cos(t); x1,y1=c+(R-L)*math.sin(t),c-(R-L)*math.cos(t)
    d.line([(x0,y0),(x1,y1)],fill=255,width=int(w))
f=ImageFont.truetype('/home/user/work/fonts/Barlow-Medium.ttf',int(112*K))
RN=330*K
for h in range(1,13):
    t=math.radians(h*30); x,y=c+RN*math.sin(t),c-RN*math.cos(t)
    d.text((x,y),str(h),font=f,fill=255,anchor='mm')
ink=ink.resize((N,N),Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.35))
m=np.asarray(ink).astype(np.float32)[...,None]/255*0.97
col=np.array([0x1A,0x1A,0x1A],np.float32)
out=bg*(1-m)+col*m
Image.fromarray(out.clip(0,255).astype(np.uint8)).save('face_v20.png')
