import sys,io,json,numpy as np
sys.path.insert(0,'/home/user/work/tools'); import glb
from PIL import Image
j,b=glb.load('cal_v19.glb.txt')
src=Image.open(io.BytesIO(glb.image_bytes(j,b,0))).convert('RGB')
atlas=src.copy()
up=atlas.crop((0,0,1000,830)).transpose(Image.TRANSVERSE)
a=np.asarray(up).astype(np.float32)
paper=np.array([232,226,210],np.float32)
sat=a.max(-1)-a.min(-1); v=a.mean(-1); pv=paper.mean()
H=a.shape[0]
yy=np.arange(H)[:,None]*np.ones((1,a.shape[1]))
# year + weekday labels: deepen grey ink to ~65%
m=(yy>=450)&(yy<=558)&(sat<30)&(v<pv-6)
k=2.1
a[m]=paper-(paper-a[m])*k
# digits in the grid: neutral #222
g=(yy>=575)&(sat<35)&(v<pv-6)
t=np.clip((pv-v)/(pv-30),0,1)[...,None]
a=np.where(g[...,None], paper*(1-t)+np.array([34,34,34],np.float32)*t, a)
up2=Image.fromarray(a.clip(0,255).astype(np.uint8))
up2.save('upright_v20.png')
atlas.paste(up2.transpose(Image.TRANSVERSE),(0,0))
bio=io.BytesIO(); atlas.save(bio,'WEBP',quality=88)
glb.replace_image(j,b,0,bio.getvalue(),'image/webp')
for mat in j['materials']:
    if 'normalTexture' in mat: mat['normalTexture']['scale']=0.5; print('normal halved on',mat.get('name'))
b=glb.compact(j,b); glb.save('/home/user/work/live/models/wall_calendar.glb.txt',j,b)
print(json.dumps(j['images']))
