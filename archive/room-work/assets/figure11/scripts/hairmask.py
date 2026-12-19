import sys; sys.path.insert(0,'.'); from glbio import *
R=2048
g=GLB(sys.argv[1]); pr=g.mesh_prim('1'); a=pr['attributes']
P=g.acc(a['POSITION']); N=g.acc(a['NORMAL']); UV=g.acc(a['TEXCOORD_0']); I=g.acc(pr['indices'])
M,mask=raster(UV,[P,N],I,R)
np.savez_compressed('/home/agent/work/f10/headmaps.npz',M=M,mask=mask)
alb=np.asarray(g.image(3).resize((R,R),Image.BICUBIC)).astype(np.float32)/255
lum=alb@[0.3,0.59,0.11]
y=M[...,1]; z=M[...,2]
hair=mask&(blur(lum,2)<0.16)&(y>1.2)&~((z>0.15)&(y<1.383))
print(mask.mean(),hair.mean())
v=np.zeros((R,R,3)); v[...,0]=hair; v[...,1]=mask*0.4; v[...,2]=lum
Image.fromarray((v*255).astype(np.uint8)).resize((800,800)).save('/home/agent/work/f10/hairmask.png')
