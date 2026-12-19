import json,sys
sys.path.insert(0,'/home/agent/fig12')
from PIL import Image,ImageDraw
from common import project
P=json.load(open(sys.argv[1]))
out=[]
for fn,c,s,v in [('o_front_1.8.png',(0,0,0.86),1.8,'front'),('o_side_1.8.png',(0,0,0.86),1.8,'side'),('o_front_0.35.png',(0.42,0,0.95),0.35,'front'),('o_top_0.35.png',(0.42,0,0.95),0.35,'top')]:
    im=Image.open(fn).convert('RGB');d=ImageDraw.Draw(im)
    for k,p in P.items():
        x,y=project(p,c,s,v,(900,900))
        col=(255,0,0) if 'Left' in k else (0,120,255) if 'Right' in k else (0,200,0)
        d.ellipse([x-4,y-4,x+4,y+4],fill=col)
        if s<1 and 'Left' in k: d.text((x+5,y-5),k.replace('LeftHand','').replace('Left',''),fill=(0,0,0))
    out.append(im)
W=Image.new('RGB',(1800,1800));[W.paste(im,((i%2)*900,(i//2)*900)) for i,im in enumerate(out)];W.save(sys.argv[2],quality=85)
