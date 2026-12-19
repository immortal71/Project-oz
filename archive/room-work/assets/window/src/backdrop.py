import numpy as np, random, math
from PIL import Image, ImageDraw, ImageFilter
rng=np.random.default_rng(7); random.seed(7)
W,H=4096,2048            # supersampled, downsampled to 2048x1024
HOR=700                  # eye-level horizon row (z=1.6 m)
def fbm(w,h,oct=6,base=4,per=0.5,aniso=(1,1)):
    out=np.zeros((h,w),np.float32); amp=1; tot=0
    for o in range(oct):
        gw=max(2,int(base*aniso[0]*2**o)); gh=max(2,int(base*aniso[1]*2**o))
        g=rng.random((gh,gw)).astype(np.float32)
        im=Image.fromarray(g).resize((w,h),Image.BICUBIC)
        out+=np.asarray(im)*amp; tot+=amp; amp*=per
    out/=tot; out=(out-out.min())/(out.max()-out.min()); return out
def noise1d(n,oct=7,base=3,per=0.55):
    x=np.zeros(n); amp=1; tot=0
    for o in range(oct):
        k=base*2**o; g=rng.random(k+3)
        xs=np.linspace(0,k,n); i=xs.astype(int); f=xs-i; f=f*f*(3-2*f)
        x+=(g[i]*(1-f)+g[i+1]*f)*amp; tot+=amp; amp*=per
    x/=tot; return x
def col(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)/255
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# ---------------- sky
zen=col('#2f6fc4'); mid=col('#7fb0e6'); hor=col('#dcebf7'); haze_c=col('#e9f0f4')
t=np.clip(yy/HOR,0,1)[...,None]
sky=np.where(t<0.55, zen+(mid-zen)*(t/0.55)**1.2, mid+(hor-mid)*((t-0.55)/0.45)**1.6)
sky=sky.astype(np.float32)
# sun glow top-left
d=np.hypot((xx-700)/1.3,(yy+350))/1600.0
sky+= (np.exp(-d*d*6)[...,None])*np.array([0.20,0.16,0.07],np.float32)
# clouds
c1=fbm(W,H,7,3,0.55,(2.4,1.0)); c2=fbm(W,H,6,6,0.5,(3.0,1.0))
cl=np.clip((c1-0.52)*3.2,0,1)*np.clip((HOR-60-yy)/HOR*2.2,0,1)*np.clip(yy/200,0.35,1)
cl*=np.clip(0.55+c2,0,1)
shade=np.clip(1-cl*0.25-(1-np.clip((yy-0)/HOR,0,1))*0.0,0.7,1)
cloudc=np.stack([1.0*shade,0.995*shade,0.985*shade],-1)*np.array([1,1,1.0],np.float32)
cl3=(cl*0.85)[...,None]
sky=sky*(1-cl3)+cloudc*cl3
# cirrus streaks
ci=fbm(W,H,6,2,0.6,(6,0.7)); ci=np.clip((ci-0.55)*2.0,0,1)*np.clip(1-yy/(HOR*0.9),0,1)**1.2*0.35
sky=sky*(1-ci[...,None])+np.array([1,1,1],np.float32)*ci[...,None]
img=sky.copy()
def smooth(a,k): 
    return np.convolve(a,np.ones(k)/k,mode='same')
