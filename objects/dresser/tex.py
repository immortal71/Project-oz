from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math
random.seed(3)
def wood(fn, base, dark, w=1024,h=1024):
    im=Image.new("RGB",(w,h),base); d=ImageDraw.Draw(im)
    for i in range(400):
        y=random.uniform(0,h); amp=random.uniform(2,10); f=random.uniform(0.003,0.01); ph=random.uniform(0,6)
        c=tuple(int(base[k]+(dark[k]-base[k])*random.uniform(0.2,1)) for k in range(3))
        pts=[(x,y+amp*math.sin(x*f+ph)) for x in range(0,w+8,8)]
        d.line(pts,fill=c,width=random.choice([1,1,2,3]))
    im=im.filter(ImageFilter.GaussianBlur(1.2)); im.save(fn)
wood("wood_dark.png",(85,46,24),(45,22,10))
wood("wood_light.png",(175,135,90),(130,92,55))
im=Image.new("RGB",(800,600),(236,233,226)); d=ImageDraw.Draw(im)
B="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
d.rectangle([0,0,800,110],fill=(200,30,35))
d.text((400,55),"KATHMANDU 5K",font=ImageFont.truetype(B,64),fill=(245,240,235),anchor="mm")
d.text((400,320),"1042",font=ImageFont.truetype(B,260),fill=(25,25,28),anchor="mm")
d.text((400,520),"5K FUN RUN  2026",font=ImageFont.truetype(B,44),fill=(200,30,35),anchor="mm")
for x,y in [(30,30),(770,30),(30,570),(770,570)]: d.ellipse([x-10,y-10,x+10,y+10],outline=(150,150,150),width=3)
im.save("bib.png")
