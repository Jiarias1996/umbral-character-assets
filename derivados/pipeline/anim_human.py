import sys,json,math;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import rot_world,clear,curl
from mathutils import Matrix,Quaternion
blend,out,lmfile=sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=blend)
lm=json.load(open(lmfile))
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];P=ob.pose.bones;B=ob.data.bones
sc=bpy.context.scene;sc.render.fps=30
REST={b.name:b.matrix_local.copy() for b in B}
def upd(): bpy.context.view_layer.update()
def frame_mat(a,b):
    a=a.normalized();b=(b-a*a.dot(b)).normalized();c=a.cross(b);return Matrix((a,b,c)).transposed()
def set_mat(name,M): P[name].matrix=M;upd()
def solve_leg(side,ankle_t,foot_pitch,toe_pitch,root):
    s=side
    hip=P[s+'UpperLeg'].head.copy()  # armature space (after hips set)
    r_hip=REST[s+'UpperLeg'].translation;r_knee=REST[s+'LowerLeg'].translation;r_ank=REST[s+'Foot'].translation
    L1=(r_knee-r_hip).length;L2=(r_ank-r_knee).length
    d=ankle_t-hip;D=min(d.length,(L1+L2)*0.9995);dn=d.normalized()
    fwd=Vector((0,-1,0));fwd=(fwd-dn*dn.dot(fwd)).normalized()
    ca=(L1*L1+D*D-L2*L2)/(2*L1*D);ca=max(-1,min(1,ca));ang=math.acos(ca)
    knee=hip+dn*(math.cos(ang)*L1)+fwd*(math.sin(ang)*L1)
    ank=hip+dn*D
    # rest frames
    f0=Vector((0,-1,0))
    a0=(r_knee-r_hip).normalized();F0=frame_mat(a0,f0);a1=(knee-hip).normalized();bend=(knee-(hip+dn*dn.dot(knee-hip))) 
    b1=bend.normalized() if bend.length>1e-5 else fwd
    F1=frame_mat(a1,b1);R=F1@F0.transposed()
    M=Matrix.Translation(hip)@R.to_4x4()@REST[s+'UpperLeg'].to_3x3().to_4x4();set_mat(s+'UpperLeg',M)
    a0=(r_ank-r_knee).normalized();F0=frame_mat(a0,f0);a1=(ank-knee).normalized();F1=frame_mat(a1,b1);R=F1@F0.transposed()
    M=Matrix.Translation(knee)@R.to_4x4()@REST[s+'LowerLeg'].to_3x3().to_4x4();set_mat(s+'LowerLeg',M)
    Rf=Matrix.Rotation(math.radians(foot_pitch),4,'X')
    M=Matrix.Translation(ank)@Rf@REST[s+'Foot'].to_3x3().to_4x4();set_mat(s+'Foot',M)
    toe_head=P[s+'Toes'].head.copy()
    Rt=Matrix.Rotation(math.radians(toe_pitch),4,'X')
    M=Matrix.Translation(toe_head)@Rt@REST[s+'Toes'].to_3x3().to_4x4();set_mat(s+'Toes',M)
    return (ank-ankle_t).length
def foot_points(s):
    d=lm[s];return Vector(d['ankle']),Vector(d['heel']),Vector(d['ball'])
def ankle_from(s,pivot_name,pivot_world,pitch):
    A0,H0,B0=foot_points(s);P0=H0 if pivot_name=='heel' else B0
    return pivot_world+(Matrix.Rotation(math.radians(pitch),3,'X')@(A0-P0)),P0
def key_all(f,root_loc=True):
    for pb in P:
        pb.keyframe_insert('rotation_quaternion',frame=f)
        if pb.name in ('Root','Hips'): pb.keyframe_insert('location',frame=f)
def new_action(name):
    act=bpy.data.actions.new(name);ob.animation_data_create();ob.animation_data.action=act;return act
