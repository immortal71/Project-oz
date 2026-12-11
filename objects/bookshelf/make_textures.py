# Generates spine atlas (2048^2), wood (1K) and paper (512) textures with PIL. Deterministic.
import random, math, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np
OUT="/home/oz/project-oz/objects/bookshelf/"
R=random.Random(7)
F="/usr/share/fonts/truetype/google-fonts/ofl/"
SER=[F+"crimsontext/CrimsonText-SemiBold.ttf",F+"cardo/Cardo-Bold.ttf",F+"crimsontext/CrimsonText-Regular.ttf"]
SANS=[F+"opensans/OpenSans[wdth,wght].ttf",F+"sourcesans3/SourceSans3-Italic[wght].ttf"]
TITLES=[("MEDITATIONS","Marcus Aurelius"),("THE REPUBLIC","Plato"),("GRAY'S ANATOMY","Henry Gray"),
("GOODMAN & GILMAN'S","Pharmacological Basis of Therapeutics"),("THE EMPEROR OF ALL MALADIES","Siddhartha Mukherjee"),
("THUS SPOKE ZARATHUSTRA","Friedrich Nietzsche"),("BEYOND GOOD AND EVIL","Nietzsche"),("NICOMACHEAN ETHICS","Aristotle"),
("CRITIQUE OF PURE REASON","Immanuel Kant"),("MEDITATIONS ON FIRST PHILOSOPHY","Descartes"),("LETTERS FROM A STOIC","Seneca"),
("ENCHIRIDION","Epictetus"),("THE GENE","Siddhartha Mukherjee"),("BEING MORTAL","Atul Gawande"),
("ROBBINS BASIC PATHOLOGY","Kumar, Abbas, Aster"),("HARRISON'S PRINCIPLES OF INTERNAL MEDICINE","Vol. 1"),
("KATZUNG BASIC & CLINICAL PHARMACOLOGY","Katzung"),("GUYTON AND HALL PHYSIOLOGY","Hall"),
("MOLECULAR BIOLOGY OF THE CELL","Alberts et al."),("THE BIRTH OF THE CLINIC","Michel Foucault"),
("ON THE ORIGIN OF SPECIES","Charles Darwin"),("THE SELFISH GENE","Richard Dawkins"),("SAPIENS","Yuval Noah Harari"),
("THE MYTH OF SISYPHUS","Albert Camus"),("THE STRANGER","Albert Camus"),("CRIME AND PUNISHMENT","Dostoevsky"),
("THE BROTHERS KARAMAZOV","Dostoevsky"),("TAO TE CHING","Lao Tzu"),("THE BHAGAVAD GITA","Vyasa"),
("LEVIATHAN","Thomas Hobbes"),("AN ESSAY CONCERNING HUMAN UNDERSTANDING","John Locke"),("ETHICS","Spinoza"),
("THE WILL TO POWER","Nietzsche"),("PHENOMENOLOGY OF SPIRIT","Hegel"),("BEING AND TIME","Martin Heidegger"),
("FEAR AND TREMBLING","Kierkegaard"),("THE PRINCE","Machiavelli"),("WALDEN","Henry David Thoreau"),
("THE IMMORTAL LIFE OF HENRIETTA LACKS","Rebecca Skloot"),("WHEN BREATH BECOMES AIR","Paul Kalanithi"),
("THE MAN WHO MISTOOK HIS WIFE FOR A HAT","Oliver Sacks"),("THE STRUCTURE OF SCIENTIFIC REVOLUTIONS","Thomas Kuhn"),
("GÖDEL, ESCHER, BACH","Douglas Hofstadter"),("THE CODE BREAKER","Walter Isaacson"),("RANG & DALE'S PHARMACOLOGY","Rang, Dale"),
("THE HALLMARKS OF CANCER","Hanahan & Weinberg"),("THE BIOLOGY OF CANCER","Robert A. Weinberg"),("ZEN AND THE ART OF MOTORCYCLE MAINTENANCE","Pirsig"),
("SYMPOSIUM","Plato"),("APOLOGY · CRITO · PHAEDO","Plato"),("A TREATISE OF HUMAN NATURE","David Hume"),("UTILITARIANISM","J. S. Mill"),
("ON LIBERTY","J. S. Mill"),("THE CONSOLATION OF PHILOSOPHY","Boethius"),("CONFESSIONS","Augustine"),("PENSÉES","Blaise Pascal")]
COLS=[(122,32,30),(40,62,48),(28,40,70),(150,110,50),(92,48,36),(60,70,82),(176,150,110),(110,30,45),(52,80,70),(160,70,40),
(200,182,150),(70,40,60),(35,52,40),(140,130,100),(180,160,120),(95,95,70),(30,58,90),(150,40,35),(210,195,165),(60,40,30)]
SW,SH,SPH=64,512,440
atlas=Image.new("RGB",(2048,2048))
meta=[]
def noise_img(w,h,amp,seed):
    rs=np.random.RandomState(seed); a=rs.normal(0,1,(h//8+2,w//8+2))
    im=Image.fromarray(np.uint8(np.clip(128+a*40,0,255))).resize((w,h),Image.BICUBIC)
    n=np.asarray(im,dtype=np.float32)/255-0.5
    n+=rs.normal(0,0.08,(h,w)); return n*amp
for i in range(128):
    col,row=i%32,i//32
    base=COLS[R.randrange(len(COLS))]
    kind=R.choices(["text","plain","partial"],[0.5,0.25,0.25])[0]
    paper=R.random()<0.3
    if i>=126: kind="own"; base=(150,120,82) if i==126 else (88,96,78); paper=False
    aspect=R.uniform(0.09,0.2)  # w/h used to keep glyph proportions
    L=SPH; Wd=max(24,int(L*aspect))
    h=Image.new("RGB",(L,Wd),base); d=ImageDraw.Draw(h)
    gold=(196,160,92) if not paper else (235,225,200)
    ttl,aut=TITLES[i%len(TITLES)]
    if kind!="own":
        if not paper and R.random()<0.6:
            for x in (int(L*0.06),int(L*0.94)):
                d.line([(x,2),(x,Wd-2)],fill=gold,width=2); d.line([(x+5,2),(x+5,Wd-2)],fill=gold,width=1)
        if paper and R.random()<0.7:
            band=COLS[R.randrange(len(COLS))]; d.rectangle([0,0,int(L*0.18),Wd],fill=band)
        if kind in("text","partial"):
            fs=max(9,int(Wd*R.uniform(0.32,0.45)))
            fn=ImageFont.truetype(R.choice(SER if not paper else SANS+SER),fs)
            t=ttl if kind=="text" else max(ttl.split(),key=len)
            maxw=L*0.5
            while d.textlength(t,font=fn)>maxw and fs>8:
                fs-=1; fn=ImageFont.truetype(fn.path,fs)
            tc=gold if sum(base)<330 else (40,30,25)
            d.text((L*0.2,Wd/2),t,font=fn,fill=tc,anchor="lm")
            if kind=="text":
                fa=ImageFont.truetype(SER[2],max(8,int(fs*0.75)))
                a=aut.split()[-1].upper() if len(aut)>14 else aut
                while d.textlength(a,font=fa)>L*0.17 and fa.size>7: fa=ImageFont.truetype(SER[2],fa.size-1)
                d.text((L*0.9,Wd/2),a,font=fa,fill=tc,anchor="rm")
    arr=np.asarray(h,dtype=np.float32)
    n=noise_img(L,Wd,0.18 if not paper else 0.1,i)
    arr*=(1+n[...,None])
    # worn edges/fade toward top (sun) + rubbed ends
    yy=np.linspace(-1,1,Wd)[:,None]; xx=np.linspace(0,1,L)[None,:]
    wear=np.clip((np.abs(yy)-0.8)*3,0,1)*0.35+np.clip(0.05-xx,0,1)*6+np.clip(xx-0.95,0,1)*6
    arr=arr*(1-wear[...,None]*0.5)+np.array([200,185,160])*wear[...,None]*0.5
    arr*=(0.88+0.12*xx)[...,None]  # top faded
    if paper:
        for _ in range(R.randint(2,6)):
            y=R.randint(2,Wd-3); x0=R.randint(0,L//3); x1=R.randint(L//2,L)
            arr[y,x0:x1]=arr[y,x0:x1]*0.5+np.array([225,215,195])*0.5
    if kind=="own":  # handmade: kraft/linen weave, blank, stitched hint at ends
        rs=np.random.RandomState(i); weave=(np.sin(np.arange(L)[None,:]*2.2)+np.sin(np.arange(Wd)[:,None]*2.2))*4
        arr+=weave[...,None]+rs.normal(0,6,(Wd,L,1))
    lum=arr.mean(-1,keepdims=True); arr=(lum+(arr-lum)*1.35)*0.68
    img=Image.fromarray(np.uint8(np.clip(arr,8,235))).rotate(-90,expand=True).resize((SW,SPH),Image.LANCZOS)
    img=img.filter(ImageFilter.GaussianBlur(0.35))
    # cover swatch
    cov=Image.new("RGB",(SW,SH-SPH),tuple(int(c*0.92) for c in base))
    ca=0.68*np.asarray(cov,dtype=np.float32)*(1+noise_img(SW,SH-SPH,0.15,i+999)[...,None])
    cov=Image.fromarray(np.uint8(np.clip(ca,8,235)))
    atlas.paste(img,(col*SW,row*SH)); atlas.paste(cov,(col*SW,row*SH+SPH))
    meta.append(dict(paper=paper,kind=kind,title=ttl if kind!="plain" else ""))
atlas.save(OUT+"tex_spine_atlas.png"); atlas.save(OUT+"tex_spine_atlas.jpg",quality=88)
json.dump(meta,open(OUT+"atlas_meta.json","w"))
# wood 1K: grain along v
rs=np.random.RandomState(3); W=1024
x=np.arange(W)[None,:]; y=np.arange(W)[:,None]
warp=noise_img(W,W,1,5)*60
g=np.sin((x+warp+ y*0.02)*0.09 + noise_img(W,W,1,6)*3)*0.5+0.5
fine=noise_img(W,W,1,8)
streak=np.repeat(rs.normal(0,1,(1,W)),W,0); streak=np.asarray(Image.fromarray(np.uint8(np.clip(128+streak*30,0,255))).filter(ImageFilter.GaussianBlur(1.5)),dtype=np.float32)/255-0.5
t=np.clip(0.55+0.25*g+0.3*fine+0.4*streak,0,1)
c0=np.array([40,25,16]);c1=np.array([92,60,40])
wood=c0+(c1-c0)*t[...,None]
Image.fromarray(np.uint8(wood)).save(OUT+"tex_wood_col.jpg",quality=90)
rough=np.clip(0.5+0.18*(1-t)+0.1*fine,0.3,0.85)
Image.fromarray(np.uint8(rough*255)).save(OUT+"tex_wood_rough.jpg",quality=90)
# paper edges: fine lines
P=512; pl=np.clip(0.85+rs.normal(0,0.04,(1,P))+noise_img(P,P,0.08,11),0,1)
pc=np.array([190,176,145])*pl[...,None]
Image.fromarray(np.uint8(np.clip(pc,0,235))).save(OUT+"tex_paper.jpg",quality=90)
print("ok")
