# Marquee (STANFORD CODE IN PLACE 2026) + pennant tag textures. Run: python3 texgen3.py
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); D=H+"/tex"
PS=H+"/fonts/PressStart2P-Regular.ttf"
W,Hh=1024,366                      # panel 0.140 x 0.050 m
im=Image.new("RGB",(W,Hh),(120,16,22)); d=ImageDraw.Draw(im)
# backlit translucent plastic: brighter centre, darker edges, faint vertical tube banding
yy,xx=np.mgrid[0:Hh,0:W]; g=1.0-0.38*(((xx-W/2)/(W/2))**2*0.7+((yy-Hh/2)/(Hh/2))**2*0.5)
g=g*(1+0.04*np.sin(xx/9.0))
base=np.dstack([150*g,24*g,30*g]); im=Image.fromarray(np.clip(base,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
# pixel border (yellow, with dashed inner bulbs)
d.rectangle((6,6,W-7,Hh-7),outline=(236,196,70),width=10)
for x in range(40,W-30,64):
    for y in (28,Hh-28): d.rectangle((x,y-6,x+14,y+6),fill=(255,226,120))
f=ImageFont.truetype(PS,70)
for txt,y in (("STANFORD CODE",84),("IN PLACE 2026",190)):
    w=d.textlength(txt,font=f); x=(W-w)/2
    d.text((x+6,y+6),txt,font=f,fill=(60,6,10))            # hard pixel shadow
    d.text((x,y),txt,font=f,fill=(250,238,205))             # cream, not pure white
# scanline dimming + slight bloom-free bleed
a=np.asarray(im).astype(np.float32); a[::6]*=0.9
Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(D+"/arcade_marquee2.png")
# pennant tag 160x240 (0.022 x 0.033 m), kraft paper, handwritten word
import random; random.seed(5)
t=Image.new("RGB",(160,240),(196,170,128)); n=np.random.default_rng(4).normal(0,5,(240,160,1))
t=Image.fromarray(np.clip(np.asarray(t)+n,0,255).astype(np.uint8)); d=ImageDraw.Draw(t)
d.ellipse((66,10,94,38),fill=(120,100,70)); d.ellipse((72,16,88,32),fill=(60,50,40))  # punched hole + shadow
cf=ImageFont.truetype("/home/oz/project-oz/objects/desk_props/fonts/Caveat.ttf",58)
d.text((80,150),"soon",font=cf,fill=(48,42,60),anchor="mm")
t.save(D+"/pennant_tag.png")
print("ok")
