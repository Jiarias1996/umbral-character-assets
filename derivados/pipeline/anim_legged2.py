"""Legged robot move set: Idle, Walk(+InPlace), Walk_Back, Strafe, Turn, and spec-driven attack tracks.
args: rig.blend out landmarks.json moves.json"""
import sys,json,math,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import rot_world,clear
from mathutils import Matrix
blend,out,lmfile,mvfile=sys.argv[-4:]
bpy.ops.wm.open_mainfile(filepath=blend);LM=json.load(open(lmfile));spec=LM['spec'];G=spec.get('gait',{});MV=json.load(open(mvfile))
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];P=ob.pose.bones;B=ob.data.bones;sc=bpy.context.scene;sc.render.fps=30
REST={b.name:b.matrix_local.copy() for b in B};BB=spec.get('body_bone','Hips')
def upd(): bpy.context.view_layer.update()
def frame_mat(a,b):
    a=a.normalized();b=(b-a*a.dot(b)).normalized();return Matrix((a,b,a.cross(b))).transposed()
def set_mat(n,M): P[n].matrix=M;upd()
LEGS=[]
for j in LM['legs']:
    n=j['name'];h=REST[n+'Upper'].translation.copy();k=REST[n+'Lower'].translation.copy();a=REST[n+'Foot'].translation.copy()
    line=(a-h);t=(k-h).dot(line)/line.dot(line);bend=(k-(h+line*t));bend=bend.normalized() if bend.length>1e-4 else Vector((0,-1,0))
    LEGS.append(dict(n=n,h=h,k=k,a=a,L1=(k-h).length,L2=(a-k).length,bend=bend))
PIV=Vector((sum(L['a'].x for L in LEGS)/max(1,len(LEGS)),sum(L['a'].y for L in LEGS)/max(1,len(LEGS)),0))
def solve(L,target,RM):
    n=L['n'];hip=P[n+'Upper'].head.copy();d=target-hip;D=min(d.length,(L['L1']+L['L2'])*0.999);D=max(D,abs(L['L1']-L['L2'])*1.01);dn=d.normalized()
    bend=RM.to_3x3()@L['bend'];f=(bend-dn*dn.dot(bend));f=f.normalized() if f.length>1e-5 else bend
    ca=max(-1,min(1,(L['L1']**2+D*D-L['L2']**2)/(2*L['L1']*D)));ang=math.acos(ca)
    knee=hip+dn*(math.cos(ang)*L['L1'])+f*(math.sin(ang)*L['L1']);ank=hip+dn*D
    a0=(L['k']-L['h']);b0=L['bend'];F0=frame_mat(a0,b0)
    b1=(knee-(hip+dn*dn.dot(knee-hip)));b1=b1.normalized() if b1.length>1e-5 else f
    F1=frame_mat(knee-hip,b1);set_mat(n+'Upper',Matrix.Translation(hip)@(F1@F0.transposed()).to_4x4()@REST[n+'Upper'].to_3x3().to_4x4())
    a0=(L['a']-L['k']);F0=frame_mat(a0,b0);F1=frame_mat(ank-knee,b1)
    set_mat(n+'Lower',Matrix.Translation(knee)@(F1@F0.transposed()).to_4x4()@REST[n+'Lower'].to_3x3().to_4x4())
    set_mat(n+'Foot',Matrix.Translation(ank)@RM.to_3x3().to_4x4()@REST[n+'Foot'].to_3x3().to_4x4())
def root_mat(trans=Vector((0,0,0)),yaw=0.0):
    return Matrix.Translation(trans)@Matrix.Translation(PIV)@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Translation(-PIV)
def set_body(off,yaw,roll,pitch,RM):
    set_mat('Root',RM@REST['Root'])
    R=(Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(roll),3,'Y')@Matrix.Rotation(math.radians(pitch),3,'X')).to_4x4()
    set_mat(BB,RM@Matrix.Translation(REST[BB].translation+off)@R@REST[BB].to_3x3().to_4x4())
