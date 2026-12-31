"""Full human move set: locomotion in 4 directions, run, crouch, melee, pistol, shotgun, hand poses.
Usage: anim_human2.py rig.blend out landmarks.json style_id styles.json"""
import sys,json,math,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import rot_world,clear,curl
from hand_tune import _flex_axis
from mathutils import Matrix
blend,out,lmfile,sid,stfile=sys.argv[-5:]
bpy.ops.wm.open_mainfile(filepath=blend);lm=json.load(open(lmfile));ST=json.load(open(stfile)).get(sid,{})
sp=lambda k,d=1.0:ST.get(k,d)
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];sc=bpy.context.scene;sc.render.fps=30
# ---- weapon sockets (non-deforming) ----
bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT');eb=ob.data.edit_bones
for s,n in (('Right','WeaponSocket_R'),('Left','WeaponSocket_L')):
    if n in eb: eb.remove(eb[n])
    h=eb[s+'Hand'];d=(h.tail-h.head);p=h.head+d*0.42+Vector((0,0,-0.022))
    b=eb.new(n);b.head=p;b.tail=p+d.normalized()*0.08;b.parent=h;b.use_deform=False;b.align_roll(Vector((0,0,1)))
bpy.ops.object.mode_set(mode='OBJECT')
P=ob.pose.bones;B=ob.data.bones;REST={b.name:b.matrix_local.copy() for b in B}
HA=json.loads(ob.get('hand_amts','{"relaxed":16,"grip":45,"fist":56}'));HA['grip']=HA['grip']*ST.get('grip',1.0)
def upd(): bpy.context.view_layer.update()
def frame_mat(a,b):
    a=a.normalized();b=(b-a*a.dot(b)).normalized();return Matrix((a,b,a.cross(b))).transposed()
def set_mat(n,M): P[n].matrix=M;upd()
def foot_points(s):
    d=lm[s];return Vector(d['ankle']),Vector(d['heel']),Vector(d['ball'])
# ---------- legs ----------
def solve_leg(s,ankle_t,pitch,toe):
    hip=P[s+'UpperLeg'].head.copy()
    rh=REST[s+'UpperLeg'].translation;rk=REST[s+'LowerLeg'].translation;ra=REST[s+'Foot'].translation
    L1=(rk-rh).length;L2=(ra-rk).length;d=ankle_t-hip;D=min(d.length,(L1+L2)*0.9995);dn=d.normalized()
    fwd=Vector((0,-1,0));fwd=(fwd-dn*dn.dot(fwd)).normalized()
    ca=max(-1,min(1,(L1*L1+D*D-L2*L2)/(2*L1*D)));ang=math.acos(ca)
    knee=hip+dn*(math.cos(ang)*L1)+fwd*(math.sin(ang)*L1);ank=hip+dn*D
    f0=Vector((0,-1,0));F0=frame_mat(rk-rh,f0);bend=knee-(hip+dn*dn.dot(knee-hip));b1=bend.normalized() if bend.length>1e-5 else fwd
    set_mat(s+'UpperLeg',Matrix.Translation(hip)@(frame_mat(knee-hip,b1)@F0.transposed()).to_4x4()@REST[s+'UpperLeg'].to_3x3().to_4x4())
    F0=frame_mat(ra-rk,f0);set_mat(s+'LowerLeg',Matrix.Translation(knee)@(frame_mat(ank-knee,b1)@F0.transposed()).to_4x4()@REST[s+'LowerLeg'].to_3x3().to_4x4())
    set_mat(s+'Foot',Matrix.Translation(ank)@Matrix.Rotation(math.radians(pitch),4,'X')@REST[s+'Foot'].to_3x3().to_4x4())
    th=P[s+'Toes'].head.copy();set_mat(s+'Toes',Matrix.Translation(th)@Matrix.Rotation(math.radians(toe),4,'X')@REST[s+'Toes'].to_3x3().to_4x4())
def ankle_from(s,piv,pw,pitch):
    A0,H0,B0=foot_points(s);P0=H0 if piv=='heel' else B0
    return pw+(Matrix.Rotation(math.radians(pitch),3,'X')@(A0-P0))
