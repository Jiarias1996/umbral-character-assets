import bpy,math
from mathutils import Quaternion,Vector
AX={'X':Vector((1,0,0)),'Y':Vector((0,1,0)),'Z':Vector((0,0,1))}
def rot_world(ob,bone,axis,deg,accumulate=True):
    pb=ob.pose.bones.get(bone)
    if pb is None: return
    pb.rotation_mode='QUATERNION'
    R=pb.bone.matrix_local.to_quaternion()
    qw=Quaternion(AX[axis] if isinstance(axis,str) else Vector(axis),math.radians(deg))
    ql=R.inverted()@qw@R
    pb.rotation_quaternion=(ql@pb.rotation_quaternion) if accumulate else ql
def clear(ob):
    for pb in ob.pose.bones:
        pb.rotation_mode='QUATERNION';pb.rotation_quaternion=(1,0,0,0);pb.location=(0,0,0);pb.scale=(1,1,1)
FING=['Index','Middle','Ring','Little']
def curl(ob,side,amt):
    s=1 if side=='Left' else -1
    for f in FING:
        for seg,k in (('Proximal',1.0),('Intermediate',1.1),('Distal',0.8)):
            rot_world(ob,f'{side}{f}{seg}','Y',s*amt*k)
    rot_world(ob,f'{side}ThumbMetacarpal','X',amt*0.35);rot_world(ob,f'{side}ThumbProximal','Y',s*amt*0.4);rot_world(ob,f'{side}ThumbDistal','Y',s*amt*0.5)
def arms_down(ob,deg=78,elbow=12):
    for side,s in (('Left',1),('Right',-1)):
        rot_world(ob,side+'UpperArm','Y',s*deg);rot_world(ob,side+'LowerArm','Z',-s*elbow)
        rot_world(ob,side+'Shoulder','Y',s*6)
POSES={}
def pose(name):
    def deco(f): POSES[name]=f;return f
    return deco
@pose('Rest')
def p_rest(ob): clear(ob)
@pose('ArmsDown')
def p_down(ob):
    clear(ob);arms_down(ob);curl(ob,'Left',12);curl(ob,'Right',12)
@pose('Reach_Grip')
def p_reach(ob):
    clear(ob)
    for side,s in (('Left',1),('Right',-1)):
        rot_world(ob,side+'UpperArm','Z',-s*85);rot_world(ob,side+'LowerArm','Z',-s*25);curl(ob,side,75)
@pose('Squat')
def p_squat(ob):
    clear(ob)
    for side,s in (('Left',1),('Right',-1)):
        rot_world(ob,side+'UpperLeg','X',-95);rot_world(ob,side+'LowerLeg','X',115);rot_world(ob,side+'Foot','X',-20)
        rot_world(ob,side+'UpperArm','Z',-s*80);rot_world(ob,side+'LowerArm','Z',-s*35)
    rot_world(ob,'Spine','X',18);rot_world(ob,'Chest','X',10);rot_world(ob,'Head','X',-15)
@pose('Twist_Reach_Up')
def p_twist(ob):
    clear(ob)
    rot_world(ob,'Spine','Z',18);rot_world(ob,'Chest','Z',15);rot_world(ob,'UpperChest','Z',10);rot_world(ob,'Neck','Z',15);rot_world(ob,'Head','Z',20)
    rot_world(ob,'LeftUpperArm','Y',-65);rot_world(ob,'LeftLowerArm','Y',-20);rot_world(ob,'LeftShoulder','Y',-12)
    rot_world(ob,'RightUpperArm','Z',95);rot_world(ob,'RightLowerArm','Z',60);curl(ob,'Right',40)
    rot_world(ob,'LeftUpperLeg','X',-35);rot_world(ob,'LeftLowerLeg','X',60)
