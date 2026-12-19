import sys; sys.path.insert(0,'.'); from glbio import *
g=GLB('/mnt/project-files/room-work/assets/figure6/figure6.glb')
for nm in ['1','outfit_top_outfit_top_0']:
    pr=g.mesh_prim(nm); a=pr['attributes']; P=g.acc(a['POSITION']); print(nm,len(g.acc(pr['indices']))//3,P.min(0),P.max(0), g.acc(a['TEXCOORD_0']).min(0),g.acc(a['TEXCOORD_0']).max(0))
print([ (n.get('name'),n.get('mesh'),n.get('skin')) for n in g.j['nodes'] if 'mesh' in n])