# ---------- arms ----------
POLE0=Vector((0,0.25,-1)).normalized()
def body_xf(bone='UpperChest'):
    return P[bone].matrix@REST[bone].inverted()
def solve_arm(s,hand_rest,dir_rest,palm_rest,pole_rest=(0,0.35,-1),bone='UpperChest'):
    """targets in REST armature space; they follow the posed chest."""
    X=body_xf(bone);R=X.to_3x3()
    tgt=X@Vector(hand_rest);hdir=(R@Vector(dir_rest)).normalized();palm=(R@Vector(palm_rest)).normalized();pole=(R@Vector(pole_rest)).normalized()
    sh=P[s+'UpperArm'].head.copy();rs=REST[s+'UpperArm'].translation;re=REST[s+'LowerArm'].translation;rw=REST[s+'Hand'].translation
    L1=(re-rs).length;L2=(rw-re).length;d=tgt-sh;D=min(d.length,(L1+L2)*0.999);D=max(D,abs(L1-L2)+0.02);dn=d.normalized()
    f=(pole-dn*dn.dot(pole));f=f.normalized() if f.length>1e-5 else POLE0
    ca=max(-1,min(1,(L1*L1+D*D-L2*L2)/(2*L1*D)));ang=math.acos(ca)
    el=sh+dn*(math.cos(ang)*L1)+f*(math.sin(ang)*L1);wr=sh+dn*D
    F0=frame_mat(re-rs,POLE0);bend=el-(sh+dn*dn.dot(el-sh));b1=bend.normalized() if bend.length>1e-5 else f
    set_mat(s+'UpperArm',Matrix.Translation(sh)@(frame_mat(el-sh,b1)@F0.transposed()).to_4x4()@REST[s+'UpperArm'].to_3x3().to_4x4())
    F0=frame_mat(rw-re,POLE0);set_mat(s+'LowerArm',Matrix.Translation(el)@(frame_mat(wr-el,b1)@F0.transposed()).to_4x4()@REST[s+'LowerArm'].to_3x3().to_4x4())
    rh=REST[s+'Hand'];hd0=(rh.to_3x3()@Vector((0,1,0))).normalized()
    F0=frame_mat(hd0,Vector((0,0,-1)));F1=frame_mat(hdir,palm)
    set_mat(s+'Hand',Matrix.Translation(wr)@(F1@F0.transposed()).to_4x4()@rh.to_3x3().to_4x4())
def trigger_finger(s,amt=8):
    for seg in ('Proximal','Intermediate','Distal'):
        n=f'{s}Index{seg}';
        if n in P: P[n].rotation_quaternion=(1,0,0,0)
    ax=_flex_axis(ob,f'{s}IndexProximal')
    for seg,k in (('Proximal',1.0),('Intermediate',0.6),('Distal',0.4)): rot_world(ob,f'{s}Index{seg}',tuple(ax),amt*k)
# ---------- body ----------
hips0=REST['Hips'].translation.copy()
_me=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0];_v=np.array([v.co[:] for v in _me.data.vertices])
_hz=hips0.z;HIPW=float(np.abs(_v[(np.abs(_v[:,2]-_hz)<0.06)&(np.abs(_v[:,1]-hips0.y)<0.2),0]).max())
_cz=REST['UpperChest'].translation.z;_band=_v[(np.abs(_v[:,2]-_cz)<0.06)&(np.abs(_v[:,0])<0.17)];BULK=max(0.0,float(REST['RightUpperArm'].translation.y-_band[:,1].min())-0.185)
_az=float(lm['meta']['arm_z']);_tb=_v[(_v[:,2]>hips0.z)&(_v[:,2]<_az-0.12)&(np.abs(_v[:,1]-hips0.y)<0.25)&(np.abs(_v[:,0])<0.45)];TORW=float(np.percentile(np.abs(_tb[:,0]),99.5));print('HIPW',HIPW,'BULK',BULK,'TORW',TORW)
def set_hips(off,yaw,roll,pitch,root):
    set_mat('Root',Matrix.Translation(root)@REST['Root'].to_3x3().to_4x4())
    R=(Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(roll),3,'Y')@Matrix.Rotation(math.radians(pitch),3,'X')).to_4x4()
    set_mat('Hips',Matrix.Translation(hips0+off+root)@R@REST['Hips'].to_3x3().to_4x4())
