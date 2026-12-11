# generates brass basecolor + ORM textures (1K) with PIL
import random
from PIL import Image, ImageFilter, ImageChops
random.seed(7)
S=1024
def noise(scale, seed):
    random.seed(seed)
    small=Image.new("L",(S//scale,S//scale))
    small.putdata([random.randint(0,255) for _ in range(small.width*small.height)])
    return small.resize((S,S),Image.BICUBIC).filter(ImageFilter.GaussianBlur(scale/3))
n1=noise(64,1); n2=noise(16,2); n3=noise(4,3)
mix=Image.blend(Image.blend(n1,n2,0.35),n3,0.15)
# brushed streaks: stretch noise horizontally
br=Image.new("L",(S,8)); random.seed(9); br.putdata([random.randint(0,255) for _ in range(S*8)])
br=br.resize((S,S),Image.BILINEAR).filter(ImageFilter.GaussianBlur(1))
px=mix.load(); bp=br.load()
base=Image.new("RGB",(S,S)); orm=Image.new("RGB",(S,S))
b=base.load(); o=orm.load()
for y in range(S):
    for x in range(S):
        m=px[x,y]/255.0; s=bp[x,y]/255.0
        pat=max(0.0,min(1.0,(m-0.6)*1.6))          # patina blotches
        r=0.74*(1-pat)+0.50*pat; g=0.57*(1-pat)+0.46*pat; bl=0.33*(1-pat)+0.30*pat
        k=0.92+0.08*s
        b[x,y]=(int(255*r*k),int(255*g*k),int(255*bl*k))
        rough=0.25+0.12*m+0.06*s+0.08*pat
        o[x,y]=(255,int(255*min(rough,0.5)),255)
base.save("T_lamp_brass_base.png"); orm.save("T_lamp_brass_orm.png")
