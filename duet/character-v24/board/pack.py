import sys, io, numpy as np
sys.path.insert(0, sys.argv[1])
import glb
from PIL import Image, ImageFilter
from scipy.ndimage import grey_opening
src, board_png, out = sys.argv[2], sys.argv[3], sys.argv[4]
j,b=glb.load(src)
for i,im in enumerate(j['images']): print(i, im.get('name'), im.get('mimeType'))
board=Image.open(board_png).convert('RGB')
old=Image.open(io.BytesIO(glb.image_bytes(j,b,1))).convert('RGB')
W,H=old.size
g=np.asarray(old).astype(np.float32)[...,1]
base=grey_opening(g,size=(15,15))
from scipy.ndimage import gaussian_filter
base=gaussian_filter(base,3)
bs=board.resize((W,H),Image.LANCZOS)
a=np.asarray(bs).astype(np.float32)
bg=np.asarray(bs.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(8))).astype(np.float32)
dark=np.clip(((bg-a).max(-1)-18)/50,0,1)
rough=base+dark*(150-base)
o=np.asarray(old).astype(np.float32)
mr=o.copy(); mr[...,1]=rough
im=Image.fromarray(mr.clip(0,255).astype(np.uint8)); im.save('rough_new.png')
buf=io.BytesIO(); im.save(buf,'WEBP',quality=90)
jb=io.BytesIO(); board.save(jb,'JPEG',quality=90,optimize=True)
glb.replace_image(j,b,0,jb.getvalue(),'image/jpeg')
glb.replace_image(j,b,1,buf.getvalue(),'image/webp')
b=glb.compact(j,b)
glb.save(out,j,b)
print('size',W,H,'base mean',base.mean(),'old mean',g.mean(),'new',rough.mean())