def key_all(f):
    for pb in P:
        pb.keyframe_insert('rotation_quaternion',frame=f)
        if pb.name in ('Root','Hips'): pb.keyframe_insert('location',frame=f)
ACTS=[]
def new_action(n):
    a=bpy.data.actions.new(n);ob.animation_data_create();ob.animation_data.action=a;ACTS.append(a);return a
def ss(u): u=max(0,min(1,u));return u*u*u*(u*(6*u-15)+10)
def lerp(a,b,t): return a+(b-a)*t
def spine_base(extra_lean=0.0):
    L=sp('lean',2)+extra_lean
    rot_world(ob,'Spine','X',L*0.5);rot_world(ob,'Chest','X',L*0.35);rot_world(ob,'Neck','X',-L*0.4);rot_world(ob,'Head','X',-L*0.3)
def feet_static(stance_off=None,drop=0.0):
    for s in ('Left','Right'):
        A0,H0,B0=foot_points(s);o=Vector(stance_off.get(s,(0,0,0))) if stance_off else Vector((0,0,0))
        solve_leg(s,A0+Vector((A0.x*(sp('stance')-1),0,0))+o,0,0)
# ---------- locomotion ----------
def foot_at(s,piv,pitch):
    A0,H0,B0=foot_points(s);P0=H0 if piv=='heel' else B0;pw=Vector((P0.x,P0.y,0 if piv=='heel' else P0.z))
    return ankle_from(s,piv,pw,pitch)
def stance_key(u,mode):
    if mode=='fwd':
        if u<0.12: return 'heel',lerp(-12,0,ss(u/0.12)),0
        if u<0.66: return 'heel',0,0
        q=lerp(0,28,ss((u-0.66)/0.34));return 'ball',q,-q
    if mode=='run':
        if u<0.15: return 'ball',lerp(4,0,ss(u/0.15)),-lerp(4,0,ss(u/0.15))
        if u<0.55: return 'ball',0,0
        q=lerp(0,30,ss((u-0.55)/0.45));return 'ball',q,-q
    if mode=='back':
        if u<0.15: q=lerp(8,0,ss(u/0.15));return 'ball',q,-q
        if u<0.7: return 'heel',0,0
        return 'heel',lerp(0,-14,ss((u-0.7)/0.3)),0
    return 'heel',0,0