def layer(hline,base_col,hi_col,haze,snow=None,forest=False,streak=1.0,lightdir=1.0,detail=1.0):
    """hline: ridge row per column (y of top). fill below with colour."""
    global img
    mask=(yy>=hline[None,:]).astype(np.float32)
    mask=np.asarray(Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32)/255
    # slope shading: lit from the left => facing-left faces brighter
    slope=np.gradient(smooth(hline,25))*lightdir
    sl=np.clip(0.5-slope*0.55,0,1)[None,:]
    gully=fbm(W,H,7,8,0.6,(7,1.4))  # vertically stretched
    depth=np.clip((yy-hline[None,:])/ (H*0.18),0,1)
    s=np.clip(0.55*sl+0.45*gully*streak+ (1-depth)*0.12 ,0,1)
    c=base_col[None,None,:]*(1-s[...,None])+hi_col[None,:][None,:]*s[...,None] if False else base_col*(1-s[...,None])+hi_col*s[...,None]
    if snow is not None:
        thr=snow[0]
        sn=np.clip((thr-yy+(gully-0.5)*260+(fbm(W,H,6,10,0.55)-0.5)*160)/70,0,1)
        lit=np.clip(0.70+0.45*(sl-0.5)+0.30*(gully-0.5),0.45,1.0)
        sc=np.stack([lit*0.98,lit*0.99,np.clip(lit*1.03+0.03,0,1)],-1)
        c=c*(1-sn[...,None])+sc*sn[...,None]
    if forest:
        tr=fbm(W,H,6,120,0.6)
        c=c*(0.78+0.45*tr[...,None])
    hz=haze[0]; hzc=haze[1]
    c=c*(1-hz)+hzc*hz
    img=img*(1-mask[...,None])+c*mask[...,None]
X=np.arange(W)
# --- A: far snow range (Himalayan)
n=noise1d(W,8,3,0.6); rid=1-np.abs(2*noise1d(W,6,4,0.55)-1)
peaks=np.zeros(W)
for cx,hgt,wd in [(520,330,520),(1050,420,420),(1600,300,600),(2300,470,380),(2800,360,520),(3350,300,540),(3850,390,420)]:
    peaks+=hgt*np.maximum(0,1-np.abs(X-cx)/wd)**1.35
base=HOR-60
hA=base-(peaks*0.8+ rid*110 + n*70)*1.0
hA=np.minimum(hA,base+30)
layer(hA,col('#3f4a64'),col('#8a95b0'),(0.30,haze_c),snow=(HOR-235,),streak=1.0)
# --- B: mid blue ridge
nB=noise1d(W,8,2,0.6); hB=HOR-25-(nB*160+ noise1d(W,6,6,0.5)*50)
layer(hB,col('#556f8f'),col('#9cb2c6'),(0.30,haze_c),streak=0.8)
# --- C: green forested hills
nC=noise1d(W,8,3,0.55); hC=HOR+60-(nC*150)
layer(hC,col('#3f6446'),col('#8fae7e'),(0.20,haze_c),forest=True,streak=0.6)
# --- D: close hillside with terraces
nD=noise1d(W,7,2,0.5); hD=HOR+210-(nD*190)
layer(hD,col('#365a30'),col('#a3b96a'),(0.07,haze_c),forest=True,streak=0.5)
# terrace lines on D
terr=Image.new('RGBA',(W,H),(0,0,0,0)); dt=ImageDraw.Draw(terr)
for k in range(11):
    yb=np.clip(hD+20+k*22+ 12*np.sin(X/(130.0)+k),0,H-1)
    pts=[(int(x),float(yb[x])) for x in range(0,W,16)]
    dt.line(pts,fill=(214,222,120,95) if k%2 else (70,96,44,90),width=4)
