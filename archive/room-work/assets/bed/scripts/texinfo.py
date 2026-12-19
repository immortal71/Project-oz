import bpy, sys, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
for m in bpy.data.materials:
    if not m.node_tree: continue
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE':
            im=n.image; im.scale(256,256); a=np.array(im.pixels[:]).reshape(-1,4)
            print(m.name, n.label, im.name, im.colorspace_settings.name, a[:,:3].mean(0).round(3), a[:,:3].std(0).round(3))
    b=m.node_tree.nodes.get('Principled BSDF')
    print(m.name,'bcf',tuple(b.inputs['Base Color'].default_value)[:3])