def build_loco(name,dvec,n,stride,duty,lift,bob,lean=0.0,arm='walk',crouch=0.0,heel_toe=True,inplace=False,width=0.0,mode=None):
    act=new_action(name);d=Vector((dvec[0],dvec[1],0)).normalized();side=Vector((-d.y,d.x,0))
    fwd_like=d.y<-0.5;back_like=d.y>0.5
    if mode is None: mode=('fwd' if fwd_like else ('back' if back_like else 'flat')) if heel_toe else 'flat'
    for f in range(n+1):
        t=f/n;clear(ob);upd();travel=d*stride*t;root=Vector((0,0,0)) if inplace else travel
        lowest=[0.0,0.5] if duty>=0.5 else [duty/2,0.5+duty/2]
        hz=-crouch-(0.02 if arm!='run' else 0.04)-bob*sp('bounce')*math.cos(4*math.pi*(t-lowest[0]))
        lat=0.018*sp('bounce')*math.sin(2*math.pi*t)
        yaw=(-5 if fwd_like else (5 if back_like else 0))*math.cos(2*math.pi*t)
        set_hips(side*lat+Vector((0,0,hz)),yaw,-3.0*math.sin(2*math.pi*t),0,root)
        spine_base(lean)
        rot_world(ob,'Chest','Z',-yaw*0.8);rot_world(ob,'Head','Z',yaw*0.3)
        for s,sg,ph in (('Left',1,0),('Right',-1,0.5)):
            sw=sp('swing')*(17 if arm=='walk' else 32)*math.cos(2*math.pi*(t-ph-0.03))*(1 if (fwd_like or back_like) else 0.35)
            if arm=='crouch':
                solve_arm(s,(sg*0.40,-0.45,1.0),(0,-0.4,-1),(-sg,0,0),(sg,0.2,-0.6),bone='Chest')
                curl(ob,s,HA['relaxed']*1.3);continue
            if arm=='run':
                y0=REST[s+'UpperArm'].translation.y;sz=REST[s+'UpperArm'].translation.z
                sv=-math.cos(2*math.pi*(t-ph-0.03))*sp('swing')
                solve_arm(s,(sg*(max(HIPW,TORW-0.02,0.21)+0.05+sp('arm_out',0.0)-0.07*max(sv,0)+0.04*max(-sv,0)),y0-0.06-0.25*max(sv,0)+0.17*max(-sv,0),sz-0.30+0.10*max(sv,0)+0.03*max(-sv,0)),(0,-0.8,0.5),(-sg,0,0),(sg*0.3,0.6,-1),bone='Chest')
                curl(ob,s,HA['grip']*0.8);continue
            down=64
            rot_world(ob,s+'UpperArm','Y',sg*down);rot_world(ob,s+'UpperArm','X',sw)
            elb=(18+12*max(0,-math.cos(2*math.pi*(t-ph-0.08))))
            rot_world(ob,s+'LowerArm','Z',-sg*elb);rot_world(ob,s+'Hand','Y',sg*6)
            curl(ob,s,HA['relaxed'] if arm=='walk' else HA['grip']*0.8)
        upd()
        for s,ph in (('Left',0.0),('Right',0.5)):
            tt=(t-ph)%1.0;cyc=t-tt;A0,H0,B0=foot_points(s)
            if width>0 and abs(d.x)>0.5:
                half=max(abs(A0.x)*sp('stance'),0.10+stride*duty*0.5);wid=Vector(((1 if A0.x>0 else -1)*half-A0.x,0,0))
            else: wid=Vector((A0.x*(sp('stance')-1+width),0,0))
            if tt<duty:
                piv,pitch,toe=stance_key(tt/duty,mode)
                wpos=foot_at(s,piv,pitch)+wid+d*stride*(cyc+duty*0.5)
            else:
                u=(tt-duty)/(1-duty);e=ss(u)
                p1,q1,o1=stance_key(1.0,mode);p0,q0,o0=stance_key(0.0,mode)
                st=foot_at(s,p1,q1)+wid+d*stride*(cyc+duty*0.5);en=foot_at(s,p0,q0)+wid+d*stride*(cyc+1+duty*0.5)
                wpos=st.lerp(en,e)+Vector((0,0,lift*math.sin(math.pi*u)**0.8))
                pitch=lerp(q1,q0,ss(u));toe=lerp(o1,0,min(1,u*2.5)) if u<0.6 else lerp(0,o0,ss((u-0.6)/0.4))
            if inplace: wpos=wpos-travel
            solve_leg(s,wpos,pitch,toe)
        key_all(f)
# ---------- static / gesture builders ----------
CH=lambda: REST['UpperChest'].translation.copy()
SHz=REST['RightUpperArm'].translation.z
def guard_hands(s_extra=None,t=0.0,crouch=0.05):
    g=sp('guard')
    L=(0.13,-0.30,SHz+0.10*g);R=(-0.10,-0.20,SHz+0.12*g)
    if s_extra: L,R=s_extra(L,R,t)
    solve_arm('Left',L,(0,-0.3,1),(1,0,0),(0.6,0.3,-1));solve_arm('Right',R,(0,-0.3,1),(-1,0,0),(-0.6,0.3,-1))
    curl(ob,'Left',HA['fist']);curl(ob,'Right',HA['fist'])
GUARD_FEET={'Left':(0.03,-0.16,0),'Right':(-0.03,0.12,0)}
def build_gesture(name,n,fn):
    act=new_action(name)
    for f in range(n+1):
        t=f/n;clear(ob);upd();fn(t);key_all(f)
def guard_body(t,yaw=0.0,pitch=0.0,hip_shift=(0,0,0),drop=0.05):
    set_hips(Vector(hip_shift)+Vector((0,0,-drop-0.004*math.sin(2*math.pi*t*2))),-18+yaw,0,0,Vector((0,0,0)))
    spine_base(4+pitch);rot_world(ob,'Chest','Z',8+yaw*0.6);rot_world(ob,'Head','Z',10-yaw*0.4)
