import bpy, sys, numpy as np, json, struct
sys.path.insert(0,'/home/agent/work/bed2/scripts')
from common import *
OUT='/mnt/project-files/room-work/assets/bed/'
bpy.ops.wm.read_factory_settings(use_empty=True)
root,meshes=load('messy')
def s2l(c): c=np.array(c)/255.0; return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
PAL={'Sheet':(230,225,214),'Pillows':(233,228,218),'Comforter':(212,201,180),'Cover':(157,170,139)}
fab=bpy.data.materials['Nordli_Fabrics']
nt=fab.node_tree
base=[n for n in nt.nodes if n.type=='TEX_IMAGE' and n.label=='BASE COLOR'][0].image
# neutral fabric albedo: keep the weave/fold detail (luminance), drop the hue, mean linear value 0.8
base.scale(2048,2048)
a=np.array(base.pixels[:],dtype=np.float32).reshape(2048,2048,4)
lin=np.where(a[...,:3]<=0.04045,a[...,:3]/12.92,((a[...,:3]+0.055)/1.055)**2.4)
L=lin@np.array([0.2126,0.7152,0.0722],dtype=np.float32)
L=np.clip(L/L.mean()*0.8,0,1)
srgb=np.where(L<=0.0031308,L*12.92,1.055*L**(1/2.4)-0.055)
a[...,0]=a[...,1]=a[...,2]=srgb; a[...,3]=1
neutral=bpy.data.images.new('bed_fabric_albedo',2048,2048); neutral.pixels[:]=a.ravel(); neutral.file_format='PNG'; neutral.pack()
for n in nt.nodes:
    if n.type=='TEX_IMAGE':
        if n.label=='BASE COLOR': n.image=neutral
        elif n.image and n.image.size[0]>2048: n.image.scale(2048,2048)
factors={}
for o in meshes:
    if 'Fabrics' in o.data.materials[0].name:
        part=[k for k in PAL if k in o.name][0]
        m=fab.copy(); m.name='bed_'+part.lower(); o.data.materials[0]=m
        f=s2l(PAL[part])/0.8; factors[m.name]=[min(1.0,float(x)) for x in f]+[1.0]
# oak frame: procedural light-oak grain, world-scale box UVs (1 UV unit = 1 m, repeat)
N=1024; rng=np.random.default_rng(7)
def blur1d(x,s,axis):
    k=np.exp(-np.arange(-3*s,3*s+1)**2/(2*s*s)); k/=k.sum()
    return np.apply_along_axis(lambda r: np.convolve(np.concatenate([r[-3*s:],r,r[:3*s]]),k,'same')[3*s:-3*s],axis,x)
g=rng.standard_normal((N,N)).astype(np.float32)
streak=blur1d(blur1d(g,40,1),2,0)          # long along U (x), narrow across V
streak=(streak-streak.mean())/streak.std()
band=blur1d(rng.standard_normal((N,N)).astype(np.float32),12,0); band=blur1d(band,200,1); band=(band-band.mean())/band.std()
rings=np.sin(np.linspace(0,2*np.pi*14,N)[:,None]+band*1.6)
t=0.5+0.18*streak+0.12*rings
oak=np.array([0.80,0.68,0.52]); dark=np.array([0.66,0.53,0.38])
col=dark[None,None,:]+(oak-dark)[None,None,:]*np.clip(t,0,1)[...,None]
img=np.concatenate([col,np.ones((N,N,1))],-1)[::-1].astype(np.float32)
oakim=bpy.data.images.new('bed_oak_albedo',N,N); oakim.pixels[:]=img.ravel(); oakim.file_format='PNG'; oakim.pack()
oakm=bpy.data.materials.new('bed_oak'); oakm.use_nodes=True
b=oakm.node_tree.nodes['Principled BSDF']; tx=oakm.node_tree.nodes.new('ShaderNodeTexImage'); tx.image=oakim
oakm.node_tree.links.new(tx.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=0.62
for o in meshes:
    if 'Frame' in o.data.materials[0].name:
        o.data.materials[0]=oakm
        bpy.context.view_layer.objects.active=o
        for x in bpy.context.view_layer.objects: x.select_set(x==o)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.cube_project(cube_size=1.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        # glTF exports only the active UV map; remove the rest
        uvs=o.data.uv_layers; keep=uvs.active.name
        for u in [u.name for u in uvs if u.name!=keep]: uvs.remove(uvs[u])
for o in meshes: o.name=o.name.replace('Nordli_','bed_').replace('_Low','').replace('_Nordli_Fabrics_0','').replace('_Nordli_Frame_0','')
root.name='bed'
for o in bpy.data.objects: o.select_set(o in meshes or o==root)
bpy.ops.wm.save_as_mainfile(filepath='/home/agent/work/bed2/bed_adapted.blend')
bpy.ops.export_scene.gltf(filepath=OUT+'bed.glb', use_selection=True, export_format='GLB', export_yup=True,
    export_image_format='WEBP', export_image_quality=82, export_apply=True)
# patch baseColorFactor tints into the GLB (one shared neutral albedo, per-material tint)
p=OUT+'bed.glb'; d=open(p,'rb').read()
jl=struct.unpack('<I',d[12:16])[0]; js=json.loads(d[20:20+jl]); rest=d[20+jl:]
for m in js['materials']:
    if m['name'] in factors: m.setdefault('pbrMetallicRoughness',{})['baseColorFactor']=factors[m['name']]
nj=json.dumps(js,separators=(',',':')).encode(); nj+=b' '*((4-len(nj)%4)%4)
out=struct.pack('<III',0x46546C67,2,12+8+len(nj)+len(rest))+struct.pack('<II',len(nj),0x4E4F534A)+nj+rest
open(p,'wb').write(out)
print('FACTORS',factors)
print('IMAGES',[(i['name'] if 'name' in i else '',i.get('mimeType')) for i in js.get('images',[])])
