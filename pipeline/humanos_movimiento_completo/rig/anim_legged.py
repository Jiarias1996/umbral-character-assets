import sys,json,math,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import rot_world,clear
from mathutils import Matrix
blend,out,lmfile=sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=blend);LM=json.load(open(lmfile));spec=LM['spec'];G=spec.get('gait',{})
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];P=ob.pose.bones;B=ob.data.bones
REST={b.name:b.matrix_local.copy() for b in B}
def upd(): bpy.context.view_layer.update()
def frame_mat(a,b):
    a=a.normalized();b=(b-a*a.dot(b)).normalized();return Matrix((a,b,a.cross(b))).transposed()
def set_mat(n,M): P[n].matrix=M;upd()
LEGS=[]
for j in LM['legs']:
    n=j['name'];h=REST[n+'Upper'].translation.copy();k=REST[n+'Lower'].translation.copy();a=REST[n+'Foot'].translation.copy()
    line=(a-h);t=(k-h).dot(line)/line.dot(line);bend=(k-(h+line*t));bend=bend.normalized() if bend.length>1e-4 else Vector((0,-1,0))
    LEGS.append(dict(n=n,h=h,k=k,a=a,L1=(k-h).length,L2=(a-k).length,bend=bend))
def solve(L,target):
    n=L['n'];hip=P[n+'Upper'].head.copy();d=target-hip;D=min(d.length,(L['L1']+L['L2'])*0.999);D=max(D,abs(L['L1']-L['L2'])*1.01);dn=d.normalized()
    f=(L['bend']-dn*dn.dot(L['bend'])).normalized()
    ca=max(-1,min(1,(L['L1']**2+D*D-L['L2']**2)/(2*L['L1']*D)));ang=math.acos(ca)
    knee=hip+dn*(math.cos(ang)*L['L1'])+f*(math.sin(ang)*L['L1']);ank=hip+dn*D
    a0=(L['k']-L['h']);b0=L['bend'];F0=frame_mat(a0,b0)
    b1=(knee-(hip+dn*dn.dot(knee-hip)));b1=b1.normalized() if b1.length>1e-5 else f
    F1=frame_mat(knee-hip,b1);set_mat(n+'Upper',Matrix.Translation(hip)@(F1@F0.transposed()).to_4x4()@REST[n+'Upper'].to_3x3().to_4x4())
    a0=(L['a']-L['k']);F0=frame_mat(a0,b0);F1=frame_mat(ank-knee,b1)
    set_mat(n+'Lower',Matrix.Translation(knee)@(F1@F0.transposed()).to_4x4()@REST[n+'Lower'].to_3x3().to_4x4())
    set_mat(n+'Foot',Matrix.Translation(ank)@REST[n+'Foot'].to_3x3().to_4x4())
def set_body(off,yaw,roll,pitch,root):
    set_mat('Root',Matrix.Translation(root)@REST['Root'].to_3x3().to_4x4())
    bb=spec.get('body_bone','Hips');R=(Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(roll),3,'Y')@Matrix.Rotation(math.radians(pitch),3,'X')).to_4x4()
    set_mat(bb,Matrix.Translation(REST[bb].translation+off+root)@R@REST[bb].to_3x3().to_4x4())
def extras(lst,t,scale=1.0):
    for e in lst:
        b,ax,amp,fr,ph=e[:5];off=e[5] if len(e)>5 else 0.0;rot_world(ob,b,ax,off+scale*amp*math.sin(2*math.pi*(fr*t+ph)))
def key_all(f):
    for pb in P:
        pb.keyframe_insert('rotation_quaternion',frame=f)
        if pb.name in ('Root',spec.get('body_bone','Hips')): pb.keyframe_insert('location',frame=f)
def new_action(name):
    act=bpy.data.actions.new(name);ob.animation_data_create();ob.animation_data.action=act;return act
def ss(u): return u*u*u*(u*(6*u-15)+10)
def build_walk(name,inplace=False):
    n=G.get('frames',48);stride=G.get('stride',0.9);duty=G.get('duty',0.7);phases=G.get('phases');lift=G.get('lift',0.15);bob=G.get('bob',0.02)
    act=new_action(name)
    for f in range(n+1):
        t=f/n;clear(ob);upd();root=Vector((0,0 if inplace else -stride*t,0))
        nl=len(LEGS);hz=-G.get('crouch',0.02)-bob*math.cos(2*math.pi*t*G.get('bob_freq',nl))
        set_body(Vector((G.get('sway',0.0)*math.sin(2*math.pi*t),0,hz)),G.get('yaw',2)*math.sin(2*math.pi*t),G.get('roll',2)*math.sin(2*math.pi*t+0.5),G.get('pitch',0),root)
        extras(spec.get('walk_extra',[]),t);upd()
        for i,L in enumerate(LEGS):
            ph=phases[i];tt=(t-ph)%1.0;cyc=t-tt
            base=L['a'].copy()+Vector((0,stride*(0.5-duty/2)*-1+stride*(duty/2)*0,0))
            yc=-stride*cyc - stride*duty*0.5 + stride*duty*0.5  # planted at its rest spot relative to start of its stance
            if tt<duty:
                ank=base+Vector((0,-stride*cyc+stride*(duty/2)*-1*0,0))
                ank=Vector((base.x,base.y-stride*cyc-stride*duty*0.5+stride*duty*0.5 - stride*0.5*duty*0 ,base.z))
                ank=Vector((base.x,L['a'].y-stride*cyc-stride*(duty*0.5),base.z))
            else:
                u=(tt-duty)/(1-duty);e=ss(u)
                ank=Vector((base.x,L['a'].y-stride*cyc-stride*(duty*0.5)-stride*e,base.z+lift*math.sin(math.pi*u)**0.9))
            if inplace: ank=ank+Vector((0,stride*t,0))
            solve(L,ank)
        key_all(f)
    return act
def build_idle(name):
    n=spec.get('idle_frames',120);act=new_action(name)
    for f in range(n+1):
        t=f/n;clear(ob);upd()
        set_body(Vector((0,0,-G.get('crouch',0.02)+spec.get('idle_bob',0.006)*math.sin(2*math.pi*t*4))),0,0.6*math.sin(2*math.pi*t),0,Vector((0,0,0)))
        extras(spec.get('idle_extra',[]),t);upd()
        for L in LEGS: solve(L,L['a'].copy())
        key_all(f)
    return act
acts=[build_idle('Idle')]
if LEGS: acts+= [build_walk('Walk'),build_walk('Walk_InPlace',True)]
for a in acts:
    ob.animation_data.action=None;tr=ob.animation_data.nla_tracks.new();tr.name=a.name;tr.strips.new(a.name,0,a);tr.mute=True
clear(ob);bpy.ops.wm.save_as_mainfile(filepath=out+'.blend');print("ANIM_OK",[a.name for a in acts])