def g_guard(t):
    guard_body(t);upd();guard_hands(t=t);feet_static(GUARD_FEET)
def strike(t,a,b,c):   # 0->1 at a..b, hold, back by c
    if t<a: return 0.0
    if t<b: return ss((t-a)/(b-a))
    return 1.0-ss((t-b)/(c-b)) if t<c else 0.0
def g_jab(t):
    k=strike(t,0.12,0.3,0.75);guard_body(t,yaw=10*k);upd()
    def ex(L,R,t): return ((L[0]-0.03*k,L[1]-0.36*k,L[2]-0.02*k),R)
    guard_hands(ex,t);feet_static(GUARD_FEET)
def g_cross(t):
    k=strike(t,0.15,0.36,0.8);guard_body(t,yaw=38*k,hip_shift=(0,-0.05*k,0));upd()
    def ex(L,R,t): return ((L[0],L[1]+0.06*k,L[2]),(R[0]+0.1*k,R[1]-0.42*k,R[2]-0.02*k))
    guard_hands(ex,t);feet_static(GUARD_FEET)
def g_kick(t):
    k=strike(t,0.2,0.45,0.85);guard_body(t,pitch=-8*k,hip_shift=(0.05*k,0.03*k,0));upd();guard_hands(t=t)
    A0,H0,B0=foot_points('Left');solve_leg('Left',A0+Vector(GUARD_FEET['Left']),0,0)
    A0,H0,B0=foot_points('Right');up=strike(t,0.12,0.4,0.9)
    tgt=A0+Vector(GUARD_FEET['Right'])+Vector((-0.04*k,-0.62*k,0.5*up+0.08*k))
    solve_leg('Right',tgt,-30*k,0)
def g_shove(t):
    k=strike(t,0.2,0.42,0.85);set_hips(Vector((0,-0.08*k,-0.06)),0,0,0,Vector((0,0,0)));spine_base(6+10*k);upd()
    for s,sg in (('Left',1),('Right',-1)):
        solve_arm(s,(sg*0.17,-0.22-0.38*k,SHz-0.02),(0,0,1),(0,-1,0) if False else (0,-1,0.2),(sg*0.8,0.3,-1));curl(ob,s,HA['relaxed']*0.5)
    feet_static({'Left':(0,-0.14,0),'Right':(0,0.16,0)})
def g_hit(t):
    k=strike(t,0.05,0.18,0.85);guard_body(t,yaw=-12*k,pitch=-16*k,hip_shift=(0,0.05*k,0));rot_world(ob,'Head','X',-14*k);upd();guard_hands(t=t);feet_static(GUARD_FEET)
# ---- weapons ----
def rot3(n,q):  # rotation of bone pose relative to its rest
    return q
def rest_rot(s): return REST[s+'Hand'].to_3x3()
def hand_len(s): return B[s+'Hand'].length
def palm_world(R,s): return (R@rest_rot(s).inverted()@Vector((0,0,-1))).normalized()
def hand_mat_from(s,palmc,dirw,palmw):
    hd0=(rest_rot(s)@Vector((0,1,0))).normalized();F0=frame_mat(hd0,Vector((0,0,-1)));F1=frame_mat(Vector(dirw),Vector(palmw))
    R=F1@F0.transposed()@rest_rot(s);d=(R@rest_rot(s).inverted()@hd0).normalized();pm=palm_world(R,s)
    wr=Vector(palmc)-d*0.55*hand_len(s)-pm*0.018
    return Matrix.Translation(wr)@R.to_4x4()
