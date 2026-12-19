import sys; sys.path.insert(0,'/home/agent/fig12')
import bpy, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
FRAMES=[int(x) for x in sys.argv[sys.argv.index('--')+1].split(',')] if '--' in sys.argv else [1]
OUT=sys.argv[sys.argv.index('--')+2] if '--' in sys.argv and len(sys.argv)>sys.argv.index('--')+2 else '/home/agent/fig12/posed.blend'
bpy.ops.wm.open_mainfile(filepath='/home/agent/fig12/joe_rig.blend')
sc=bpy.context.scene
arm=bpy.data.objects['Armature']
bpy.ops.import_scene.gltf(filepath='/mnt/project-files/room-work/assets/figure6/figure6.glb')
a6=next(o for o in bpy.data.objects if o.type=='ARMATURE' and o is not arm)
f6objs=[o for o in bpy.data.objects if o.type=='MESH' and o.find_armature()==a6] 
for o in bpy.data.objects:
    if o.type=='MESH' and o.parent!=arm: o.hide_render=True; o.hide_viewport=True
def key(n):
    b=n.rsplit('_',1)[0]
    return {'head':'Head','neck':'Neck'}.get(b,b)
B6={key(b.name):b.name for b in a6.pose.bones}
BJ={key(b.name):b.name for b in arm.pose.bones}
upd=lambda: bpy.context.view_layer.update()
def G(n): return a6.matrix_world@a6.pose.bones[B6[n]].head
def H(n): return arm.matrix_world@arm.pose.bones[BJ[n]].head
def turn(n,q):
    pb=arm.pose.bones[BJ[n]]; upd()
    world=arm.matrix_world@pb.matrix; piv=world.translation.copy()
    pb.matrix=arm.matrix_world.inverted()@(Matrix.Translation(piv)@q.to_matrix().to_4x4()@Matrix.Translation(-piv)@world); upd()
def aim(n,child,d):
    turn(n,(H(child)-H(n)).normalized().rotation_difference(Vector(d).normalized()))
def frame_rot(u,s,u2,s2):
    def basis(u,s):
        u=u.normalized(); s=(s-u*s.dot(u)).normalized(); return Matrix((u,s,u.cross(s))).transposed()
    return (basis(u2,s2)@basis(u,s).transposed()).to_quaternion()
def align(n,child,sa,sb):
    q=frame_rot(H(child)-H(n),H(sa)-H(sb),G(child)-G(n),G(sa)-G(sb)); turn(n,q)
def ik(a,b,c,target,pole):
    sh=H(a); l1=(H(b)-sh).length; l2=(H(c)-H(b)).length
    reach=target-sh; d=min(reach.length,(l1+l2)*0.999); ax=reach.normalized()
    pole=(pole-ax*pole.dot(ax)).normalized()
    along=(l1*l1-l2*l2+d*d)/(2*d); out=math.sqrt(max(0,l1*l1-along*along))
    mid=sh+ax*along+pole*out
    aim(a,b,mid-sh); aim(b,c,(sh+ax*d)-mid)
def gpole(a,b,c):
    A,Bm,C=G(a),G(b),G(c); ax=(C-A).normalized(); v=Bm-A; return (v-ax*v.dot(ax))
