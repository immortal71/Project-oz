import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi
random.seed(7); np.random.seed(7)
SRC='/home/user/work/live/tex_x/whiteboard_0.jpg'
F='/home/user/work/fonts/'
im=Image.open(SRC).convert('RGB'); W,H=im.size
a=np.asarray(im).astype(np.float32)
# ink colours sampled from the board
def ink(x0,y0,x1,y1):
    p=a[y0:y1,x0:x1].reshape(-1,3); s=p.sum(1); return tuple(int(v) for v in p[s<np.percentile(s,3)].mean(0))
RED=ink(120,90,1180,190); BLUE=ink(130,360,950,420); BLACK=ink(120,560,950,620)
GREEN=ink(1500,400,1660,430)
print('inks',RED,BLUE,GREEN,BLACK)
# ink-free background: grey closing (max) removes dark strokes, then blur
bg=np.stack([ndi.grey_closing(a[...,c],size=(31,31)) for c in range(3)],-1)
bg=np.stack([ndi.gaussian_filter(bg[...,c],18) for c in range(3)],-1)
# keep fine board grain from the original in erased areas
grain=a-np.stack([ndi.gaussian_filter(a[...,c],3) for c in range(3)],-1)
grain=np.clip(grain,-4,4)
out=a.copy()
def erase(x0,y0,x1,y1,feather=10):
    m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1; m=ndi.gaussian_filter(m,feather)[...,None]
    global out; out=out*(1-m)+(bg+grain*0.0+np.random.normal(0,1.2,a.shape))*m
S=1.024
# regions (display coords x S)
PLOT=(int(1185*S),int(205*S),int(1945*S),int(651*S))
BOX=(int(1425*S),int(1282*S),int(1932*S),int(1438*S))
erase(*PLOT,feather=6); erase(*BOX,feather=4)
base=Image.fromarray(np.clip(out,0,255).astype(np.uint8))
# --- ink layer at 2x for smooth strokes
K=2; layer=Image.new('RGBA',(W*K,H*K),(0,0,0,0)); d=ImageDraw.Draw(layer)
def jit(pts,amp=1.2,freq=0.02):
    ph=random.random()*10; o=[]
    for i,(x,y) in enumerate(pts):
        o.append((x+amp*math.sin(i*freq*7+ph), y+amp*math.sin(i*freq*5+ph*1.7)))
    return o
def line(pts,col,w=7,amp=1.0):
    pts=[(x*K,y*K) for x,y in jit(pts,amp)]
    d.line(pts,fill=col+(235,),width=int(w*K),joint='curve')
    r=w*K/2
    for x,y in (pts[0],pts[-1]): d.ellipse((x-r,y-r,x+r,y+r),fill=col+(235,))
def dashed(p0,p1,col,w=4,dash=16,gap=12):
    L=math.dist(p0,p1); n=int(L/(dash+gap))+1
    for i in range(n):
        t0=i*(dash+gap)/L; t1=min(1,(i*(dash+gap)+dash)/L)
        if t0>=1: break
        line([(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t) for t in np.linspace(t0,t1,6)],col,w,0.3)
def text(s,xy,size,col,font='Kalam-Bold.ttf',rot=0,alpha=235,anchor='ls',sp=0.0):
    f=ImageFont.truetype(F+font,int(size*K))
    tmp=Image.new('RGBA',(int(size*K*len(s)*(0.9+sp))+200,int(size*K*2.2)),(0,0,0,0))
    td=ImageDraw.Draw(tmp); x=100
    for ch in s:
        td.text((x,int(size*K*1.5)+random.uniform(-1,1)*K),ch,font=f,fill=col+(alpha,),anchor='ls')
        x+=f.getlength(ch)+sp*size*K
    tmp=tmp.rotate(rot,resample=Image.BICUBIC,center=(100,int(size*K*1.5)))
    layer.alpha_composite(tmp,(int(xy[0]*K)-100,int(xy[1]*K)-int(size*K*1.5)))
def arrow(p,dirn,col,w=7,L=26):
    ang=math.atan2(dirn[1],dirn[0])
    for s in (+1,-1):
        a2=ang+math.pi+s*0.42
        line([p,(p[0]+L*math.cos(a2),p[1]+L*math.sin(a2))],col,w,0.2)
