"""Robot 03 (boss) motion overhaul: servo-driven gait with step planner, spring dynamics, explosive starts,
hard braking with overshoot and settle, saccadic sensor/torso tracking, staged damage and collapse.
args: rig.blend out landmarks.json"""
import sys,json,math,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from posing import rot_world,clear
from mathutils import Matrix
blend,out,lmfile=sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=blend);LM=json.load(open(lmfile))
ob=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];P=ob.pose.bones;B=ob.data.bones;sc=bpy.context.scene;sc.render.fps=30;FPS=30.0
REST={b.name:b.matrix_local.copy() for b in B};BB='Hips'
def upd(): bpy.context.view_layer.update()
def frame_mat(a,b):
    a=a.normalized();b=(b-a*a.dot(b)).normalized();return Matrix((a,b,a.cross(b))).transposed()
def set_mat(n,M): P[n].matrix=M;upd()
LEGS={}
for j in LM['legs']:
    n=j['name'];h=REST[n+'Upper'].translation.copy();k=REST[n+'Lower'].translation.copy();a=REST[n+'Foot'].translation.copy()
    line=(a-h);t=(k-h).dot(line)/line.dot(line);bend=(k-(h+line*t)).normalized()
    LEGS[n]=dict(n=n,h=h,k=k,a=a,L1=(k-h).length,L2=(a-k).length,bend=bend)
def solve(L,target,yaw=0.0,pitch=0.0):
    """two-bone leg IK; the knee plane comes from the rest bend vector carried by the body, never from the
    (possibly degenerate) knee offset, so the segment cannot flip 180 degrees when the leg straightens."""
    n=L['n'];hip=P[n+'Upper'].head.copy();d=target-hip;Lmax=(L['L1']+L['L2'])*0.999;D=min(d.length,Lmax);D=max(D,abs(L['L1']-L['L2'])*1.02);dn=d.normalized()
    Rb=(P[BB].matrix.to_3x3()@REST[BB].to_3x3().inverted());bend=Rb@L['bend']
    f=bend-dn*dn.dot(bend);f=f.normalized() if f.length>1e-4 else Rb@Vector((0,-1,0))
    ca=max(-1,min(1,(L['L1']**2+D*D-L['L2']**2)/(2*L['L1']*D)));ang=math.acos(ca)
    knee=hip+dn*(math.cos(ang)*L['L1'])+f*(math.sin(ang)*L['L1']);ank=hip+dn*D
    F0=frame_mat(L['k']-L['h'],L['bend']);F1=frame_mat(knee-hip,f)
    set_mat(n+'Upper',Matrix.Translation(hip)@(F1@F0.transposed()).to_4x4()@REST[n+'Upper'].to_3x3().to_4x4())
    F0=frame_mat(L['a']-L['k'],L['bend']);F1=frame_mat(ank-knee,f)
    set_mat(n+'Lower',Matrix.Translation(knee)@(F1@F0.transposed()).to_4x4()@REST[n+'Lower'].to_3x3().to_4x4())
    Rf=Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(pitch),3,'X')
    set_mat(n+'Foot',Matrix.Translation(ank)@Rf.to_4x4()@REST[n+'Foot'].to_3x3().to_4x4())
    return (ank-target).length
def set_body(off,yaw,roll,pitch,root=Vector((0,0,0)),root_yaw=0.0):
    RM=Matrix.Translation(root)@Matrix.Rotation(math.radians(root_yaw),4,'Z')
    set_mat('Root',RM@REST['Root'])
    R=(Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(roll),3,'Y')@Matrix.Rotation(math.radians(pitch),3,'X')).to_4x4()
    set_mat(BB,RM@Matrix.Translation(REST[BB].translation+off)@R@REST[BB].to_3x3().to_4x4());return RM
# ---- floor constraint: rigid parts may touch the floor but never sink into it
_me=[o for o in bpy.data.objects if o.type=='MESH' and o.parent==ob][0];_names=[g.name for g in _me.vertex_groups]
_dom={}
for v in _me.data.vertices:
    if v.groups:
        g=max(v.groups,key=lambda g:g.weight);_dom.setdefault(_names[g.group],[]).append(v.co.copy())
