import sys,io,math,random
sys.path.insert(0,'/home/user/work/tools'); import glb
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F='/home/user/work/fonts/'
def font(n,s): return ImageFont.truetype(F+n,s)
def wrap_center(d,lines,cx,y,fnt,fill,lh):
    for ln in lines:
        d.text((cx,y),ln,font=fnt,fill=fill,anchor='ma'); y+=lh
    return y
K=3
# --- ISL with Python cover, cell 232x318
def isl(w,h):
    im=Image.new('RGB',(w*K,h*K),(232,236,233)); d=ImageDraw.Draw(im)
    teal=(18,92,104); d.rectangle((0,0,w*K,int(h*K*0.52)),fill=teal)
    y=wrap_center(d,['An Introduction','to Statistical','Learning'],w*K//2,int(22*K),font('Barlow-Bold.ttf',int(25*K)),(250,250,246),int(27*K))
    d.text((w*K//2,y+6*K),'with Applications in Python',font=font('Barlow-Medium.ttf',int(12.5*K)),fill=(205,228,226),anchor='ma')
    # scatter + fitted curve motif
    random.seed(3); x0,x1,yb,yt=int(26*K),int((w-26)*K),int(h*K*0.86),int(h*K*0.58)
    f=lambda t: 0.5+0.38*math.sin(t*3.1-0.6)*math.exp(-0.4*t)
    for i in range(46):
        t=random.random(); v=f(t)+random.gauss(0,0.07)
        px=x0+t*(x1-x0); py=yb-v*(yb-yt); r=2.6*K
        d.ellipse((px-r,py-r,px+r,py+r),fill=(214,120,62))
    pts=[(x0+t/100*(x1-x0), yb-f(t/100)*(yb-yt)) for t in range(101)]
    d.line(pts,fill=teal,width=int(2.4*K),joint='curve')
    d.text((w*K//2,int(h*K*0.885)),'JAMES · WITTEN · HASTIE · TIBSHIRANI · TAYLOR',font=font('Barlow-SemiBold.ttf',int(8.2*K)),fill=(40,48,52),anchor='ma')
    d.text((w*K//2,int(h*K*0.935)),'Springer',font=font('Barlow-Medium.ttf',int(10*K)),fill=(90,96,98),anchor='ma')
    return im.resize((w,h),Image.LANCZOS)
# --- Hands-On ML cover, cell 207x310
def homl_cover(w,h):
    im=Image.new('RGB',(w*K,h*K),(246,244,239)); d=ImageDraw.Draw(im)
    red=(176,36,38); d.rectangle((0,0,w*K,int(14*K)),fill=red)
    d.text((int(12*K),int(22*K)),"O'REILLY",font=font('Barlow-Bold.ttf',int(11*K)),fill=red)
    d.text((w*K-int(12*K),int(23*K)),'3rd Edition',font=font('Barlow-Medium.ttf',int(9*K)),fill=(90,90,90),anchor='ra')
    y=wrap_center(d,['Hands-On','Machine Learning'],w*K//2,int(58*K),font('Barlow-Bold.ttf',int(22*K)),(28,30,34),int(25*K))
    wrap_center(d,['with Scikit-Learn, Keras','& TensorFlow'],w*K//2,y+4*K,font('Barlow-Medium.ttf',int(11.5*K)),(70,72,76),int(14*K))
    # simple layered-network motif
    cx=w*K//2; layers=[3,5,5,2]; ys0=int(h*K*0.55); ys1=int(h*K*0.84)
    cols=[cx+(i-1.5)*int(40*K) for i in range(4)]; nodes=[]
    for li,n in enumerate(layers):
        nodes.append([(cols[li], ys0+(j+0.5)*(ys1-ys0)/n) for j in range(n)])
    for a,b in zip(nodes,nodes[1:]):
        for p in a:
            for q in b: d.line([p,q],fill=(196,196,192),width=int(1*K))
    for li,layer in enumerate(nodes):
        for (px,py) in layer:
            r=5*K; d.ellipse((px-r,py-r,px+r,py+r),fill=red if li in (0,3) else (40,44,50))
    d.text((w*K//2,int(h*K*0.9)),'Aurélien Géron',font=font('Barlow-SemiBold.ttf',int(12*K)),fill=(28,30,34),anchor='ma')
    return im.resize((w,h),Image.LANCZOS)
# --- Hands-On ML spine, 123x835 (text reads top to bottom)
def homl_spine(w,h):
    L,T=h*K,w*K  # draw landscape then rotate
    im=Image.new('RGB',(L,T),(246,244,239)); d=ImageDraw.Draw(im)
    red=(176,36,38)
    d.rectangle((0,0,int(26*K),T),fill=red); d.rectangle((L-int(120*K),0,L,T),fill=(246,244,239))
    d.line([(L-int(118*K),0),(L-int(118*K),T)],fill=(200,198,192),width=int(2*K))
    d.text((int(48*K),T//2),'HANDS-ON MACHINE LEARNING',font=font('BarlowCondensed-SemiBold.ttf',int(46*K)),fill=(28,30,34),anchor='lm')
    d.text((int(560*K),T//2),'Géron',font=font('Barlow-Medium.ttf',int(30*K)),fill=(70,72,76),anchor='lm')
    d.text((L-int(60*K),T//2),"O'REILLY",font=font('Barlow-Bold.ttf',int(20*K)),fill=red,anchor='mm')
    im=im.rotate(-90,expand=True)
    return im.resize((w,h),Image.LANCZOS)
src='/home/user/work/live/models/w2_wall_shelf_a_books.glb.txt'
import shutil; shutil.copy(src,'shelf_a_v19.glb.txt')
j,b=glb.load('shelf_a_v19.glb.txt')
cov=Image.open(io.BytesIO(glb.image_bytes(j,b,5))).convert('RGB')
spi=Image.open(io.BytesIO(glb.image_bytes(j,b,3))).convert('RGB')
c1=isl(232,318); cov.paste(c1,(432,0))
c2=homl_cover(207,310); cov.paste(c2,(0,317))
s1=homl_spine(123,835); spi.paste(s1,(492,0))
cov.save('covers_v20.png'); spi.save('spines_v20.png')
for i,im in ((5,cov),(3,spi)):
    bio=io.BytesIO(); im.save(bio,'JPEG',quality=90); glb.replace_image(j,b,i,bio.getvalue(),'image/jpeg')
b=glb.compact(j,b); glb.save(src,j,b)
prev=Image.new('RGB',(620,840),'white'); prev.paste(c1,(0,0)); prev.paste(c2,(0,330)); prev.paste(s1,(260,0)); prev.save('prev.png')