terr=terr.filter(ImageFilter.GaussianBlur(1.2))
base_img=Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).convert('RGBA')
# only draw terraces where below hD (mask via polygon)
pm=Image.new('L',(W,H),0); ImageDraw.Draw(pm).polygon([(0,H)]+[(int(x),float(hD[x]+6)) for x in range(0,W,8)]+[(W,H)],fill=255)
terr.putalpha(Image.fromarray(np.minimum(np.asarray(terr.split()[3]),np.asarray(pm))))
base_img.alpha_composite(terr)
# ---------------- hill town (E)
town=Image.new('RGBA',(W,H),(0,0,0,0)); dr=ImageDraw.Draw(town)
walls=[('#f1e7d2','#cdbfa5'),('#e8c9a0','#bb9a72'),('#dfe6e3','#aeb8b5'),('#d97f62','#a95a44'),('#f0efe9','#c3c2bb'),('#c7d6e2','#93a6b5'),('#efc9c1','#c0958e'),('#e9d894','#bfae6b'),('#b9c9a5','#8d9c7a')]
roofs=['#7d8791','#9d5a47','#5d6d82','#b4bcc4','#6a5a52']
def house(x,y,w,h,flat=True,seed=0):
    r=random.Random(seed)
    lc,sc=r.choice(walls)
    sw=int(w*0.28)
    # body: lit face + shade side
    dr.rectangle([x,y-h,x+w-sw,y],fill=lc); dr.rectangle([x+w-sw,y-h,x+w,y],fill=sc)
    # floors lines + windows
    fl=max(1,h//34)
    for f in range(fl):
        fy=y-h+ (f+0.5)*h/fl
        for k in range(max(1,w//22)):
            wx=x+5+k*20
            if wx+9<x+w-sw: dr.rectangle([wx,fy-5,wx+9,fy+5],fill=(r.choice([(52,66,88),(40,52,70),(86,104,124)])))
    if flat:
        dr.rectangle([x-3,y-h-5,x+w+3,y-h],fill=r.choice(['#d8d2c4','#b5aea0']))
        if r.random()<0.35: # water tank
            tx=x+r.randint(6,max(7,w-26)); dr.ellipse([tx,y-h-30,tx+20,y-h-6],fill='#1d2224'); dr.rectangle([tx+3,y-h-8,tx+17,y-h-4],fill='#3a4246')
        if r.random()<0.25: dr.rectangle([x+4,y-h-18,x+14,y-h-5],fill='#c8cfd3')   # stair headroom
    else:
        rc=r.choice(roofs); ov=6
        dr.polygon([(x-ov,y-h),(x+w//2,y-h-int(w*0.33)),(x+w+ov,y-h)],fill=rc)
        dr.polygon([(x+w//2,y-h-int(w*0.33)),(x+w+ov,y-h),(x+w//2+int(w*0.12),y-h)],fill='#00000030')
for row,(yb,scale,hz) in enumerate([(HOR+175,0.55,0.18),(HOR+250,0.75,0.10),(HOR+345,1.0,0.04)]):
    x=random.randint(0,40)
    while x<W:
        # town clusters concentrated, with gaps (trees)
        cl=math.sin(x/430.0+row*1.7)+math.sin(x/177.0+row)
        if cl>-0.35:
            w=int(random.randint(46,96)*scale); h=int(random.randint(36,110)*scale)
            hn=np.interp(x,X,hD)
            y=int(max(yb,hn+row*40+30)+ random.randint(-10,10)*scale + 18*math.sin(x/300.0))
            house(x,y,w,h,flat=random.random()<0.62,seed=random.randint(0,10**6))
            x+=w+random.randint(-8,14)
        else: x+=random.randint(30,80)
town=town.filter(ImageFilter.GaussianBlur(1.8))
# slight haze on town
ta=np.asarray(town).astype(np.float32)/255; hz=0.10
ta[...,:3]=ta[...,:3]*(1-hz)+haze_c*hz
town=Image.fromarray((ta*255).astype(np.uint8),'RGBA')
base_img.alpha_composite(town)
# ---------------- trees between buildings & foreground
trees=Image.new('RGBA',(W,H),(0,0,0,0)); dt=ImageDraw.Draw(trees)
def tree(x,y,r,seed):
    rr=random.Random(seed); g=rr.choice([(46,92,48),(58,108,52),(38,78,46),(74,116,56)])
    dt.rectangle([x-2,y-r*0.2,x+2,y],fill=(70,52,38))
    for k in range(7):
        ox=rr.uniform(-r*0.6,r*0.6); oy=rr.uniform(-r*1.5,-r*0.5); rad=r*rr.uniform(0.55,0.9)
        sh=rr.uniform(0.75,1.1)
        c=tuple(int(min(255,v*sh)) for v in g)
        dt.ellipse([x+ox-rad,y+oy-rad,x+ox+rad,y+oy+rad],fill=c+(255,))
    for k in range(5): # sunlit highlights upper-left
        ox=rr.uniform(-r*0.6,0.1*r); oy=rr.uniform(-r*1.8,-r*1.0); rad=r*rr.uniform(0.25,0.45)
        c=tuple(int(min(255,v*1.5+10)) for v in g)
        dt.ellipse([x+ox-rad,y+oy-rad,x+ox+rad,y+oy+rad],fill=c+(255,))
for k in range(150):
    x=random.randint(0,W); row=random.choice([0,1,2])
    yb=[HOR+190,HOR+270,HOR+370][row]+random.randint(-14,26); r=[14,22,34][row]*random.uniform(0.8,1.5)
    tree(x,yb,r,random.randint(0,10**6))
trees=trees.filter(ImageFilter.GaussianBlur(0.9)); base_img.alpha_composite(trees)
near=Image.new('RGBA',(W,H),(0,0,0,0)); dn=ImageDraw.Draw(near)
dn.rectangle([0,HOR+560,W,H],fill=(52,84,46,255))
for k in range(520):
    x=random.randint(-40,W+40); y=HOR+random.randint(560,1000); r=random.randint(50,120)
    g=random.choice([(40,82,42),(56,104,48),(34,70,40),(72,116,54),(90,128,60)])
    dn.ellipse([x-r,y-r,x+r,y+r],fill=g+(255,))
    dn.ellipse([x-r*0.8-r*0.2,y-r*0.8-r*0.2,x+r*0.1,y+r*0.1],fill=tuple(min(255,int(v*1.35+8)) for v in g)+(255,))
near=near.filter(ImageFilter.GaussianBlur(5))
mk=Image.new('L',(W,H),0); ImageDraw.Draw(mk).rectangle([0,HOR+560,W,H],fill=255)
mk=mk.filter(ImageFilter.GaussianBlur(28)); 
base_img.paste(near,(0,0),Image.composite(near.split()[3],Image.new('L',(W,H),0),mk))
# prayer flags string
fl=Image.new('RGBA',(W,H),(0,0,0,0)); df=ImageDraw.Draw(fl)
pts=[(300+i*14, HOR+345+ 36*math.sin(i/58*math.pi)) for i in range(0,59)]
df.line(pts,fill=(60,50,44,255),width=2)
for i,(px,py) in enumerate(pts[::2]):
    c=['#2a5db0','#f2f2f2','#d63a2f','#3a9a4b','#f0c93a'][i%5]
    df.rectangle([px-5,py+2,px+5,py+14],fill=c)
base_img.alpha_composite(fl)
# global warm grade + gentle vignette on the final, down-sample
out=base_img.convert('RGB').resize((2048,1024),Image.LANCZOS)
a=np.asarray(out).astype(np.float32)/255
a=np.clip(a*np.array([1.02,1.0,0.97]),0,1)
Image.fromarray((a*255).astype(np.uint8)).save('/home/agent/work/w2_window/win/backdrop_2048x1024.png')
# ---- ground disc texture (top-down, 1024)
G=1024; gi=Image.new('RGB',(G,G),(78,104,58)); gd=ImageDraw.Draw(gi)
gn=fbm(G,G,6,6,0.55); ga=np.asarray(gi).astype(np.float32)/255
ga*= (0.8+0.45*gn[...,None]); gi=Image.fromarray((np.clip(ga,0,1)*255).astype(np.uint8)); gd=ImageDraw.Draw(gi)
gd.rectangle([0,448,G,456],fill=(120,114,98))
for k in range(420):
    x=random.randint(0,G); y=random.randint(0,G); r=random.randint(14,34); c=random.choice([(46,92,48),(58,108,52),(38,78,46)])
    gd.ellipse([x-r,y-r,x+r,y+r],fill=c); gd.ellipse([x-r*0.7-3,y-r*0.7-3,x+r*0.1,y+r*0.1],fill=tuple(int(v*1.35) for v in c))
gi=gi.filter(ImageFilter.GaussianBlur(3.0)); gi.save('/home/agent/work/w2_window/win/ground_1024.png')
print('done')
