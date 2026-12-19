import bpy,sys,math,bmesh
from mathutils import Vector,Matrix
src,out=sys.argv[-3],sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
ms=[o for o in bpy.data.objects if o.type=='MESH']
for o in ms:
    o.data=o.data.copy(); o.data.transform(o.matrix_world); o.matrix_world=Matrix()
bpy.ops.object.select_all(action='DESELECT')
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active=ms[0]
bpy.ops.object.join()
ob=bpy.context.active_object
for o in list(bpy.data.objects):
    if o!=ob: bpy.data.objects.remove(o)
ob.parent=None; ob.matrix_parent_inverse.identity(); ob.matrix_basis.identity()
me=ob.data
# measure
xs=[v.co.x for v in me.vertices]; zs=[v.co.z for v in me.vertices]
w=max(xs)-min(xs); cx=(max(xs)+min(xs))/2
S=0.185/w
ys=[v.co.y for v in me.vertices]; cy=(max(ys)+min(ys))/2
# inner top of headband: lowest of upper-region verts near centre x
top=max(zs)
cand=[v.co.z for v in me.vertices if abs(v.co.x-cx)<0.006 and v.co.z>top-0.04]
inner=min(cand)
print('w',w,'S',S,'top',top,'inner',inner)
M=Matrix.Rotation(math.radians(90),4,'Z')@Matrix.Scale(S,4)@Matrix.Translation((-cx,-cy,-inner))
me.transform(M)
me.update()
# smooth shading via auto smooth-ish: keep imported normals
def setm(name,col,rough,metal=0.0,sheen=0.0,coat=0.0):
    m=bpy.data.materials.get(name)
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Coat Weight'].default_value=0; b.inputs['Specular IOR Level'].default_value=0.5
    for l in list(m.node_tree.links):
        if l.to_node==b and l.to_socket.name in ('Roughness','Metallic','Base Color','Coat Weight'): m.node_tree.links.remove(l)
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    if coat: b.inputs['Coat Weight'].default_value=coat
    return m
V=sys.argv[-2]
if V=='black':
    setm('PLASTICO',(0.032,0.031,0.03),0.72)          # matte soft-touch shell
    setm('suave',(0.022,0.021,0.021),0.55)  # protein-leather cushions
    setm('dorado',(0.04,0.04,0.04),0.55,0.3)        # dark gunmetal hinges/rings
    setm('masdorado',(0.38,0.24,0.16),0.35,1.0)        # copper accent (headband slider)
    setm('negro',(0.01,0.01,0.01),0.6)
else:
    setm('PLASTICO',(0.62,0.6,0.57),0.42)
    setm('suave',(0.55,0.53,0.5),0.5)
    setm('dorado',(0.5,0.48,0.45),0.3,0.8)
    setm('masdorado',(0.6,0.58,0.55),0.3,1.0)
    setm('negro',(0.02,0.02,0.02),0.6)
for m in me.materials:
    b=m.node_tree.nodes.get('Principled BSDF'); print('MAT',m.name,b.inputs['Roughness'].default_value,b.inputs['Coat Weight'].default_value,[n.type for n in m.node_tree.nodes])
    m.name='hp2_'+m.name.lower()
ob.name='headphones2'; me.name='headphones2'
xs=[v.co.x for v in me.vertices]; ys=[v.co.y for v in me.vertices]; zs=[v.co.z for v in me.vertices]
print('BBOX',[round(min(a),3) for a in (xs,ys,zs)],[round(max(a),3) for a in (xs,ys,zs)])
# inner gap between cushions at cup height
mid=[v.co.y for v in me.vertices if abs(v.co.x)<0.02 and -0.14<v.co.z<-0.10]
print('cushion y range', round(min([y for y in mid if y>0],default=0),3), round(max([y for y in mid if y<0],default=0),3))
d=ob.modifiers.new('dec','DECIMATE'); d.ratio=0.86
bpy.ops.object.modifier_apply(modifier='dec')
me=ob.data
for m in me.materials: pass
print('tris',sum(len(p.vertices)-2 for p in me.polygons))
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_yup=True,export_apply=True)