def smooth(x): return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t
def set_hips(pos,yaw,roll,pitch,root):
    set_mat('Root',Matrix.Translation(root)@REST['Root'].to_3x3().to_4x4())
    R=(Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(roll),3,'Y')@Matrix.Rotation(math.radians(pitch),3,'X')).to_4x4()
    set_mat("Hips",Matrix.Translation(hips0+pos+root)@R@REST['Hips'].to_3x3().to_4x4())
hips0=REST['Hips'].translation.copy()
HA_R=json.loads(ob.get('hand_amts','{"relaxed":16}'))['relaxed']
# ---------------- WALK ----------------
def foot_state(s,t,stride,offset):
    """t cycle phase 0..1 since this foot's heel strike. returns (pivot,pivot_world_y offset,pitch,toe_pitch,lift)"""
    A0,H0,B0=foot_points(s)
    yc0=0.0 # contact displacement (world, forward=-Y)
    if t<0.6:
        # stance: foot planted at y=0
        if t<0.08: u=t/0.08;pitch=lerp(-15,0,smooth(u));piv='heel'
        elif t<0.40: pitch=0;piv='heel'
        else: u=(t-0.40)/0.20;pitch=lerp(0,32,u*u*(3-2*u));piv='ball'
        P0=H0 if piv=='heel' else B0
        pw=Vector((P0.x,P0.y,0 if piv=='heel' else P0.z))
        ank,_=ankle_from(s,piv,pw,pitch);toe=-pitch if piv=='ball' else 0
        return ank,pitch,toe
    else:
        u=(t-0.6)/0.4
        ank_off,_=ankle_from(s,'ball',Vector((B0.x,B0.y,B0.z)),32)
        ank_on,_=ankle_from(s,'heel',Vector((H0.x,H0.y-stride,0)),-15)
        e=u*u*u*(u*(6*u-15)+10);ank=ank_off.lerp(ank_on,e)
        lift=0.085*math.sin(math.pi*u)**0.75*(1-0.3*u)
        ank=ank+Vector((0,0,lift))
        pitch=lerp(32,-15,smooth(min(1,u*1.1)));toe=lerp(-20,0,min(1,u*2.5))
        return ank,pitch,toe
def build_walk(name,n=32,stride=1.30,inplace=False):
    act=new_action(name);T=n
    for f in range(n+1):
        t=f/n;clear(ob);upd()
        travel=-stride*t
        root=Vector((0,0 if inplace else travel,0))
        # hips (root space)
        hz=-0.035-0.018*math.cos(4*math.pi*t)
        hx=0.020*math.sin(2*math.pi*t)
        yaw=-5*math.cos(2*math.pi*t);roll=-3.5*math.sin(2*math.pi*t)
        set_hips(Vector((hx,0,hz)),yaw,roll,0,root)
        # spine counter-rotation + lean
        rot_world(ob,'Spine','X',3);rot_world(ob,'Spine','Z',3*math.cos(2*math.pi*t))
        rot_world(ob,'Chest','Z',4*math.cos(2*math.pi*t));rot_world(ob,'Chest','X',1+0.8*math.cos(4*math.pi*t))
        rot_world(ob,'Neck','Z',-1.5*math.cos(2*math.pi*t));rot_world(ob,'Head','X',-3)
        rot_world(ob,'Head','Z',-0.5*math.cos(2*math.pi*t))
        # arms
        for s,sg,ph in (('Left',1,0),('Right',-1,0.5)):
            sw=17*math.cos(2*math.pi*(t-ph-0.03))
            rot_world(ob,s+'Shoulder','Y',sg*5);rot_world(ob,s+'Shoulder','X',2*math.cos(2*math.pi*(t-ph)))
            rot_world(ob,s+'UpperArm','Y',sg*64);rot_world(ob,s+'UpperArm','X',sw)
            elb=18+12*max(0,-math.cos(2*math.pi*(t-ph-0.08)))
            rot_world(ob,s+'LowerArm','Z',-sg*elb)
            rot_world(ob,s+'Hand','Y',sg*6)
            curl(ob,s,HA_R*0.9)
        upd()
        for s,ph in (('Left',0.0),('Right',0.5)):
            tt=(t-ph)%1.0
            ank,pitch,toe=foot_state(s,tt,stride,ph)
            # world contact y: this foot's last heel strike position
            cyc_start=(t-tt) # time of last strike
            yc=-stride*(cyc_start)  # world y of planted foot
            if s=='Right': yc=yc-stride*0.5+stride*0.5 # right strikes at t=0.5 at y=-0.65 (handled by cyc_start)
            wpos=ank+Vector((0,yc-0.27*stride,0))
            target=wpos+ (Vector((0,0,0)) if not inplace else Vector((0,stride*t,0)))
            target=target-Vector((0,0 if inplace else 0,0))
            solve_leg(s,target,pitch,toe,root)
        key_all(f)
    act.use_cyclic=True if hasattr(act,'use_cyclic') else None
    return act