NECK_BACK=-10; HEAD_BACK=-6
HIP_DY=-0.04; LEAN=-9; ROUND=7; PROTRACT=0.035
FING=['Thumb','Index','Middle','Ring','Pinky']
def do_pose():
    for pb in arm.pose.bones: pb.matrix_basis=Matrix()
    upd()
    hp=arm.pose.bones[BJ['Hips']]
    # translate hips
    d=G('Hips')+Vector((0,HIP_DY,0))-H('Hips'); hp.matrix=arm.matrix_world.inverted()@Matrix.Translation(d)@(arm.matrix_world@hp.matrix); upd()
    align('Hips','Spine','LeftUpLeg','RightUpLeg')
    for n,c in (('Spine','Spine1'),('Spine1','Spine2')): aim(n,c,G(c)-G(n))
    align('Spine2','Neck','LeftShoulder','RightShoulder')
    lat0=(H('LeftShoulder')-H('RightShoulder')).normalized()
    turn('Spine',Quaternion(lat0,math.radians(LEAN))); turn('Spine2',Quaternion(lat0,math.radians(ROUND)))
    for n,c in (('Neck','Neck1'),('Neck1','Neck2'),('Neck2','Head')): aim(n,c,G(c)-G(n))
    align('Head','HeadTop_End','LeftEye','RightEye')
    lat=(H('LeftShoulder')-H('RightShoulder')).normalized()
    for n,ang in (('Neck',NECK_BACK),('Head',HEAD_BACK)): turn(n,Quaternion(lat,math.radians(ang)))
    for s in ('Left','Right'):
        aim(f'{s}Shoulder',f'{s}Arm',G(f'{s}Arm')-G(f'{s}Shoulder')+Vector((0,-PROTRACT,-0.01)))
        ik(f'{s}Arm',f'{s}ForeArm',f'{s}Hand',G(f'{s}Hand'),gpole(f'{s}Arm',f'{s}ForeArm',f'{s}Hand'))
        # hand frame: fingers dir + across (index->pinky)
        q=frame_rot(H(f'{s}HandMiddle1')-H(f'{s}Hand'),H(f'{s}HandIndex1')-H(f'{s}HandPinky1'),G(f'{s}HandMiddle1')-G(f'{s}Hand'),G(f'{s}HandIndex1')-G(f'{s}HandPinky1'))
        # split twist about forearm axis over ForeArm1/ForeArm2
        ax=(H(f'{s}Hand')-H(f'{s}ForeArm')).normalized()
        sw_axis=Vector(q.axis); ang=q.angle
        tw=Quaternion(ax, ang*ax.dot(sw_axis))  # approx twist component
        turn(f'{s}ForeArm1',Quaternion().slerp(tw,0.33)); turn(f'{s}ForeArm2',Quaternion().slerp(tw,0.33))
        q=frame_rot(H(f'{s}HandMiddle1')-H(f'{s}Hand'),H(f'{s}HandIndex1')-H(f'{s}HandPinky1'),G(f'{s}HandMiddle1')-G(f'{s}Hand'),G(f'{s}HandIndex1')-G(f'{s}HandPinky1'))
        turn(f'{s}Hand',q)
        fwd=(G(f'{s}HandMiddle1')-G(f'{s}Hand')).normalized()
        for f in FING:
            for k in (1,2,3):
                d=(G(f'{s}Hand{f}{k+1}')-G(f'{s}Hand{f}{k}')).normalized()
                if s=='Left' and f!='Thumb':
                    w=(0.65,0.55,0.35)[k-1]; d=(d*(1-w)+(fwd+Vector((0,0,-0.25))).normalized()*w).normalized()
                aim(f'{s}Hand{f}{k}',f'{s}Hand{f}{k+1}',d)
        ik(f'{s}UpLeg',f'{s}Leg',f'{s}Foot',G(f'{s}Foot'),gpole(f'{s}UpLeg',f'{s}Leg',f'{s}Foot'))
        aim(f'{s}Foot',f'{s}ToeBase',G(f'{s}ToeBase')-G(f'{s}Foot'))
        aim(f'{s}ToeBase',f'{s}Toe_End',G(f'{s}Toe_End')-G(f'{s}ToeBase'))
for f in FRAMES:
    sc.frame_set(f); upd()
    do_pose()
    if len(FRAMES)>1:
        for pb in arm.pose.bones:
            pb.keyframe_insert('rotation_quaternion',frame=f); pb.keyframe_insert('location',frame=f); pb.keyframe_insert('scale',frame=f)
    errs={s:round((H(f'{s}HandMiddle4')-G(f'{s}HandMiddle4')).length,3) for s in ('Left','Right')}
    print('F',f,'tip err',errs,'foot',round((H('LeftFoot')-G('LeftFoot')).length,3))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
