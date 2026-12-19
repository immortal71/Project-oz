import bpy, math, numpy as np
from mathutils import Vector, Matrix
def load_joe():
    bpy.ops.import_scene.gltf(filepath='/home/agent/src/joe__realistic_human_3d_model.glb')
    ms=[o for o in bpy.data.objects if o.type=='MESH']
    for o in ms:
        mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
    bpy.context.view_layer.update()
    for o in ms:
        o.data.transform(o.matrix_world); o.matrix_world=Matrix()
    for o in [o for o in bpy.data.objects if o.type=='EMPTY']: bpy.data.objects.remove(o)
    return {o.name:o for o in ms}
def verts(o): return np.array([v.co[:] for v in o.data.vertices])
def ortho_render(path, center, size, view='front', res=(900,1000), samples=16):
    sc=bpy.context.scene
    cam=bpy.data.objects.get('ocam')
    if not cam:
        cam=bpy.data.objects.new('ocam',bpy.data.cameras.new('ocam'));sc.collection.objects.link(cam)
    cam.data.type='ORTHO';cam.data.ortho_scale=size;sc.camera=cam
    c=Vector(center)
    if view=='front': cam.location=c+Vector((0,-5,0));cam.rotation_euler=(math.pi/2,0,0)
    elif view=='side': cam.location=c+Vector((5,0,0));cam.rotation_euler=(math.pi/2,0,math.pi/2)
    elif view=='top': cam.location=c+Vector((0,0,5));cam.rotation_euler=(0,0,0)
    if not sc.world:
        w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=1.0
    sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.cycles.use_denoising=True
    sc.render.resolution_x,sc.render.resolution_y=res;sc.render.filepath=path
    bpy.ops.render.render(write_still=True)
def project(p, center, size, view, res):
    w,h=res; px=size/max(w,h)
    if view=='front': u,v=p[0]-center[0], p[2]-center[2]
    elif view=='side': u,v=p[1]-center[1], p[2]-center[2]
    else: u,v=p[0]-center[0], p[1]-center[1]
    return (w/2+u/px, h/2-v/px)
