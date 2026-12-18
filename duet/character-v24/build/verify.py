import bpy, math, sys
sys.path.insert(0,'./work'); import scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
scene.PLACE['avatar']=('c20/avatar_v24.glb',(-.86,.55,0),148)
P=scene.load_props()
vs=scene.wverts(P['avatar'][1])
print('bbox',[round(min(v[i] for v in vs),3) for i in range(3)],[round(max(v[i] for v in vs),3) for i in range(3)])
