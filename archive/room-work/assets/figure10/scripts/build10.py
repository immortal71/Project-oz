# assemble figure10.glb from figure6.glb + textures from hair10.py / polo10.py
import sys; sys.path.insert(0,'.'); from glbio import *
src,T,out=sys.argv[1],sys.argv[2],sys.argv[3]
g=GLB(src)
def replace_image(i,path,mime):
    data=open(path,'rb').read()
    while len(g.bin)%4: g.bin.append(0)
    g.j['bufferViews'].append({'buffer':0,'byteOffset':len(g.bin),'byteLength':len(data)}); g.bin+=data
    g.j['images'][i]['bufferView']=len(g.j['bufferViews'])-1; g.j['images'][i]['mimeType']=mime
def add_tex(path,mime,name):
    g.j['images'].append({'name':name,'mimeType':mime,'bufferView':0}); i=len(g.j['images'])-1
    replace_image(i,path,mime); g.j['textures'].append({'sampler':0,'source':i}); return len(g.j['textures'])-1
replace_image(3,T+'head_albedo.jpg','image/jpeg'); g.j['images'][3]['name']='head_albedo_f10'
replace_image(2,T+'head_normal.jpg','image/jpeg')
replace_image(13,T+'top_albedo.jpg','image/jpeg'); g.j['images'][13]['name']='top_albedo_f10'
replace_image(12,T+'top_normal.jpg','image/jpeg')
mr=add_tex(T+'head_mr.jpg','image/jpeg','head_rough_f10'); an=add_tex(T+'head_aniso.png','image/png','hair_aniso_f10')
head=g.j['materials'][2]; head['pbrMetallicRoughness'].update(metallicRoughnessTexture={'index':mr},roughnessFactor=1.0,metallicFactor=0.0)
head['extensions']['KHR_materials_anisotropy']={'anisotropyStrength':0.3,'anisotropyRotation':0.0,'anisotropyTexture':{'index':an}}
top=g.j['materials'][9]; top['pbrMetallicRoughness']['roughnessFactor']=0.93
top['extensions']['KHR_materials_specular']={'specularFactor':0.3}
top['extensions']['KHR_materials_sheen']={'sheenColorFactor':[0.07,0.08,0.13],'sheenRoughnessFactor':0.55}
eu=g.j.setdefault('extensionsUsed',[])
for e in ['KHR_materials_anisotropy','KHR_materials_sheen']:
    if e not in eu: eu.append(e)
n=g.save(out); print(out,n/2**20,'MiB')