PARTS={n:np.array([list(c) for c in vs[::(1 if n in ('LeftHand','LeftLowerArm','RightLowerArm') else max(1,len(vs)//600))]]) for n,vs in _dom.items()}
REST_INV={n:REST[n].inverted() for n in PARTS}
def part_min_z(n):
    M=P[n].matrix@REST_INV[n];V=PARTS[n];R=np.array(M.to_3x3());T=np.array(M.translation);return float((V@R.T+T)[:,2].min())
ARM_PARTS={'LeftUpperArm':['LeftHand','LeftLowerArm'],'RightUpperArm':['RightLowerArm']}
BODY_PARTS=[n for n in PARTS if not n.endswith('Foot') and n not in ('LeftHand','LeftLowerArm','RightLowerArm','LeftUpperArm','RightUpperArm')]
FLOOR=0.012
def arm_clear(up,parts):
    lo=lambda:min(part_min_z(p) for p in parts if p in PARTS)
    if lo()>=FLOOR: return 0.0
    q0=P[up].rotation_quaternion.copy();rot_world(ob,up,'X',-3);upd();a=lo();P[up].rotation_quaternion=q0;upd()
    rot_world(ob,up,'X',3);upd();b=lo();P[up].rotation_quaternion=q0;upd()
    step=-1.5 if a>=b else 1.5;tot=0.0
    for it in range(70):
        if lo()>=FLOOR: break
        rot_world(ob,up,'X',step);upd();tot+=step
    return tot
FORCED=None
def floor_fix():
    corr={}
    if FORCED:
        for up,ang in FORCED.get('arms',{}).items():
            if abs(ang)>1e-3: rot_world(ob,up,'X',ang);upd()
        if FORCED.get('lift',0)>1e-5:
            M=P[BB].matrix.copy();M.translation.z+=FORCED['lift'];P[BB].matrix=M;upd()
            for l,(tg,pt) in LAST_FEET.items(): solve(LEGS[l],tg,pitch=pt)
    for up,parts in ARM_PARTS.items(): corr.setdefault('arms',{})[up]=arm_clear(up,parts)
    lo=min(part_min_z(p) for p in BODY_PARTS)
    lift=0.0
    for it in range(6):
        lo=min(part_min_z(p) for p in BODY_PARTS)
        if lo>=FLOOR: break
        d=FLOOR-lo+0.002;lift+=d;M=P[BB].matrix.copy();M.translation.z+=d;P[BB].matrix=M;upd()
        for l,(tg,pt) in LAST_FEET.items(): solve(LEGS[l],tg,pitch=pt)
    corr['lift']=lift
    for up,parts in ARM_PARTS.items(): corr['arms'][up]+=arm_clear(up,parts)
    return corr
def smooth_corr(C,rad=5,loop=False):
    """turn per-frame floor corrections into a smooth envelope that starts early and fades late (no pops)."""
    n=len(C);keys=list(C[0]['arms'].keys());out=[{'arms':{},'lift':0.0} for _ in range(n)]
    def env(vals):
        v=np.array(vals);sgn=np.sign(v.sum()) if abs(v.sum())>0 else 1.0;a=np.abs(v)
        if loop:
            m=n-1;aa=a[:m];pad=np.concatenate([aa[-rad:],aa,aa[:rad]]);dil=np.array([pad[i:i+2*rad+1].max() for i in range(m)])
            k=np.hanning(2*rad+3)[1:-1];k/=k.sum();pd=np.concatenate([dil[-rad:],dil,dil[:rad]]);sm=np.convolve(pd,k,mode='same')[rad:-rad];sm=np.append(sm,sm[0])
        else:
            dil=np.array([a[max(0,i-rad):i+rad+1].max() for i in range(n)])
            k=np.hanning(2*rad+3)[1:-1];k/=k.sum();sm=np.convolve(np.pad(dil,rad,mode='edge'),k,mode='same')[rad:-rad]
        return sgn*np.maximum(sm,a)
    for kk in keys:
        e=env([c['arms'][kk] for c in C])
        for i in range(n): out[i]['arms'][kk]=float(e[i])
    e=env([c['lift'] for c in C])
    for i in range(n): out[i]['lift']=float(e[i])
    return out
ACTS=[];LAST_FEET={}
def new_action(name):
    a=bpy.data.actions.new(name);ob.animation_data_create();ob.animation_data.action=a;ACTS.append(a);return a
def key_all(f):
    for pb in P:
        pb.keyframe_insert('rotation_quaternion',frame=f)
        if pb.name in ('Root',BB): pb.keyframe_insert('location',frame=f)
# ---------------- motion primitives ----------------
def clamp01(u): return max(0.0,min(1.0,u))
def ss(u): u=clamp01(u);return u*u*u*(u*(6*u-15)+10)          # minimum-jerk
def snap(u,k=3.0): u=clamp01(u);return 1-(1-u)**k                # servo: fast attack, braking at the end
def slam(u,k=2.4): u=clamp01(u);return u**k                       # accelerates into the impact
def spring_kick(t,t0,amp,hz=3.5,zeta=0.35):
    """damped oscillation after an impulse at t0 (overshoot + settle)."""
    if t<t0: return 0.0
    w=2*math.pi*hz;wd=w*math.sqrt(1-zeta*zeta);x=t-t0;return amp*math.exp(-zeta*w*x)*math.sin(wd*x)
def spring_step(t,t0,amp,hz=2.6,zeta=0.45):
    """step response of an under-damped servo toward amp starting at t0 (overshoot, then settles on amp)."""
    if t<t0: return 0.0
    w=2*math.pi*hz;wd=w*math.sqrt(1-zeta*zeta);x=t-t0
    return amp*(1-math.exp(-zeta*w*x)*(math.cos(wd*x)+zeta/math.sqrt(1-zeta*zeta)*math.sin(wd*x)))
def servo_track(targets,t,hz=3.2,zeta=0.5):
    """sum of servo step responses: targets=[(t0,new_value)], gives saccades with overshoot/settle."""
    v=0.0;prev=0.0
    for t0,val in targets: v+=spring_step(t,t0,val-prev,hz,zeta);prev=val
    return v
def crit_filter(sig,dt,hz,zeta=1.0,x0=None):
    """second-order filter (spring-damper) over a sampled target signal -> lag, overshoot if zeta<1."""
    w=2*math.pi*hz;x=sig[0] if x0 is None else x0;v=0.0;out=[]
    for s in sig:
        a=w*w*(s-x)-2*zeta*w*v;v+=a*dt;x+=v*dt;out.append(x)
    return out
# ---------------- step planner ----------------
FWD=Vector((0,-1,0))
def plan_steps(xfun,vfun,t_end,cadence,first='LegLeft',t_first=None,stance_frac=0.55,stop_at=None,close_at=None):
    """plants for both feet: each foot plants every 2/cadence s, alternating. plant position = root(t)+lead
    so that the foot sits half a stance ahead of the hips at touchdown. Returns {leg:[(t_plant,pos)]}."""
    T=1.0/cadence;legs=['LegLeft','LegRight'] if first=='LegLeft' else ['LegRight','LegLeft']
    t0=t_first if t_first is not None else -3*T;plans={l:[] for l in legs};k=0;t=t0
    while t<=t_end+3*T:
        if stop_at is not None and t>stop_at: break
        l=legs[k%2];lead=vfun(t)*T*stance_frac*0.5*2
        plans[l].append((t,xfun(t)+lead));k+=1;t+=T
    if close_at is not None:
        lastleg=max(plans,key=lambda l:plans[l][-1][0] if plans[l] else -9);other=[l for l in plans if l!=lastleg][0]
        plans[other].append((close_at,plans[lastleg][-1][1]))
    return plans,T
def foot_pos(plans,leg,t,Ts,lift):
    pl=plans[leg];a=LEGS[leg]['a']
    prev=None
    for i,(tp,pos) in enumerate(pl):
        if t<tp-Ts:
            break
        if tp-Ts<=t<tp:
            p0=pl[i-1][1] if i>0 else 0.0;u=(t-(tp-Ts))/Ts
            # servo swing: snap the foot up, carry it fast, then drive it down into the floor
            hor=ss(min(1.0,u/0.82));up=lift*(math.sin(math.pi*min(1,u/0.85)))**0.6*(1-slam(max(0,(u-0.55)/0.45),1.6)*0.0)
            if u>0.8: up*= (1-slam((u-0.8)/0.2,1.8))
            pitch=-14*math.sin(math.pi*u)*(1-u)
            return a+FWD*(p0+(pos-p0)*hor)+Vector((0,0,up)),pitch,False
        prev=pos
    return a+FWD*(prev if prev is not None else 0.0),0.0,True
def last_plant_times(plans,t):
    return sorted(tp for l in plans for tp,_ in plans[l] if tp<=t+1e-6)
# ---------------- builders ----------------
GUN_CLEAR=('RightUpperArm','Y',7)
def arms_base(t,gun_aim=0.0,anchor_lag=0.0,sway=0.0):
    rot_world(ob,*GUN_CLEAR)
    if gun_aim: rot_world(ob,'RightUpperArm','X',-78*gun_aim)
    rot_world(ob,'LeftUpperArm','X',anchor_lag);rot_world(ob,'LeftUpperArm','Y',sway)
def locomotion(name,dur,vfun,cadence,lift,crouch=0.03,lean_k=4.0,gun_aim=0.0,loop=False,stop_at=None,torso_targets=None,t_first=None,limp=None,extra=None,close_at=None):
    n=int(round(dur*FPS))
    # integrate root
    ts=[i/FPS for i in range(-int(3*FPS),n+int(3*FPS))];xs=[];x=0.0
    for t in ts: xs.append(x);x+=vfun(t)/FPS
    def xfun(t): return float(np.interp(t,ts,xs))
    if loop:
        L0=xfun(dur);xfun2=lambda t:xfun(t)
    plans,T=plan_steps(xfun,vfun,dur,cadence,t_first=t_first,stop_at=stop_at,close_at=close_at)
    Ts=T*0.78  # swing time: short double support, servo legs move fast
    # body signals sampled then spring-filtered: impacts at each plant, weight shift to stance side, pitch from accel
    dt=1/FPS;dip=[];side=[];acc=[]
    for t in ts:
        d=0.0
        for l in plans:
            for tp,_ in plans[l]: d+=spring_kick(t,tp,-0.035*(1 if limp is None or l!='LegRight' else 1.6),hz=4.2,zeta=0.32)
        dip.append(d)
        st=[l for l in plans if foot_pos(plans,l,t,Ts,lift)[2]];side.append(0.0 if len(st)!=1 else (0.06 if st[0]=='LegLeft' else -0.06))
        acc.append((vfun(t+dt)-vfun(t-dt))/(2*dt))
    side=crit_filter(side,dt,1.6,0.55);pitch_sig=crit_filter([lean_k*a for a in acc],dt,2.2,0.45)
    def pose(f):
        t=f/FPS;i=f+int(3*FPS);clear(ob);upd()
        v=vfun(t);root=FWD*xfun(t)
        lean=2.5*v+pitch_sig[i]
        tyaw=servo_track(torso_targets,t) if torso_targets else 0.0
        RM=set_body(Vector((side[i]*0.6,0,-crouch-0.012*v+dip[i])),-3*side[i]/0.06*0.4,side[i]*40,lean,root=root)
        rot_world(ob,'Torso','Z',tyaw);rot_world(ob,'Torso','X',0.4*pitch_sig[i]+dip[i]*-60)
        arms_base(t,gun_aim,anchor_lag=-8*v-0.8*pitch_sig[i]+dip[i]*120,sway=0)
        if extra: extra(t)
        upd()
        for l in ('LegLeft','LegRight'):
            p,pitch,planted=foot_pos(plans,l,t,Ts,lift);solve(LEGS[l],p,pitch=pitch);LAST_FEET[l]=(p,pitch)
    global FORCED
    FORCED=None;C=[]
    for f in range(n+1): pose(f);C.append(floor_fix())
    cyc=loop or name.endswith('Loop') or name in ('Walk_Patrol','Limp_Walk')
    S=smooth_corr(C,loop=cyc);new_action(name)
    for f in range(n+1):
        pose(f);FORCED=S[f];floor_fix()
        for l,(tg,pt) in LAST_FEET.items(): solve(LEGS[l],tg,pitch=pt)
        key_all(f)
    FORCED=None
def gesture(name,dur,fn):
    global FORCED
    n=int(round(dur*FPS));C=[]
    FORCED=None
    for f in range(n+1):
        t=f/FPS;clear(ob);upd();fn(t);C.append(floor_fix())
    S=smooth_corr(C);new_action(name)
    for f in range(n+1):
        t=f/FPS;clear(ob);upd();fn(t);FORCED=S[f];floor_fix()
        for l,(tg,pt) in LAST_FEET.items(): solve(LEGS[l],tg,pitch=pt)
        key_all(f)
    FORCED=None
def stand(feet=None):
    for l in ('LegLeft','LegRight'):
        o=(feet or {}).get(l,(0,0,0));tg=LEGS[l]['a']+Vector(o);LAST_FEET[l]=(tg,0.0);solve(LEGS[l],tg)
# --- idle: stillness, saccadic scans with servo settle, occasional recalibration tick
SCAN=[(0.3,0),(0.9,32),(1.9,32),(2.15,-18),(3.0,-18),(3.25,6),(4.1,6),(4.3,0)]
def idle(t):
    hum=0.0015*math.sin(2*math.pi*t*9)  # motor hum, sub-visible
    tick=spring_kick(t,2.15,0.012,hz=5,zeta=0.3)+spring_kick(t,3.25,-0.008,hz=5,zeta=0.3)
    set_body(Vector((0,0,-0.03+hum+tick)),0,0,0)
    rot_world(ob,'Torso','Z',servo_track(SCAN,t,hz=3.8,zeta=0.45));rot_world(ob,'Torso','X',servo_track([(1.9,3),(3.0,0)],t,3,0.5))
    arms_base(t,anchor_lag=servo_track([(2.15,-3),(3.3,0)],t,2.2,0.3))
    rot_world(ob,'Block','X',spring_kick(t,2.15,1.5,4,0.25));upd();stand()
# --- activation: powered down slump -> staged servo engagement
def activate(t):
    k1=spring_step(t,0.5,1.0,1.8,0.55)   # legs/hips
    k2=spring_step(t,1.1,1.0,2.4,0.4)    # torso
    k3=spring_step(t,1.6,1.0,3.0,0.35)   # arms
    k4=spring_step(t,2.2,1.0,4.0,0.3)    # sensor snap
    stutter=0.01*math.sin(2*math.pi*13*t)*(1 if 0.5<t<0.8 else 0)
    set_body(Vector((0,0.05*(1-k1),-0.03-0.22*(1-k1)+stutter)),0,4*(1-k1),14*(1-k1))
    rot_world(ob,'Torso','X',22*(1-k2));rot_world(ob,'Torso','Z',-10*(1-k2)+servo_track([(2.2,25),(2.7,0)],t,4,0.45))
    arms_base(t,anchor_lag=18*(1-k3));rot_world(ob,'RightUpperArm','X',14*(1-k3))
    rot_world(ob,'Block','X',spring_kick(t,1.1,3,3,0.3));upd();stand()
# --- anchor swing v2: short readable anticipation, explosive strike, long follow-through, servo recovery
def anchor_swing(t):
    a=snap(t/0.22,2.0) if t<0.22 else 1.0           # windup (0.22 s)
    s=snap((t-0.26)/0.12,4.0) if t>=0.26 else 0.0   # strike in 0.12 s
    rec=ss((t-0.75)/0.4) if t>=0.75 else 0.0
    ov=spring_kick(t,0.38,-14,2.8,0.35)             # follow-through overshoot past the target
    k=(1-rec)
    yawT=(22*a-58*s+ov)*k;armY=(-50*a-12*s)*k;armZ=(32*a-128*s+ov*1.6)*k
    hit=spring_kick(t,0.38,0.03,4,0.3)
    set_body(Vector((0,0.04*a-0.1*s*k,-0.05*a-0.03*s*k+hit)),yawT*0.45,0,-4*a+7*s*k)
    rot_world(ob,'Torso','Z',yawT);rot_world(ob,'LeftUpperArm','Y',armY);rot_world(ob,'LeftUpperArm','Z',armZ)
    rot_world(ob,*GUN_CLEAR);rot_world(ob,'RightUpperArm','X',-10*s*k);upd()
    u=clamp01((t-0.22)/0.14);ur=clamp01((t-0.8)/0.3);stand({'LegLeft':(0,-0.12*ss(u)*(1-ss(ur)),0.06*math.sin(math.pi*u)+0.05*math.sin(math.pi*ur))})
def anchor_slam(t):
    up=snap(t/0.35,2.2) if t<0.35 else 1.0
    dn=slam((t-0.42)/0.13,2.6) if t>=0.42 else 0.0
    rec=ss((t-0.95)/0.45) if t>=0.95 else 0.0;k=1-rec
    imp=spring_kick(t,0.55,-0.06,3.8,0.3)
    set_body(Vector((0,(0.05*up-0.16*dn)*k,(0.03*up-0.18*dn)*k+imp)),0,0,(-7*up+14*dn)*k)
    rot_world(ob,'Torso','X',(-12*up+20*dn)*k+imp*-80)
    rot_world(ob,'LeftUpperArm','X',(-150*up+125*dn)*k+spring_kick(t,0.55,8,3,0.3))
    rot_world(ob,*GUN_CLEAR);rot_world(ob,'Block','X',spring_kick(t,0.55,-4,3.2,0.25));upd()
    pr=clamp01((t-0.42)/0.13)*(1-rec);stand({'LegLeft':(0,-0.14*ss(clamp01((t-0.42)/0.13))*k,0.07*math.sin(math.pi*clamp01((t-0.42)/0.13))+0.06*math.sin(math.pi*rec))})
def gun_burst(t):
    raise_=snap(t/0.18,3.0) if t<0.18 else 1.0;low=ss((t-1.25)/0.3) if t>1.25 else 0.0;k=raise_*(1-low)
    shots=[0.32,0.47,0.62,0.77,0.92]
    rk=sum(spring_kick(t,s,1.0,6,0.35) for s in shots)
    set_body(Vector((0,0.012*rk*k,-0.035)),8*k,0,-1.2*rk*k)
    rot_world(ob,'Torso','Z',10*k);rot_world(ob,*GUN_CLEAR);rot_world(ob,'RightUpperArm','X',(-80+6*rk)*k)
    rot_world(ob,'LeftUpperArm','X',2*rk*k);upd();stand()
def hit_react(t,dirn=1):
    imp=spring_kick(t,0.04,1.0,2.4,0.32)
    jit=0.6*math.sin(2*math.pi*17*t)*math.exp(-6*t)
    set_body(Vector((0.05*imp*dirn,0.06*imp,-0.03-0.02*abs(imp))),-10*imp*dirn,-8*imp*dirn,-9*imp)
    rot_world(ob,'Torso','Z',-16*imp*dirn+jit);rot_world(ob,'Torso','X',-10*imp)
    arms_base(t,anchor_lag=10*imp);rot_world(ob,'Block','X',spring_kick(t,0.04,6,3,0.25));upd()
    u=clamp01((t-0.06)/0.2);stand({'LegRight':(0,0.10*ss(u),0.06*math.sin(math.pi*u))})
def collapse(t):
    # stage 1: knee lock + failed recalibration (twitches), stage 2: drop to one knee, stage 3: torso slump, rigid settle
    tw=sum(spring_kick(t,s,1,7,0.3) for s in (0.15,0.45,0.62))
    k1=slam((t-0.8)/0.25,2.2) if t>=0.8 else 0.0
    k1+=spring_kick(t,1.05,-0.25,3.2,0.35) if t>=1.05 else 0
    k2=spring_step(t,1.45,1.0,1.6,0.6)
    k3=spring_kick(t,2.1,0.4,3.5,0.3)
    set_body(Vector((-0.03*k1,0.06*k1,-0.03-0.24*k1-0.04*k2+0.02*k3+0.008*tw)),-6*k1+3*tw,8*k1,8*k1+20*k2)
    rot_world(ob,'Torso','X',10*k1+28*k2+4*k3);rot_world(ob,'Torso','Z',-8*k2+2*tw)
    rot_world(ob,*GUN_CLEAR);rot_world(ob,'RightUpperArm','X',-6*tw+30*k2);rot_world(ob,'LeftUpperArm','X',20*k2+6*k3)
    u=clamp01((t-0.78)/0.27);upd();stand({'LegRight':(0,0.42*ss(u),0.10*math.sin(math.pi*u)+0.08*ss(u))})
# ---------------- build ----------------
def v_const(v): return lambda t:v
def v_ramp(v0,v1,t0,t1,shape='snap'):
    def f(t):
        if t<=t0: return v0
        if t>=t1: return v1
        u=(t-t0)/(t1-t0);e=snap(u,2.5) if shape=='snap' else ss(u);return v0+(v1-v0)*e
    return f
gesture('Idle_Scan',4.6,idle)
gesture('Activate',3.2,activate)
locomotion('Walk_Patrol',72/30,v_const(0.85),cadence=60/36,lift=0.16,torso_targets=[(0.2,-8),(1.1,10),(1.9,0)])
locomotion('Charge_Start',1.0,v_ramp(0.0,3.2,0.18,0.55),cadence=60/14,lift=0.22,crouch=0.05,lean_k=0.03,t_first=0.22,
           extra=lambda t:rot_world(ob,'Torso','X',-6*snap(t/0.15)*(1-snap((t-0.18)/0.1))))
locomotion('Charge_Loop',28/30,v_const(3.2),cadence=60/14,lift=0.22,crouch=0.06)
locomotion('Brake_Stop',1.3,v_ramp(3.2,0.0,0.0,0.32,'snap'),cadence=60/14,lift=0.16,crouch=0.06,lean_k=0.05,stop_at=0.34,close_at=0.7,
           extra=lambda t:rot_world(ob,'Torso','X',spring_kick(t,0.3,10,2.4,0.35)))
locomotion('Limp_Walk',92/30,lambda t:0.55+0.25*max(0,math.sin(2*math.pi*t/(92/60))),cadence=60/46,lift=0.10,limp=True,
           extra=lambda t:rot_world(ob,'Torso','Z',2.5*math.sin(2*math.pi*13*t)*math.exp(-3*((t%0.77))) ))
gesture('Anchor_Swing',1.25,anchor_swing)
gesture('Anchor_Slam',1.5,anchor_slam)
gesture('Gun_Burst',1.65,gun_burst)
gesture('Hit_React_Left',1.1,lambda t:hit_react(t,1))
gesture('Hit_React_Right',1.1,lambda t:hit_react(t,-1))
gesture('Collapse',3.0,collapse)
for a in ACTS:
    ob.animation_data.action=None;tr=ob.animation_data.nla_tracks.new();tr.name=a.name;tr.strips.new(a.name,0,a);tr.mute=True
clear(ob);bpy.ops.wm.save_as_mainfile(filepath=out+'.blend');print("ANIM_OK",[a.name for a in ACTS])