def place_hand(s,M,pole_w):
    """IK arm so the hand bone gets world matrix M."""
    sh=P[s+'UpperArm'].head.copy();rs=REST[s+'UpperArm'].translation;re=REST[s+'LowerArm'].translation;rw=REST[s+'Hand'].translation
    L1=(re-rs).length;L2=(rw-re).length;tgt=M.translation;d=tgt-sh;D=min(d.length,(L1+L2)*0.999);D=max(D,abs(L1-L2)+0.02);dn=d.normalized()
    pole=Vector(pole_w).normalized();f=(pole-dn*dn.dot(pole));f=f.normalized() if f.length>1e-5 else POLE0
    ca=max(-1,min(1,(L1*L1+D*D-L2*L2)/(2*L1*D)));ang=math.acos(ca)
    el=sh+dn*(math.cos(ang)*L1)+f*(math.sin(ang)*L1);wr=sh+dn*D
    F0=frame_mat(re-rs,POLE0);bend=el-(sh+dn*dn.dot(el-sh));b1=bend.normalized() if bend.length>1e-5 else f
    set_mat(s+'UpperArm',Matrix.Translation(sh)@(frame_mat(el-sh,b1)@F0.transposed()).to_4x4()@REST[s+'UpperArm'].to_3x3().to_4x4())
    F0=frame_mat(rw-re,POLE0);set_mat(s+'LowerArm',Matrix.Translation(el)@(frame_mat(wr-el,b1)@F0.transposed()).to_4x4()@REST[s+'LowerArm'].to_3x3().to_4x4())
    set_mat(s+'Hand',Matrix.Translation(wr)@M.to_3x3().to_4x4())
    return (wr-tgt).length
def gun_frame(pos_rest,pitch=0.0,yaw=0.0,roll=0.0,anchor=None,slide=0.0):
    """gun world matrix: Y=bore, Z=up; pos given in UpperChest rest space."""
    X=body_xf('UpperChest');R=X.to_3x3().normalized()
    if anchor is not None: R=Matrix.Identity(3)
    base=X@Vector(pos_rest) if anchor is None else P[anchor].head+Vector(pos_rest)
    G=R@Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(-pitch),3,'X')@Matrix.Rotation(math.radians(roll),3,'Y')
    Rg=Matrix(((-1,0,0),(0,-1,0),(0,0,1))).transposed()  # columns X,Y,Z: X=(-1,0,0) Y=(0,-1,0) Z=(0,0,1)
    Gm=(G@Rg);return Matrix.Translation(base+Gm.col[1]*slide)@Gm.to_4x4()
SOCK_REL={}
def calibrate_sockets():
    for s,sg in (('Right',-1),('Left',1)):
        clear(ob);upd()
        M=hand_mat_from(s,(sg*0.05,-0.5,1.3),(0,-1,0.12),(-sg,0,0))
        place_hand(s,M,(sg*0.4,0.3,-1));Hp=P[s+'Hand'].matrix.copy()
        pm=palm_world(Hp.to_3x3(),s);d=(Hp.to_3x3()@rest_rot(s).inverted()@(rest_rot(s)@Vector((0,1,0)))).normalized()
        gc=Hp.translation+d*0.72*hand_len(s)+pm*0.024
        W=Matrix.Translation(gc)@Matrix(((-1,0,0),(0,-1,0),(0,0,1))).transposed().to_4x4()
        rel=Hp.inverted()@W;SOCK_REL[s]=rel
    clear(ob);upd()
    bpy.ops.object.mode_set(mode='EDIT');eb=ob.data.edit_bones
    for s,n in (('Right','WeaponSocket_R'),('Left','WeaponSocket_L')):
        Mr=REST[s+'Hand']@SOCK_REL[s];e=eb[n];e.matrix=Mr;e.length=0.08
    bpy.ops.object.mode_set(mode='OBJECT');upd()
    for s,n in (('Right','WeaponSocket_R'),('Left','WeaponSocket_L')): SOCK_REL[s]=REST[s+'Hand'].inverted()@ob.data.bones[n].matrix_local
calibrate_sockets()
def hold_gun(G,s='Right',pole=(-0.4,0.3,-1)):
    Hp=G@SOCK_REL[s].inverted();return place_hand(s,Hp,pole)
