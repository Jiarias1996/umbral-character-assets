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
BEND=Vector((0,1,0))
def solve_leg(side,ankle_t,foot_pitch,toe_pitch,root):
    s=side
    hip=P[s+'UpperLeg'].head.copy()  # armature space (after hips set)
    r_hip=REST[s+'UpperLeg'].translation;r_knee=REST[s+'LowerLeg'].translation;r_ank=REST[s+'Foot'].translation
    L1=(r_knee-r_hip).length;L2=(r_ank-r_knee).length
    d=ankle_t-hip;D=min(d.length,(L1+L2)*0.9995);dn=d.normalized()
    fwd=BEND.copy();fwd=(fwd-dn*dn.dot(fwd)).normalized()
    ca=(L1*L1+D*D-L2*L2)/(2*L1*D);ca=max(-1,min(1,ca));ang=math.acos(ca)
    knee=hip+dn*(math.cos(ang)*L1)+fwd*(math.sin(ang)*L1)
    ank=hip+dn*D
    # rest frames
    f0=BEND.copy()
    a0=(r_knee-r_hip).normalized();F0=frame_mat(a0,f0);a1=(knee-hip).normalized();bend=(knee-(hip+dn*dn.dot(knee-hip))) 
    b1=bend.normalized() if bend.length>1e-5 else fwd
    F1=frame_mat(a1,b1);R=F1@F0.transposed()
    M=Matrix.Translation(hip)@R.to_4x4()@REST[s+'UpperLeg'].to_3x3().to_4x4();set_mat(s+'UpperLeg',M)
    a0=(r_ank-r_knee).normalized();F0=frame_mat(a0,f0);a1=(ank-knee).normalized();F1=frame_mat(a1,b1);R=F1@F0.transposed()
    M=Matrix.Translation(knee)@R.to_4x4()@REST[s+'LowerLeg'].to_3x3().to_4x4();set_mat(s+'LowerLeg',M)
    Rf=Matrix.Rotation(math.radians(foot_pitch),4,'X')
    M=Matrix.Translation(ank)@Rf@REST[s+'Foot'].to_3x3().to_4x4();set_mat(s+'Foot',M)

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

def rest_rel(ob_):
    pass
def build_walk(name,n=40,stride=1.10,inplace=False):
    act=new_action(name)
    stance=0.65
    for f in range(n+1):
        t=f/n;clear(ob);upd()
        travel=-stride*t;root=Vector((0,0 if inplace else travel,0))
        land=lambda tt: math.exp(-((tt%0.5)/0.06)**2)  # heavy impact dip after each heel strike
        hz=-0.035-0.02*math.cos(4*math.pi*t)-0.025*land(t)
        hx=0.03*math.sin(2*math.pi*t)
        set_hips(Vector((hx,0,hz)),-4*math.cos(2*math.pi*t),-3*math.sin(2*math.pi*t),2,root)
        rot_world(ob,'Torso','Z',5*math.cos(2*math.pi*t-0.4));rot_world(ob,'Torso','X',-1.5*land(t))
        # gun arm stays aimed (counter torso), gatling swings with lag
        rot_world(ob,'LeftUpperArm','Z',-4*math.cos(2*math.pi*t-0.4));rot_world(ob,'LeftLowerArm','X',2.5*land(t-0.03))
        rot_world(ob,'RightUpperArm','X',8*math.cos(2*math.pi*(t-0.5-0.06)));rot_world(ob,'RightLowerArm','X',4*math.cos(2*math.pi*(t-0.5-0.12))+3*land(t-0.05))
        upd()
        for s_,ph in (('Left',0.0),('Right',0.5)):
            tt=(t-ph)%1.0;A0,H0,B0=foot_points(s_)
            base=Vector((A0.x,A0.y-REST_STAGGER[s_],A0.z))
            cyc=t-tt;yc=-stride*cyc-0.3*stride
            if tt<stance:
                pitch=0.0;ank=base+Vector((0,yc,0))
            else:
                u=(tt-stance)/(1-stance);e=u*u*u*(u*(6*u-15)+10)
                ank=base+Vector((0,yc-stride*e,0.20*math.sin(math.pi*u)**0.9))
                pitch=-12*math.sin(math.pi*u)
            if inplace: ank=ank+Vector((0,stride*t,0))
            solve_leg(s_,ank,pitch,0,root)
        key_all(f)
    return act
def build_idle(name,n=120):
    act=new_action(name)
    for f in range(n+1):
        t=f/n;clear(ob);upd()
        hum=math.sin(2*math.pi*t*4)
        set_hips(Vector((0,0,-0.03+0.006*hum)),0,0.6*math.sin(2*math.pi*t),0,Vector((0,0,0)))
        scan=18*math.sin(2*math.pi*t)*(0.5+0.5*math.sin(2*math.pi*t*2)**2)
        rot_world(ob,'Torso','Z',scan)
        rot_world(ob,'LeftUpperArm','Z',-0.4*scan);rot_world(ob,'LeftLowerArm','X',2*math.sin(2*math.pi*t*2+0.5))
        rot_world(ob,'RightUpperArm','X',3*math.sin(2*math.pi*t+1.0))
        upd()
        for s_ in ('Left','Right'):
            A0,H0,B0=foot_points(s_);solve_leg(s_,A0,0,0,Vector((0,0,0)))
        key_all(f)
    return act
# feet: walk uses both feet at the same base y (rest stance is staggered)
mid_y=(Vector(lm['Left']['ankle']).y+Vector(lm['Right']['ankle']).y)/2
REST_STAGGER={s_:Vector(lm[s_]['ankle']).y-mid_y for s_ in ('Left','Right')}
acts=[build_idle('Idle'),build_walk('Walk'),build_walk('Walk_InPlace',inplace=True)]
for a in acts:
    ob.animation_data.action=None
    tr=ob.animation_data.nla_tracks.new();tr.name=a.name;st=tr.strips.new(a.name,0,a);tr.mute=True
clear(ob)
bpy.ops.wm.save_as_mainfile(filepath=out+'.blend')
print("ANIM_OK",[a.name for a in acts])
