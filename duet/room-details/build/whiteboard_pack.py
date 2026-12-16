import sys, io, numpy as np
sys.path.insert(0,'/home/user/work/tools')
import glb
from PIL import Image, ImageFilter
j,b=glb.load('/home/user/work/live/models/whiteboard.glb.txt')
board=Image.open('board_v20.png').convert('RGB')
old=Image.open('/home/user/work/live/tex_x/whiteboard_1.webp').convert('RGB')
a=np.asarray(board.resize((1024,768),Image.LANCZOS)).astype(np.float32)
# ink = darker than the local board tone
bg=np.asarray(board.resize((1024,768),Image.LANCZOS).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(8))).astype(np.float32)
dark=np.clip(((bg-a).max(-1)-18)/50,0,1)
o=np.asarray(old).astype(np.float32)
rough=o[...,1]*0.85+ dark*(150-o[...,1]*0.85)   # board ~0.18, ink ~0.59 (matte)
mr=np.stack([np.full_like(rough,255),rough,np.full_like(rough,255)],-1)
buf=io.BytesIO(); Image.fromarray(mr.clip(0,255).astype(np.uint8)).save(buf,'WEBP',quality=90); 
Image.fromarray(mr.clip(0,255).astype(np.uint8)).save('rough_v20.png')
jb=io.BytesIO(); board.save(jb,'JPEG',quality=90,optimize=True)
glb.replace_image(j,b,0,jb.getvalue(),'image/jpeg')
glb.replace_image(j,b,1,buf.getvalue(),'image/webp')
m=[x for x in j['materials'] if x['name']=='M_whiteboard_surface'][0]
m['extensions']['KHR_materials_clearcoat']['clearcoatFactor']=0.45
m['extensions']['KHR_materials_clearcoat']['clearcoatRoughnessFactor']=0.06
b=glb.compact(j,b)
glb.save('/home/user/work/live/models/whiteboard.glb.txt',j,b)
print('jpeg',len(jb.getvalue()),'webp',len(buf.getvalue()),'rough mean',rough.mean()/255)