def extras(lst,t,scale=1.0):
    for e in lst:
        b,ax,amp,fr,ph=e[:5];off=e[5] if len(e)>5 else 0.0;rot_world(ob,b,ax,off+scale*amp*math.sin(2*math.pi*(fr*t+ph)))
LOCB=set(MV.get('loc_bones',[]))
def key_all(f):
    for pb in P:
        pb.keyframe_insert('rotation_quaternion',frame=f)
        if pb.name in ('Root',BB) or pb.name in LOCB: pb.keyframe_insert('location',frame=f)
ACTS=[]
def new_action(name):
    act=bpy.data.actions.new(name);ob.animation_data_create();ob.animation_data.action=act;ACTS.append(act);return act
def ss(u): u=max(0.0,min(1.0,u));return u*u*u*(u*(6*u-15)+10)
def build_walk(name,d=(0,-1),stride=None,n=None,inplace=False,extra_key='walk_extra',yaw_amp=None):
    n=n or G.get('frames',48);stride=stride or G.get('stride',0.9);duty=G.get('duty',0.7);phases=G.get('phases');lift=G.get('lift',0.15);bob=G.get('bob',0.02)
    d=Vector((d[0],d[1],0)).normalized();new_action(name)
    for f in range(n+1):
        t=f/n;clear(ob);upd();trav=d*stride*t;RM=root_mat(Vector((0,0,0)) if inplace else trav)
        nl=len(LEGS);hz=-G.get('crouch',0.02)-bob*math.cos(2*math.pi*t*G.get('bob_freq',nl))
        ya=G.get('yaw',2) if yaw_amp is None else yaw_amp
        set_body(Vector((G.get('sway',0.0)*math.sin(2*math.pi*t),0,hz)),ya*math.sin(2*math.pi*t),G.get('roll',2)*math.sin(2*math.pi*t+0.5),G.get('pitch',0),RM)
        extras(spec.get(extra_key,spec.get('walk_extra',[])),t);upd()
        for i,L in enumerate(LEGS):
            ph=phases[i];tt=(t-ph)%1.0;cyc=t-tt
            if tt<duty: ank=L['a']+d*stride*(cyc+duty*0.5)
            else:
                u=(tt-duty)/(1-duty);e=ss(u)
                ank=L['a']+d*stride*(cyc+duty*0.5+e)+Vector((0,0,lift*math.sin(math.pi*u)**0.9))
            if inplace: ank=ank-trav
            solve(L,ank,Matrix.Identity(4))
        key_all(f)
def build_turn(name,deg,n=None):
    n=n or int(G.get('frames',48)*1.25);duty=G.get('duty',0.7);phases=G.get('phases');lift=G.get('lift',0.15)*0.8;new_action(name)
    for f in range(n+1):
        t=f/n;clear(ob);upd();RM=root_mat(yaw=deg*t)
        set_body(Vector((0,0,-G.get('crouch',0.02)-0.5*G.get('bob',0.02)*math.cos(2*math.pi*t*len(LEGS)))),0,G.get('roll',2)*0.5*math.sin(2*math.pi*t),0,RM)
        extras(spec.get('walk_extra',[]),t,0.5);upd()
        for i,L in enumerate(LEGS):
            ph=phases[i];tt=(t-ph)%1.0;cyc=t-tt
            def at(y): return root_mat(yaw=y)@L['a']
            if tt<duty: ank=at(deg*(cyc+duty*0.5));fy=deg*(cyc+duty*0.5)
            else:
                u=(tt-duty)/(1-duty);e=ss(u);fy=deg*(cyc+duty*0.5+e)
                ank=at(fy)+Vector((0,0,lift*math.sin(math.pi*u)**0.9))
            solve(L,ank,Matrix.Rotation(math.radians(fy),4,'Z'))
        key_all(f)
def build_idle(name):
    n=spec.get('idle_frames',120);new_action(name)
    for f in range(n+1):
        t=f/n;clear(ob);upd();RM=root_mat()
        set_body(Vector((0,0,-G.get('crouch',0.02)+spec.get('idle_bob',0.006)*math.sin(2*math.pi*t*4))),0,0.6*math.sin(2*math.pi*t),0,RM)
        extras(spec.get('idle_extra',[]),t);upd()
        for L in LEGS: solve(L,L['a'].copy(),Matrix.Identity(4))
        key_all(f)
