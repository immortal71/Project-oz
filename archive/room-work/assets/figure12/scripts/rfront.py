import sys; sys.path.insert(0,'/home/agent/fig12')
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True)
J=load_joe()
L=bpy.data.objects.new('L',bpy.data.lights.new('L','SUN'));L.data.energy=3;bpy.context.scene.collection.objects.link(L);L.rotation_euler=(0.6,0,0.3)
for v,c,s in [('front',(0,0,0.86),1.8),('side',(0,0,0.86),1.8),('front',(0.42,0,0.95),0.35),('top',(0.42,0,0.95),0.35)]:
    ortho_render(f'/home/agent/fig12/o_{v}_{s}.png',c,s,v,(900,900),8)
