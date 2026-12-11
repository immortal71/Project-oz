import numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"tex"); os.makedirs(D,exist_ok=True)
R=np.random.default_rng(7)
def sn(h,w,beta=2.0,ax=1,ay=1,seed=0):
    r=np.random.default_rng(seed); F=np.fft.fft2(r.standard_normal((h,w)))
    fy=np.fft.fftfreq(h)[:,None]*h*ay; fx=np.fft.fftfreq(w)[None,:]*w*ax
    k=np.sqrt(fx**2+fy**2); k[0,0]=1e9; n=np.real(np.fft.ifft2(F/k**(beta/2)))
    return (n-n.min())/(n.max()-n.min())
def nrm(h,s):
    dx=np.roll(h,-1,1)-np.roll(h,1,1); dy=np.roll(h,-1,0)-np.roll(h,1,0)
    n=np.dstack([-dx*s,dy*s,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    return Image.fromarray(((n*0.5+0.5)*255).astype(np.uint8))
def sv(a,name,mode=None):
    a=np.clip(a,0,1); Image.fromarray((a*255).astype(np.uint8)).save(os.path.join(D,name))
# plaster 1024 (2m tile)
N=1024; lo=sn(N,N,3.2,seed=1); hi=sn(N,N,1.6,seed=2); mid=sn(N,N,2.4,seed=3)
base=np.array([0.78,0.71,0.60]); col=base[None,None,:]*(0.93+0.09*lo[...,None])+0.03*(mid[...,None]-0.5)
sv(col,"plaster_col.jpg"); sv(0.78+0.14*hi,"plaster_rgh.png"); nrm(0.6*mid+0.4*hi,6).save(D+"/plaster_nrm.png")
# brick 1024 = 0.96m, brick 0.24x0.08
yy,xx=np.mgrid[0:N,0:N]/N*0.96; row=(yy//0.08).astype(int); off=(row%2)*0.12
bx=((xx+off)//0.24).astype(int); lx=(xx+off)%0.24; ly=yy%0.08
mort=(lx<0.011)|(ly<0.011); bid=(row*7+bx*13)%97
rr=np.random.default_rng(3).random(200)[bid]; spec=sn(N,N,1.2,seed=5)
bc=np.dstack([0.50+0.12*rr,0.22+0.06*rr,0.13+0.03*rr])*(0.85+0.3*spec[...,None])
mc=np.array([0.62,0.58,0.52])[None,None,:]*(0.9+0.2*spec[...,None])
c=np.where(mort[...,None],mc,bc); resid=(sn(N,N,3,seed=9)>0.72)&~mort
c=np.where(resid[...,None],c*0.4+np.array([0.8,0.76,0.68])*0.6,c); sv(c,"brick_col.jpg")
h=np.where(mort,0.0,1.0)*0.7+0.3*spec; h=np.array(Image.fromarray((h*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)))/255
nrm(h,8).save(D+"/brick_nrm.png"); sv(np.where(mort,0.95,0.82),"brick_rgh.png")
# wood grain 1024 tileable
def wood(name,c1,c2,seed):
    g=sn(N,N,2.2,ax=0.08,ay=1,seed=seed); rings=(g*18)%1.0; f=sn(N,N,1.4,ax=0.2,seed=seed+1)
    t=(0.65*rings+0.35*f)[...,None]; c=np.array(c1)*(1-t)+np.array(c2)*t
    sv(c,name+"_col.jpg"); sv(0.45+0.2*f,name+"_rgh.png"); nrm(rings*0.3+f*0.4,3).save(D+f"/{name}_nrm.png")
wood("woodA",[0.36,0.18,0.09],[0.22,0.10,0.05],11); wood("woodB",[0.24,0.12,0.06],[0.14,0.07,0.035],21)
# floor 2048x1820 for 3.6x3.2, planks along x, 0.12 wide
W,H=2048,1820; ppm=W/3.6; G=sn(512,2048,2.2,ax=1,ay=0.06,seed=31); Gr=(G*22)%1.0; Gf=sn(512,2048,1.4,seed=32)
Y,X=np.mgrid[0:H,0:W]; rw=int(0.12*ppm); rowi=Y//rw; rng=np.random.default_rng(4)
offs=rng.random(40)*ppm*1.2; L=int(1.3*ppm); pid=((X+offs[rowi])//L).astype(int); lxp=((X+offs[rowi])%L).astype(int)
key=(rowi*31+pid*7)%211; tone=rng.random(211)[key]; ox=rng.integers(0,2048,211)[key]; oy=rng.integers(0,512,211)[key]
gi=Gr[(Y%rw+oy)%512,(lxp+ox)%2048]; gf=Gf[(Y%rw+oy)%512,(lxp+ox)%2048]
t=(0.6*gi+0.4*gf); c1=np.array([0.42,0.22,0.11]); c2=np.array([0.25,0.12,0.06])
col=c1*(1-t[...,None])+c2*t[...,None]; col*=(0.8+0.35*tone)[...,None]
gap=((Y%rw)<2)|(lxp<2); col[gap]*=0.25
def segd(px,py,a,b):
    a=np.array(a);b=np.array(b);d=b-a;tt=np.clip(((px-a[0])*d[0]+(py-a[1])*d[1])/(d@d),0,1)
    return np.hypot(px-a[0]-tt*d[0],py-a[1]-tt*d[1])
px=X/ppm-1.8; py=1.6-Y/ppm  # image top = +y (back wall)
paths=[((0.55,-1.55),(0.2,-0.3)),((0.2,-0.3),(-0.86,0.45)),((0.2,-0.3),(0.3,0.85)),((0.2,-0.3),(1.2,0.86)),((0.2,-0.3),(-0.5,-0.5))]
dm=np.min([segd(px,py,a,b) for a,b in paths],axis=0); wear=np.exp(-(dm/0.22)**2)*(0.6+0.4*sn(H,W,2,seed=8)[:H,:W] if False else np.exp(-(dm/0.22)**2))
col=col*(1+0.18*wear[...,None]); col=col*(1-0.1*wear[...,None])+0.1*wear[...,None]*col.mean(2,keepdims=True)
sv(col,"floor_col.jpg"); rg=0.32+0.08*gf+0.3*wear; rg[gap]=0.9; sv(rg,"floor_rgh.png")
hh=gi*0.25+gf*0.3; hh[gap]=-0.6; nrm(hh,4).save(D+"/floor_nrm.png")
# rug dhaka 1024x683 (1.5x1.0); cells
cw,ch=150,100; cy,cx=np.mgrid[0:ch,0:cw]
RED=[0.50,0.06,0.05];BLK=[0.06,0.05,0.05];ORG=[0.80,0.42,0.08];CRM=[0.82,0.76,0.62];GRN=[0.10,0.30,0.18]
pat=np.zeros((ch,cw,3))+RED; p=18; u=(cx%p)-p/2; v=(cy%p)-p/2; dd=(np.abs(u)+np.abs(v)).astype(int)
pal=[BLK,ORG,RED,CRM,BLK,RED,GRN,RED,BLK,RED]; 
for i,cc in enumerate(pal): pat[dd==i]=cc
bd=np.minimum(np.minimum(cx,cw-1-cx),np.minimum(cy,ch-1-cy))
pat[bd<10]=BLK; zz=((cx+cy)%6<3)|((cx-cy)%6<3); m=(bd>=3)&(bd<8); pat[m&zz]=ORG; pat[m&~zz]=CRM; pat[bd<2]=RED
img=np.kron(pat,np.ones((7,7,1)))[:683,:1024]; wy,wx=np.mgrid[0:683,0:1024]
wv=0.85+0.15*np.sin(wx*np.pi/3.5)**2*np.cos(wy*np.pi/3.5)**2; img=img*wv[...,None]*(0.92+0.12*sn(683,1024,2,seed=40)[...,None])
sv(img,"rug_col.jpg"); nrm(wv,3).save(D+"/rug_nrm.png")
# plaid duvet 512
n=512; yy,xx=np.mgrid[0:n,0:n]; a=((xx%128)<40).astype(float); b=((yy%128)<40).astype(float)
c=np.array([0.70,0.58,0.46])*(1-0.25*a[...,None])*(1-0.25*b[...,None]); th=((xx%128)//3==20)|((yy%128)//3==20); c[th]=[0.45,0.16,0.12]
c*=(0.92+0.08*np.sin(xx*np.pi/2)**2)[...,None]; sv(c,"duvet_col.jpg")
wv=0.5+0.5*np.sin(xx*np.pi/2)*np.sin(yy*np.pi/2); nrm(wv,1.5).save(D+"/weave_nrm.png")
# fonts
FB="/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"; FR="/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
FS="/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"; FA="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"; FU="/usr/share/fonts/opentype/unifont/unifont.otf"
f=lambda p,s:ImageFont.truetype(p,s)
# A4 doc 724x1024
im=Image.new("RGB",(724,1024),(232,228,216)); d=ImageDraw.Draw(im)
d.text((60,60),"APPLICATION FOR REGULATORY APPROVAL",font=f(FB,26),fill=(30,30,34))
d.text((60,100),"To: Nepal Rastra Bank, Central Office, Baluwatar, Kathmandu",font=f(FS,17),fill=(40,40,44))
d.text((60,128),"Subject: Request for approval to commence operations",font=f(FS,17),fill=(40,40,44))
yv=180
for lab in ["Name of company:","Registered address:","Nature of business:","Date of application:"]:
    d.text((60,yv),lab,font=f(FS,17),fill=(40,40,44)); d.line((250,yv+19,660,yv+19),fill=(90,90,95),width=1); yv+=42
body=("We respectfully request approval to commence operations as described in the enclosed "
      "documents. All supporting materials, including the business plan, technical architecture "
      "and compliance policies, are attached for your review. We will provide any further "
      "information the Bank may require.")
import textwrap
for ln in textwrap.wrap(body,70): d.text((60,yv+10),ln,font=f(FR,17),fill=(45,45,50)); yv+=24
yv+=30
for i in range(1,6): d.text((60,yv),f"Enclosure {i}: "+["Business plan","Founder documents","Technical architecture","Compliance policy","Projected financials"][i-1],font=f(FS,16),fill=(50,50,55)); yv+=24
d.text((60,900),"Signature: ______________________",font=f(FS,17),fill=(40,40,44))
st=Image.new("L",(420,150),0); sd=ImageDraw.Draw(st); sd.rectangle((6,6,413,143),outline=255,width=8); sd.rectangle((20,20,399,129),outline=255,width=3)
sd.text((48,22),"PENDING",font=f(FA,92),fill=255); st=st.rotate(13,expand=True,resample=Image.BICUBIC)
sp=np.array(st)/255*(sn(st.size[1],st.size[0],1.0,seed=50)>0.33); a=np.array(im).astype(float)/255; oy,ox=560,160
reg=a[oy:oy+st.size[1],ox:ox+st.size[0]]; m=sp[...,None]*0.85; reg[:]=reg*(1-m)+np.array([0.72,0.08,0.07])*m; sv(a,"doc_col.jpg")
# box label 512x320
im=Image.new("RGB",(512,320),(236,232,222)); d=ImageDraw.Draw(im); d.rectangle((6,6,505,313),outline=(30,30,30),width=4)
d.text((22,22),"FUNDED.",font=f(FA,64),fill=(25,25,28)); d.text((22,96),"SHUT DOWN.",font=f(FA,64),fill=(25,25,28)); d.text((22,170),"TOO EARLY.",font=f(FA,64),fill=(160,30,25))
d.text((300,40),"CONTENTS:",font=f(FB,18),fill=(30,30,30)); d.text((300,64),"AI tools for",font=f(FS,18),fill=(30,30,30)); d.text((300,88),"B2B stores",font=f(FS,18),fill=(30,30,30))
xb=24
for i in range(70):
    wdt=int(R.integers(1,4)); d.rectangle((xb,262,xb+wdt,300),fill=(25,25,25)); xb+=wdt+int(R.integers(1,4))
im.save(D+"/label_col.jpg")
cb=sn(512,512,1.5,seed=60); cc=np.array([0.55,0.40,0.24])*(0.9+0.15*cb[...,None]); sv(cc,"cardboard_col.jpg")
# arcade screen 128x160 -> 512x640, marquee 256x64->512x128
sc=Image.new("RGB",(128,160),(6,8,20)); d=ImageDraw.Draw(sc); u=f(FU,16)
for i in range(40): x,y=R.integers(0,128),R.integers(20,150); d.point((int(x),int(y)),fill=(200,200,230))
d.text((4,2),"SCORE 0420",font=u,fill=(250,230,90))
for (x,y,r) in [(20,40,6),(70,70,8),(100,30,5),(40,100,7),(95,110,5)]:
    d.line((x-1,y-r-14,x,y-r),fill=(240,120,30),width=3); d.ellipse((x-r,y-r,x+r,y+r),fill=(150,120,100)); d.point((x-2,y-2),fill=(90,70,60))
d.polygon([(64,128),(56,146),(72,146)],fill=(90,220,255)); d.rectangle((62,146,66,150),fill=(255,150,40))
sc.resize((512,640),Image.NEAREST).save(D+"/arcade_screen.png")
mq=Image.new("RGB",(256,64),(20,10,40)); d=ImageDraw.Draw(mq); d.text((30,8),"METEOR",font=f(FU,32),fill=(255,170,40)); d.text((140,8),"DODGE",font=f(FU,32),fill=(255,90,40))
mq=mq.resize((512,128),Image.NEAREST); mq.save(D+"/arcade_marquee.png")
# calendar 512x768 Dec 2026 (1 Dec = Tuesday)
im=Image.new("RGB",(512,768),(234,230,220)); d=ImageDraw.Draw(im)
sky=np.linspace(0,1,330)[:,None,None]*np.array([0.25,0.35,0.6])+np.array([0.10,0.12,0.25]); ph=np.repeat(sky,512,1)
xs=np.arange(512); rr=np.random.default_rng(2)
for k,(base,amp,colr) in enumerate([(200,90,[0.75,0.78,0.85]),(250,40,[0.18,0.2,0.3]),(290,25,[0.1,0.1,0.16])]):
    ridge=base-amp*np.abs(np.sin(xs/80+k))-np.cumsum(rr.normal(0,1.5,512))*0.3
    mm=np.arange(330)[:,None]>ridge[None,:]; ph[mm]=colr
im.paste(Image.fromarray((np.clip(ph,0,1)*255).astype(np.uint8)),(0,0)); d.text((150,345),"DECEMBER 2026",font=f(FB,30),fill=(40,40,50))
for i,dn in enumerate(["SUN","MON","TUE","WED","THU","FRI","SAT"]): d.text((24+i*68,395),dn,font=f(FB,16),fill=(150,40,35) if i==6 else (60,60,70))
for day in range(1,32):
    pos=day+1; r_,c_=pos//7,pos%7; d.text((30+c_*68,430+r_*62),str(day),font=f(FS,24),fill=(150,40,35) if c_==6 else (50,50,60))
im.save(D+"/calendar_col.jpg")
print("tex done")
