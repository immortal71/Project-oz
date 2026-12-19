# assemble figure11.glb from figure10.glb: new head textures (hair11.py), slimmer back of neck, head pitched up a little
import sys,math; sys.path.insert(0,'.'); from glbio import *
src,T,out=sys.argv[1],sys.argv[2],sys.argv[3]
SHRINK_Z=float(sys.argv[4]) if len(sys.argv)>4 else 0.15; SHRINK_X=0.08; PITCH=math.radians(float(sys.argv[5]) if len(sys.argv)>5 else 9)
g=GLB(src); j=g.j
def replace_image(i,path,mime):
    data=open(path,'rb').read()
    while len(g.bin)%4: g.bin.append(0)
    g.j['bufferViews'].append({'buffer':0,'byteOffset':len(g.bin),'byteLength':len(data)}); g.bin+=data
    g.j['images'][i]['bufferView']=len(g.j['bufferViews'])-1; g.j['images'][i]['mimeType']=mime
idx={im.get('name'):i for i,im in enumerate(j['images'])}
replace_image(idx['head_albedo_f10'],T+'head_albedo.jpg','image/jpeg'); j['images'][idx['head_albedo_f10']]['name']='head_albedo_f11'
replace_image(2,T+'head_normal.jpg','image/jpeg')
replace_image(idx['head_rough_f10'],T+'head_mr.jpg','image/jpeg')
replace_image(idx['hair_aniso_f10'],T+'head_aniso.png','image/png')
# --- neck: pull the back of the neck in (bind space, AvatarHead mesh), weights untouched
def write_acc(ai,arr):
    a=j['accessors'][ai]; bv=j['bufferViews'][a['bufferView']]; o=bv.get('byteOffset',0)+a.get('byteOffset',0)
    assert bv.get('byteStride',12)==12
    b=arr.astype(np.float32).tobytes(); g.bin[o:o+len(b)]=b
    a['min']=arr.min(0).tolist(); a['max']=arr.max(0).tolist()
pr=j['meshes'][2]['primitives'][0]; P=g.acc(pr['attributes']['POSITION']).copy()
x,y,z=P[:,0],P[:,1],P[:,2]; XC,ZC=-0.038,0.10
def ss(a,b,v): t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
wy=1-ss(1.250,1.300,y)                       # full on the neck, fades out over the occiput
wb=ss(0.0,1.0,(ZC+0.02-z)/0.05)               # back half only (throat/chin untouched)
nz=np.where(z<ZC, ZC+(z-ZC)*(1-SHRINK_Z*wy*wb), z)
wx=(1-ss(1.235,1.255,y))*(np.abs(x-XC)<0.075)*wb
nx=XC+(x-XC)*(1-SHRINK_X*wx)
NP=np.stack([nx,y,nz],1); print('moved verts',(np.abs(NP-P).max(1)>1e-5).sum(),'max shift',np.abs(NP-P).max())
write_acc(pr['attributes']['POSITION'],NP)
# --- head pitch: rotate every head key about the head's own X axis (chin up)
def qmul(a,b):
    x1,y1,z1,w1=a.T; x2,y2,z2,w2=b.T
    return np.stack([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2],1)
hn=[i for i,n in enumerate(j['nodes']) if n.get('name')=='head'][0]
an=j['animations'][0]
d=np.array([[-math.sin(PITCH/2),0,0,math.cos(PITCH/2)]],np.float32)
for c in an['channels']:
    if c['target']['node']==hn and c['target']['path']=='rotation':
        oi=an['samplers'][c['sampler']]['output']; q=g.acc(oi); q2=qmul(q,np.repeat(d,len(q),0)); q2/=np.linalg.norm(q2,axis=1,keepdims=True)
        a=j['accessors'][oi]; bv=j['bufferViews'][a['bufferView']]; o=bv.get('byteOffset',0)+a.get('byteOffset',0)
        assert a['componentType']==5126 and bv.get('byteStride',16)==16
        b=q2.astype(np.float32).tobytes(); g.bin[o:o+len(b)]=b; a.pop('min',None); a.pop('max',None)
        print('head keys',len(q),q[0].round(3),'->',q2[0].round(3))
q=np.array(j['nodes'][hn].get('rotation',[0,0,0,1]),np.float32)[None]; j['nodes'][hn]['rotation']=(qmul(q,d)[0]).tolist()
n=g.save(out); print(out,n/2**20,'MiB')
