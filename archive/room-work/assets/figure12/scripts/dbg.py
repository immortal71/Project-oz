import bpy, collections
bpy.ops.wm.open_mainfile(filepath='/home/agent/fig12/joe_rig.blend')
o=bpy.data.objects['Face_Face_0']; names={vg.index:vg.name for vg in o.vertex_groups}
c=collections.Counter()
for v in o.data.vertices:
    if v.co.z<1.39:
        g=max(v.groups,key=lambda g:g.weight) if v.groups else None
        c[(names[g.group] if g else None)]+=1
print(c)
c=collections.Counter()
for v in o.data.vertices:
    if v.co.z>1.5:
        g=max(v.groups,key=lambda g:g.weight); c[(names[g.group],round(g.weight,1))]+=1
print(c)