def gpt(G,x,y,z): return G@Vector((x,y,z))
def gax(G,i): return G.to_3x3().col[i].normalized()
def pistol(t,mode):
    rk=strike(t,0.0,0.12,0.7) if mode=='fire' else 0.0
    if mode=='idle':
        br=math.sin(2*math.pi*t)
        set_hips(Vector((0,0,-0.015+0.002*br)),-4,0,0,Vector((0,0,0)));spine_base(1);upd()
        rot_world(ob,'LeftUpperArm','Y',63);rot_world(ob,'LeftUpperArm','Z',-6);rot_world(ob,'LeftLowerArm','Z',-14);rot_world(ob,'LeftHand','Y',8);curl(ob,'Left',HA['relaxed']);upd()
        G=gun_frame((-0.17,-0.22,-0.48+0.004*br),pitch=-62,yaw=-6,anchor='RightUpperArm')
        hold_gun(G,'Right',(-1,0.3,-0.3))
        curl(ob,'Right',HA['grip']);trigger_finger('Right',2)
        feet_static();return
    set_hips(Vector((0,0,-0.03)),-14,0,0,Vector((0,0,0)));spine_base(3);rot_world(ob,'Chest','Z',4);upd()
    rot_world(ob,'Head','Z',8);rot_world(ob,'Head','X',6);upd()
    G=gun_frame((0.03-1.0*BULK,-0.53+0.02*rk,-0.03+0.01*rk),pitch=6*rk,anchor='RightUpperArm')
    hold_gun(G,'Right',(-0.4,0.3,-1))
    X=gax(G,0);Y=gax(G,1);Z=gax(G,2)
    pc=gpt(G,-0.036,0.01,-0.03);dw=(X*0.55-Z*0.7+Y*0.25).normalized()
    place_hand('Left',hand_mat_from('Left',pc,dw,X),(0.6,0.3,-1))
    curl(ob,'Right',HA['grip']);trigger_finger('Right',8 if mode!='fire' else 8+15*rk);curl(ob,'Left',HA['grip'])
    feet_static({'Left':(0,-0.1,0),'Right':(0,0.1,0)})
def shotgun(t,mode):
    rk=strike(t,0.0,0.08,0.55) if mode=='fire' else 0.0;pm=strike(t,0.1,0.4,0.85) if mode=='pump' else 0.0
    set_hips(Vector((0,0.02*rk,-0.04)),-35,0,0,Vector((0,0,0)));spine_base(4-5*rk);rot_world(ob,'Chest','Z',-3*rk);upd()
    rot_world(ob,'Neck','Z',18);rot_world(ob,'Head','Z',14);rot_world(ob,'Head','Y',-10 if mode!='idle' else 0);rot_world(ob,'Head','X',8);upd()
    if mode=='idle': G=gun_frame((0.035-1.5*BULK,-0.07-1.0*BULK,-0.05),pitch=-32,yaw=8,anchor='RightUpperArm',slide=0.33)
    else: G=gun_frame((0.035-1.5*BULK,-0.07-1.0*BULK+0.03*rk,-0.015+0.01*rk),pitch=6*rk,yaw=0,anchor='RightUpperArm',slide=0.33)
    hold_gun(G,'Right',(-1,0.2,-0.05) if mode=='idle' else (-1,0.15,-0.35))
    X=gax(G,0);Y=gax(G,1);Z=gax(G,2)
    pc=gpt(G,0.0,0.31-0.08*pm,-0.012);dw=(X*0.8+Y*0.45).normalized()
    place_hand('Left',hand_mat_from('Left',pc,dw,Z),(0.4,0.1,-1))
    curl(ob,'Right',HA['grip']);trigger_finger('Right',10+12*rk);curl(ob,'Left',HA['grip'])
    feet_static({'Left':(0,-0.14,0),'Right':(0,0.14,0)})
def build_idle(name,n=90,crouch=0.0):
    act=new_action(name)
    for f in range(n+1):
        t=f/n;clear(ob);upd();br=math.sin(2*math.pi*t*3);sw=math.sin(2*math.pi*t)
        set_hips(Vector((0.012*sw,0,-0.012-crouch+0.002*br)),1.5*sw,1.2*sw,0,Vector((0,0,0)))
        spine_base(20 if crouch else 0);rot_world(ob,'Spine','Z',-1.2*sw);rot_world(ob,'Chest','X',-1.0*br)
        if crouch: rot_world(ob,'Head','X',-14)
        rot_world(ob,'Neck','Z',4*math.sin(2*math.pi*t+1.0));rot_world(ob,'Head','Z',5*math.sin(2*math.pi*t+1.3))
        for s,sg in (('Left',1),('Right',-1)):
            if crouch:
                upd();solve_arm(s,(sg*0.40,-0.42,0.98),(0,-0.4,-1),(-sg,0,0),(sg,0.2,-0.6),bone='Chest');curl(ob,s,HA['relaxed']*1.3);continue
            rot_world(ob,s+'UpperArm','Y',sg*63);rot_world(ob,s+'UpperArm','Z',-sg*6);rot_world(ob,s+'UpperArm','X',1.5*math.sin(2*math.pi*t+(0 if s=='Left' else 1.5)))
            rot_world(ob,s+'LowerArm','Z',-sg*(14+2*br));rot_world(ob,s+'Hand','Y',sg*8);curl(ob,s,HA['relaxed']*(1+0.18*math.sin(2*math.pi*t)))
        upd();feet_static()
        key_all(f)