# --- bias/variance plot
ox,oy=int(1418),int(640); x1,ytop=int(1925),int(262)
line([(ox,oy+4),(ox,ytop)],BLACK,7,0.6); arrow((ox,ytop),(0,-1),BLACK)
line([(ox-4,oy),(x1,oy)],BLACK,7,0.6); arrow((x1,oy),(1,0),BLACK)
lam=np.linspace(0.0,1.0,160)
var=0.74*np.exp(-3.3*lam)+0.03; bias=0.04+0.80*lam**2; noise=0.12; test=var+bias+noise
xs=ox+30+lam*(x1-ox-80); sy=lambda v: oy-30-v/1.10*(oy-ytop-70)
line(list(zip(xs,sy(var))),GREEN,6.5,0.8)
line(list(zip(xs,sy(bias))),BLUE,6.5,0.8)
line(list(zip(xs,sy(test))),RED,7.5,0.8)
i=int(np.argmin(test)); bx=xs[i]
print('min test',round(float(test[i]),3),'at lam',round(float(lam[i]),3),'start',round(float(test[0]),2),'end',round(float(test[-1]),2))
dashed((bx,oy-6),(bx,sy(test[i])-60),BLACK,4,16,12)
R='Kalam-Regular.ttf'
text('test error',(xs[8]+18,sy(test[8])-34),40,RED,R,rot=1.5,sp=0.14)
text('bias\u00b2',(xs[-1]-80,sy(bias[-1])+122),40,BLUE,R,rot=-1,sp=0.14)
text('variance',(xs[104],sy(var[104])-18),40,GREEN,R,rot=-1.5,sp=0.14)
text('error',(1236,318),40,BLACK,R,rot=-1.5,sp=0.16)
# --- beta-hat on the boxed result (beta at ~ (143,805) display)
hx,hy=137*S,742*S
line([(hx-6,hy+16),(hx+14,hy-2),(hx+34,hy+16)],RED,6,0.3)
# --- loss contours touching the L1 diamond at its right corner (sparse solution)
cx,cy,r=1485*S,1075*S,106*S
th=math.radians(-25); ea,eb=1.0,0.55
C=np.array([cx+r+0.62*110*S,cy-0.62*60*S])
def q(p):
    d0=p-C; u=d0[0]*math.cos(th)+d0[1]*math.sin(th); v=-d0[0]*math.sin(th)+d0[1]*math.cos(th)
    return (u/ea)**2+(v/eb)**2
corner=np.array([cx+r,cy])
dia=[np.array([cx+r*math.cos(t)/(abs(math.cos(t))+abs(math.sin(t))),cy+r*math.sin(t)/(abs(math.cos(t))+abs(math.sin(t)))]) for t in np.linspace(0,2*math.pi,2000)]
qmin=min(q(p) for p in dia); print('corner q',q(corner),'diamond min q',qmin)
for k,f in enumerate([1.0,1.5,2.0]):
    rr=math.sqrt(q(corner)*f*f); pts=[]
    for t in np.linspace(0,2*math.pi,200):
        u=rr*ea*math.cos(t); v=rr*eb*math.sin(t)
        pts.append((C[0]+u*math.cos(th)-v*math.sin(th), C[1]+u*math.sin(th)+v*math.cos(th)))
    if k>=1: pts=[p for p in pts if p[1]>925*S and p[0]<1935*S]  # keep clear of the labels
    if k<2 or True: line(pts,BLACK,3.4,0.3)
d.ellipse(((C[0]-5)*K,(C[1]-5)*K,(C[0]+5)*K,(C[1]+5)*K),fill=BLACK+(230,))
d.ellipse(((corner[0]-8)*K,(corner[1]-8)*K,(corner[0]+8)*K,(corner[1]+8)*K),fill=RED+(240,))
# --- box text
text('MITx 6.86x',(1452*S,1338*S),52,RED,rot=0.8)
text('Stats & Data Science',(1452*S,1385*S),36,RED,'Kalam-Regular.ttf',rot=0.4)
text('MicroMasters',(1452*S,1424*S),36,RED,'Kalam-Regular.ttf',rot=0.2)
layer=layer.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
res=base.convert('RGBA'); res.alpha_composite(layer); res=res.convert('RGB')
res.save('/home/user/work/wb/board_v20.png'); res.save('/home/user/work/wb/board_v20.jpg',quality=92)
