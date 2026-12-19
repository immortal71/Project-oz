import sys,io,math,shutil
sys.path.insert(0,'/home/user/work/tools'); import glb
from PIL import Image, ImageDraw, ImageFont
F='/home/user/work/fonts/'; LS='/usr/share/fonts/truetype/liberation/'
def bf(n,s): return ImageFont.truetype(F+n,int(s))
def sf(n,s): return ImageFont.truetype(LS+n,int(s))
K=3

def flow(d,L,T,x0,items,pub,gap=40):
    # items: [(text,fontfn,size,fill)], pub: (text,fontfn,size,fill); shrink sizes to fit
    pw=d.textlength(pub[0],font=pub[1](pub[2]*K)); pub_x=L-int(24*K)-pw
    avail=pub_x-x0-int(gap*K)*len(items)
    tot=sum(d.textlength(t,font=f(sz*K)) for t,f,sz,c in items)
    sc=min(1.0,avail/tot)
    x=x0
    for t,f,sz,c in items:
        fn=f(sz*K*sc); d.text((x,T//2),t,font=fn,fill=c,anchor='lm'); x+=d.textlength(t,font=fn)+int(gap*K)
    d.text((pub_x,T//2),pub[0],font=pub[1](pub[2]*K),fill=pub[3],anchor='lm')
B=lambda n:(lambda s:bf(n,s)); S=lambda n:(lambda s:sf(n,s))
def spine(w,h,bg,draw):
    L,T=h*K,w*K; im=Image.new('RGB',(L,T),bg); d=ImageDraw.Draw(im); draw(d,L,T)
    return im.rotate(-90,expand=True).resize((w,h),Image.LANCZOS)
def cover(w,h,bg,draw):
    im=Image.new('RGB',(w*K,h*K),bg); d=ImageDraw.Draw(im); draw(d,w*K,h*K)
    return im.resize((w,h),Image.LANCZOS)

# ---------- Man's Search for Meaning (Viktor E. Frankl), charcoal and ochre
CH=(30,31,35); OC=(206,160,82); CR=(236,229,214)
def msfm_sp(d,L,T):
    d.rectangle((0,0,int(40*K),T),fill=OC)
    flow(d,L,T,int(70*K),[("MAN'S SEARCH FOR MEANING",B('BarlowCondensed-SemiBold.ttf'),48,CR),('Viktor E. Frankl',S('LiberationSerif-Italic.ttf'),32,OC)],('BEACON',B('Barlow-SemiBold.ttf'),20,CR))
def msfm_cv(d,W,H):
    d.rectangle((int(10*K),int(10*K),W-int(10*K),H-int(10*K)),outline=OC,width=int(1.2*K))
    y=int(46*K)
    for ln in ["Man's","Search","for Meaning"]:
        d.text((W//2,y),ln,font=sf('LiberationSerif-Regular.ttf',30*K),fill=CR,anchor='ma'); y+=int(33*K)
    # a single lit window in a dark wall: the book's theme of light found in darkness
    cx,cy=W//2,int(H*0.66); r=int(20*K)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=OC,width=int(2*K)); d.ellipse((cx-5*K,cy-5*K,cx+5*K,cy+5*K),fill=OC)
    d.text((W//2,H-int(40*K)),'VIKTOR E. FRANKL',font=bf('Barlow-SemiBold.ttf',12*K),fill=OC,anchor='ma')

# ---------- Surrounded by Idiots (Thomas Erikson), cream with four colour dots
CRM=(244,241,232); INK=(30,32,36); DOTS=[(200,52,48),(232,184,44),(62,140,86),(40,96,170)]
def sbi_sp(d,L,T):
    x=int(34*K); r=int(8*K)
    for c in DOTS: d.ellipse((x-r,T//2-r,x+r,T//2+r),fill=c); x+=int(22*K)
    flow(d,L,T,int(130*K),[('SURROUNDED BY IDIOTS',B('Barlow-Bold.ttf'),44,INK),('THOMAS ERIKSON',B('Barlow-Medium.ttf'),24,(92,94,98))],("ST. MARTIN'S",B('Barlow-SemiBold.ttf'),15,INK))
def sbi_cv(d,W,H):
    y=int(42*K)
    for ln in ['Surrounded','by Idiots']:
        d.text((W//2,y),ln,font=bf('Barlow-Bold.ttf',29*K),fill=INK,anchor='ma'); y+=int(32*K)
    d.text((W//2,y+int(6*K)),'The Four Types of Human Behaviour',font=bf('Barlow-Medium.ttf',10.5*K),fill=(92,94,98),anchor='ma')
    s=int(30*K); gx=W//2-s-int(4*K); gy=int(H*0.52)
    for i,c in enumerate(DOTS):
        x=gx+(i%2)*(s+int(8*K)); yy=gy+(i//2)*(s+int(8*K)); d.ellipse((x,yy,x+s,yy+s),fill=c)
    d.text((W//2,H-int(40*K)),'THOMAS ERIKSON',font=bf('Barlow-SemiBold.ttf',13*K),fill=INK,anchor='ma')

# ---------- The Book of Five Rings (Miyamoto Musashi), ink black and vermilion
BK=(20,20,22); VM=(196,58,40); PA=(232,224,206)
def bfr_sp(d,L,T):
    r=int(22*K); cx=int(66*K); d.ellipse((cx-r,T//2-r,cx+r,T//2+r),fill=VM)
    flow(d,L,T,int(112*K),[('THE BOOK OF FIVE RINGS',S('LiberationSerif-Regular.ttf'),40,PA),('Musashi',S('LiberationSerif-Italic.ttf'),30,VM)],('SHAMBHALA',B('Barlow-SemiBold.ttf'),15,PA))
def bfr_cv(d,W,H):
    r=int(34*K); cx,cy=W//2,int(H*0.34); d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=VM)
    # five thin rings under the sun: earth, water, fire, wind, void
    for i in range(5):
        x=int(W*0.18)+i*int(W*0.16); y=int(H*0.58); rr=int(8*K)
        d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=PA,width=int(1.2*K))
    y=int(H*0.66)
    for ln in ['The Book of','Five Rings']:
        d.text((W//2,y),ln,font=sf('LiberationSerif-Regular.ttf',24*K),fill=PA,anchor='ma'); y+=int(27*K)
    d.text((W//2,H-int(32*K)),'MIYAMOTO MUSASHI',font=bf('Barlow-SemiBold.ttf',11*K),fill=VM,anchor='ma')

def put(img,box,new):
    x0,y0,x1,y1=box; img.paste(new,(x0,y0))
def build(path,spine_jobs,cover_jobs,tag):
    shutil.copy('v21bak/'+path.split('/')[-1],path)
    j,b=glb.load(path)
    spi=Image.open(io.BytesIO(glb.image_bytes(j,b,3))).convert('RGB')
    cov=Image.open(io.BytesIO(glb.image_bytes(j,b,5))).convert('RGB')
    for (x0,y0,x1,y1),bg,fn in spine_jobs: spi.paste(spine(x1-x0,y1-y0,bg,fn),(x0,y0))
    for (x0,y0,x1,y1),bg,fn in cover_jobs: cov.paste(cover(x1-x0,y1-y0,bg,fn),(x0,y0))
    spi.save(f'{tag}_spines_v22.png'); cov.save(f'{tag}_covers_v22.png')
    for i,im in ((3,spi),(5,cov)):
        bio=io.BytesIO(); im.save(bio,'JPEG',quality=90); glb.replace_image(j,b,i,bio.getvalue(),'image/jpeg')
    b=glb.compact(j,b); glb.save(path,j,b)
M='/home/user/work/live/models/'
build(M+'w2_wall_shelf_a_books.glb.txt',
      [((368,0,492,857),CH,msfm_sp),((615,0,732,836),CRM,sbi_sp)],
      [((664,0,866,320),CH,msfm_cv),((207,318,415,626),CRM,sbi_cv)],'shelf_a')
build(M+'w2_wall_shelf_b_books.glb.txt',
      [((612,0,735,774),BK,bfr_sp)],
      [((381,374,566,652),BK,bfr_cv)],'shelf_b')
print('ok')