def build_hand(name,amt):
    a=new_action(name)
    for f in (0,1):
        clear(ob);curl(ob,'Left',amt);curl(ob,'Right',amt);upd()
        for pb in P:
            if any(k in pb.name for k in ('Thumb','Index','Middle','Ring','Little')): pb.keyframe_insert('rotation_quaternion',frame=f)
V=sp('speed');S=sp('stride')
LEGLEN=hips0.z-0.5*(Vector(lm['Left']['ankle']).z+Vector(lm['Right']['ankle']).z);CR=min(0.30,0.36*LEGLEN);print('LEGLEN',LEGLEN,'CR',CR)
build_idle('Idle')
build_loco('Walk',(0,-1),round(32/V),1.30*S,0.6,0.085,0.018,arm='walk')
build_loco('Walk_InPlace',(0,-1),round(32/V),1.30*S,0.6,0.085,0.018,arm='walk',inplace=True)
build_loco('Walk_Back',(0,1),round(36/V),1.00*S,0.62,0.07,0.014,lean=2,arm='walk')
build_loco('Strafe_Left',(1,0),round(30/V),0.32*S,0.62,0.06,0.012,arm='walk',heel_toe=False,width=0.5)
build_loco('Strafe_Right',(-1,0),round(30/V),0.32*S,0.62,0.06,0.012,arm='walk',heel_toe=False,width=0.5)
build_loco('Run',(0,-1),round(20/V),2.0*S,0.34,0.20,0.03,lean=10,arm='run',mode='run')
build_loco('Run_InPlace',(0,-1),round(20/V),2.0*S,0.34,0.20,0.03,lean=10,arm='run',mode='run',inplace=True)
build_idle('Crouch_Idle',90,crouch=CR)
build_loco('Crouch_Walk',(0,-1),round(44/V),0.70*S*min(1.0,LEGLEN/0.85),0.68,0.06,0.008,lean=22,arm='crouch',crouch=CR,heel_toe=False,width=0.4)
build_gesture('Guard',60,g_guard);build_gesture('Punch_Jab',18,g_jab);build_gesture('Punch_Cross',22,g_cross)
build_gesture('Kick_Front',28,g_kick);build_gesture('Shove',22,g_shove);build_gesture('Hit_React',24,g_hit)
build_gesture('Pistol_Idle',40,lambda t:pistol(t,'idle'));build_gesture('Pistol_Aim',40,lambda t:pistol(t,'aim'));build_gesture('Pistol_Fire',10,lambda t:pistol(t,'fire'))
build_gesture('Shotgun_Idle',40,lambda t:shotgun(t,'idle'));build_gesture('Shotgun_Aim',40,lambda t:shotgun(t,'aim'));build_gesture('Shotgun_Fire',16,lambda t:shotgun(t,'fire'));build_gesture('Shotgun_Pump',20,lambda t:shotgun(t,'pump'))
build_hand('Hands_Relaxed',HA['relaxed']);build_hand('Hands_Grip',HA['grip']);build_hand('Hands_Fist',HA['fist'])
for a in ACTS:
    ob.animation_data.action=None;tr=ob.animation_data.nla_tracks.new();tr.name=a.name;tr.strips.new(a.name,0,a);tr.mute=True
clear(ob);bpy.ops.wm.save_as_mainfile(filepath=out+'.blend');print("ANIM_OK",len(ACTS),[a.name for a in ACTS])
