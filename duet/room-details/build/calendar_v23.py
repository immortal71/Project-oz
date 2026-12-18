import sys,io,calendar
sys.path.insert(0,'/home/user/work/tools'); import glb
from PIL import Image, ImageDraw, ImageFont
F='/home/user/work/fonts/'
j,b=glb.load('/home/user/work/local_pre_sync/wall_calendar.glb.txt')
atlas=Image.open(io.BytesIO(glb.image_bytes(j,b,0))).convert('RGB')
W,H=830,1000
S=3  # draw at 3x then downsample for crisp type
pg=Image.new('RGB',(W*S,H*S),(246,244,239)); d=ImageDraw.Draw(pg)
f=lambda n,s: ImageFont.truetype(F+n,int(s*S))
ink=(28,30,34); mute=(150,150,146); accent=(196,72,52)
# header: big month number and name
d.text((70*S,58*S),'12',font=f('Barlow-Bold.ttf',230),fill=ink)
d.text((390*S,110*S),'December',font=f('Barlow-SemiBold.ttf',78),fill=ink)
d.text((392*S,205*S),'2026',font=f('Barlow-Regular.ttf',58),fill=mute)
d.rectangle((70*S,330*S,760*S,333*S),fill=ink)
days=['M','T','W','T','F','S','S']
cw=(760-70)/7; x0=70; y0=375
for i,t in enumerate(days):
  col=accent if i==6 else mute
  tw=d.textlength(t,font=f('Barlow-SemiBold.ttf',34))
  d.text(((x0+cw*i+cw/2)*S-tw/2,y0*S),t,font=f('Barlow-SemiBold.ttf',34),fill=col)
cal=calendar.Calendar(0).monthdayscalendar(2026,12)
rh=(940-450)/len(cal)
for r,week in enumerate(cal):
  for c,day in enumerate(week):
    if not day: continue
    cx=(x0+cw*c+cw/2)*S; cy=(450+rh*r+rh/2-6)*S
    fn=f('Barlow-Medium.ttf',46); s=str(day); tw=d.textlength(s,font=fn)
    col=accent if c==6 else ink
    if day==16:
      rr=40*S; d.ellipse((cx-rr,cy-rr+4*S,cx+rr,cy+rr+4*S),fill=ink); col=(246,244,239)
    d.text((cx-tw/2,cy-30*S),s,font=fn,fill=col)
# hairlines between weeks
for r in range(1,len(cal)):
  y=int((450+rh*r)*S); d.rectangle((70*S,y,760*S,y+1*S),fill=(222,219,212))
up=pg.resize((W,H),Image.LANCZOS)
up.save('/tmp/cal23_page.png')
# old page area was a 1000x830 crop, transposed (TRANSVERSE) to upright 830x1000
atlas.paste(up.transpose(Image.TRANSVERSE),(0,0))
bio=io.BytesIO(); atlas.save(bio,'WEBP',quality=90)
glb.replace_image(j,b,0,bio.getvalue(),'image/webp')
b=glb.compact(j,b); glb.save('/home/user/work/cal23/wall_calendar.glb.txt',j,b)
print('ok', atlas.size)