# ---- spec-driven tracks ----
def sample(keys,t):
    """keys: list of [t, dict]; returns dict of interpolated channels"""
    ks=sorted(keys,key=lambda k:k[0])
    if t<=ks[0][0]: a=b=ks[0];u=0
    elif t>=ks[-1][0]: a=b=ks[-1];u=0
    else:
        for i in range(len(ks)-1):
            if ks[i][0]<=t<=ks[i+1][0]: a,b=ks[i],ks[i+1];break
        span=b[0]-a[0];u=(t-a[0])/span if span>0 else 0
        e=b[1].get('ease','smooth');u=ss(u) if e=='smooth' else (1-(1-u)**3 if e=='out' else (u**3 if e=='in' else u))
    A,Bk=a[1],b[1];r={}
    r['body']=[A.get('body',[0]*6)[i]+(Bk.get('body',[0]*6)[i]-A.get('body',[0]*6)[i])*u for i in range(6)]
    rot={}
    for src,w in ((A,1-u),(Bk,u)):
        for bn,ax,v in src.get('rot',[]): rot[(bn,ax)]=rot.get((bn,ax),0)+v*w
    r['rot']=rot;loc={}
    for src,w in ((A,1-u),(Bk,u)):
        for bn,v in src.get('loc',{}).items(): loc[bn]=[loc.get(bn,[0,0,0])[i]+v[i]*w for i in range(3)]
    r['loc']=loc;ft={}
    for src,w in ((A,1-u),(Bk,u)):
        for ln,v in src.get('feet',{}).items(): ft[ln]=[ft.get(ln,[0,0,0])[i]+v[i]*w for i in range(3)]
    r['feet']=ft;return r
ORDER={}
def build_track(mv):
    n=mv['frames'];new_action(mv['name'])
    order=[]
    for k in mv['keys']:
        for bn,ax,v in k[1].get('rot',[]):
            if (bn,ax) not in order: order.append((bn,ax))
    for f in range(n+1):
        t=f/n;clear(ob);upd();r=sample(mv['keys'],t);b=r['body']
        sh=0.0
        for s in mv.get('shake',[]):
            amp,hz,t0,t1=s
            if t0<=t<=t1: sh+=amp*math.sin(2*math.pi*hz*(t-t0)*n/30.0)*(1-(t-t0)/max(1e-6,t1-t0))
        RM=root_mat()
        set_body(Vector((b[0],b[1],b[2]-G.get('crouch',0.02)+sh)),b[3],b[4],b[5],RM)
        if mv.get('idle_extra',True): extras(spec.get('idle_extra',[]),t,0.3)
        for bn,ax in order: rot_world(ob,bn,ax,r['rot'].get((bn,ax),0))
        for s in mv.get('vibe',[]):
            bn,ax,amp,hz,t0,t1=s
            if t0<=t<=t1: rot_world(ob,bn,ax,amp*math.sin(2*math.pi*hz*(t-t0)*n/30.0))
        for bn,v in r['loc'].items(): P[bn].location=Vector(v)
        upd()
        for L in LEGS: solve(L,L['a']+Vector(r['feet'].get(L['n'],[0,0,0])),Matrix.Identity(4))
        key_all(f)
build_idle('Idle')
if LEGS:
    build_walk('Walk');build_walk('Walk_InPlace',inplace=True)
    for w in MV.get('walks',[]): build_walk(w['name'],tuple(w['dir']),w.get('stride'),w.get('frames'),extra_key=w.get('extra','walk_extra'))
    for tr in MV.get('turns',[]): build_turn(tr['name'],tr['deg'],tr.get('frames'))
for mv in MV.get('tracks',[]): build_track(mv)
for a in ACTS:
    ob.animation_data.action=None;tr=ob.animation_data.nla_tracks.new();tr.name=a.name;tr.strips.new(a.name,0,a);tr.mute=True
clear(ob);bpy.ops.wm.save_as_mainfile(filepath=out+'.blend');print("ANIM_OK",[a.name for a in ACTS])