# ---------------- IDLE ----------------
def build_idle(name,n=90):
    act=new_action(name)
    for f in range(n+1):
        t=f/n;clear(ob);upd()
        br=math.sin(2*math.pi*t*3)  # 3 breaths per loop
        sway=math.sin(2*math.pi*t)
        set_hips(Vector((0.012*sway,0,-0.012+0.002*br)),1.5*sway,1.2*sway,0,Vector((0,0,0)))
        rot_world(ob,'Spine','Z',-1.2*sway);rot_world(ob,'Spine','X',1.0)
        rot_world(ob,'Chest','X',-1.0*br);rot_world(ob,'UpperChest','X',-0.8*br)
        rot_world(ob,'Neck','Z',4*math.sin(2*math.pi*t+1.0));rot_world(ob,'Head','Z',5*math.sin(2*math.pi*t+1.3));rot_world(ob,'Head','X',-2+1.5*math.sin(4*math.pi*t))
        for s,sg in (('Left',1),('Right',-1)):
            rot_world(ob,s+'Shoulder','Z',0);rot_world(ob,s+'Shoulder','Y',sg*(4+0.8*br*-1))
            rot_world(ob,s+'UpperArm','Y',sg*63);rot_world(ob,s+'UpperArm','Z',-sg*6);rot_world(ob,s+'UpperArm','X',1.5*math.sin(2*math.pi*t+(0 if s=='Left' else 1.5)))
            rot_world(ob,s+'LowerArm','Z',-sg*(14+2*br));rot_world(ob,s+'Hand','Y',sg*8);curl(ob,s,HA_R*(1+0.18*math.sin(2*math.pi*t)))
        upd()
        for s in ('Left','Right'):
            A0,H0,B0=foot_points(s);solve_leg(s,A0,0,0,Vector((0,0,0)))
        key_all(f)
    return act
def build_hand(name,amt):
    act=new_action(name)
    for f in (0,1):
        clear(ob);curl(ob,'Left',amt);curl(ob,'Right',amt);upd()
        for pb in P:
            if any(k in pb.name for k in ('Thumb','Index','Middle','Ring','Little')): pb.keyframe_insert('rotation_quaternion',frame=f)
    return act
HA=json.loads(ob.get('hand_amts','{"relaxed":16,"grip":45,"fist":80}'))
acts=[build_idle('Idle'),build_walk('Walk'),build_walk('Walk_InPlace',inplace=True),build_hand('Hands_Relaxed',HA['relaxed']),build_hand('Hands_Grip',HA['grip']),build_hand('Hands_Fist',HA['fist'])]
for a in acts:
    for fc in a.fcurves if hasattr(a,'fcurves') else []:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
    ob.animation_data.action=None
    tr=ob.animation_data.nla_tracks.new();tr.name=a.name;st=tr.strips.new(a.name,0,a);tr.mute=True
clear(ob)
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend')
print("ANIM_OK",[a.name for a in acts])
