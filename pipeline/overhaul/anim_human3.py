"""Human locomotion overhaul (prototype). Re-uses the rig/IK helpers of anim_human2 and replaces the
sine-curve locomotion with a gait model:
 - feet planted by a step schedule (same code for loops, starts, stops) -> no foot slide by construction
 - centre of mass laterally follows the support foot through a non-causal smoothing (anticipatory weight shift)
 - forward speed varies inside the step (fast at heel strike, slow at mid-stance), vertical bob with 2nd harmonic
 - pelvis yaw / obliquity / tilt, trunk counter-rotation distributed over 3 spine bones with growing lag
 - head stabilised in world space, arm swing with successive lag shoulder -> elbow -> wrist, dominant-side asymmetry
 - lean driven by acceleration through an under-damped filter (start lean, brake, settle)
 - helper bones (forearm twist, elbow/knee volume) driven every frame
Usage: anim_human3.py rig_h.blend out landmarks.json style_id styles.json"""
import sys,os,math,json
_here=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,_here)
_src=open(os.path.join(_here,'anim_human2.py')).read();_head=_src.split("V=sp('speed')")[0]
exec(compile(_head,'anim_human2_head','exec'))
from helpers_drive import drive_helpers
_key_old=key_all
def key_all(f):
    drive_helpers(ob);upd();_key_old(f)
RNG=np.random.default_rng(int(sid)*7919+11)
VAR={'arm_L':1.0+0.08*RNG.random(),'arm_R':0.84+0.08*RNG.random(),'step_asym':0.02+0.02*RNG.random(),
     'ph_arm':0.03+0.02*RNG.random(),'yaw':4.0+1.5*RNG.random(),'roll':3.8+1.2*RNG.random(),'look':RNG.random()}
print('VAR',VAR)
def Rz(h): return Matrix.Rotation(math.radians(h),3,'Z')
def axw(h,a): return Rz(h)@Vector({'X':(1,0,0),'Y':(0,1,0),'Z':(0,0,1)}[a])
def softpos(x,p=1.6): return ((1+x)/2)**p           # smooth 0..1 version of max(0,x)
def gauss_smooth(x,sig,wrap):
    if sig<=0: return x.copy()
    r=int(3*sig)+1;k=np.exp(-0.5*(np.arange(-r,r+1)/sig)**2);k/=k.sum()
    if wrap:
        n=len(x)-1;core=x[:-1];xp=np.concatenate([core[-r:],core,core[:r]]) if r<=n else np.tile(core,3)[n-r:2*n+r]
        y=np.convolve(xp,k,'valid');return np.append(y,y[0])
    xp=np.pad(x,r,mode='edge');return np.convolve(xp,k,'valid')
def filt2(x,w,z,x0=None):
    """second-order filter (natural freq w rad/frame, damping z), causal"""
    y=np.zeros_like(x);p=x[0] if x0 is None else x0;v=0.0
    for i,xi in enumerate(x):
        a=w*w*(xi-p)-2*z*w*v;v+=a;p+=v;y[i]=p
    return y
# ---------------- legs with heading ----------------
def solve_leg_h(s,ankle_t,pitch,toe,h):
    hip=P[s+'UpperLeg'].head.copy()
    rh=REST[s+'UpperLeg'].translation;rk=REST[s+'LowerLeg'].translation;ra=REST[s+'Foot'].translation
    L1=(rk-rh).length;L2=(ra-rk).length;d=ankle_t-hip;D=min(d.length,(L1+L2)*0.9995);dn=d.normalized()
    fwd=Rz(h)@Vector((0,-1,0));fwd=(fwd-dn*dn.dot(fwd)).normalized()
    ca=max(-1,min(1,(L1*L1+D*D-L2*L2)/(2*L1*D)));ang=math.acos(ca)
    knee=hip+dn*(math.cos(ang)*L1)+fwd*(math.sin(ang)*L1);ank=hip+dn*D
    f0=Vector((0,-1,0));F0=frame_mat(rk-rh,f0);bend=knee-(hip+dn*dn.dot(knee-hip));b1=bend.normalized() if bend.length>1e-5 else fwd
    set_mat(s+'UpperLeg',Matrix.Translation(hip)@(frame_mat(knee-hip,b1)@F0.transposed()).to_4x4()@REST[s+'UpperLeg'].to_3x3().to_4x4())
    F0=frame_mat(ra-rk,f0);set_mat(s+'LowerLeg',Matrix.Translation(knee)@(frame_mat(ank-knee,b1)@F0.transposed()).to_4x4()@REST[s+'LowerLeg'].to_3x3().to_4x4())
    R=(Rz(h)@Matrix.Rotation(math.radians(pitch),3,'X')).to_4x4()
    set_mat(s+'Foot',Matrix.Translation(ank)@R@REST[s+'Foot'].to_3x3().to_4x4())
    th=P[s+'Toes'].head.copy();Rt=(Rz(h)@Matrix.Rotation(math.radians(pitch+toe),3,'X')).to_4x4() if False else (Rz(h)@Matrix.Rotation(math.radians(toe),3,'X')).to_4x4()
    set_mat(s+'Toes',Matrix.Translation(th)@Rt@REST[s+'Toes'].to_3x3().to_4x4())
def ankle_world(s,piv,pitch,h,plant):
    """plant = world xy of the foot's rest origin after translation (foot placed like at rest, rotated by h)"""
    A0,H0,B0=foot_points(s);P0=H0 if piv=='heel' else B0;pw=Vector((P0.x,P0.y,0 if piv=='heel' else P0.z))
    rel=Matrix.Rotation(math.radians(pitch),3,'X')@(A0-pw)
    return Vector((plant[0],plant[1],0))+Rz(h)@pw+Rz(h)@rel
STANCE_W=sp('stance')
def rest_xy(s):
    A0,_,_=foot_points(s);return Vector((A0.x*(STANCE_W-1),0,0))
# ---------------- gait / step schedule ----------------
def stance_pose(u,mode,k=1.0):
    if mode=='fwd':
        if u<0.13: return 'heel',lerp(-14*k,0,ss(u/0.13)),0
        if u<0.62: return 'heel',0,0
        q=lerp(0,32*k,ss((u-0.62)/0.38));return 'ball',q,-q
    if mode=='run':
        if u<0.15: q=lerp(5*k,0,ss(u/0.15));return 'ball',q,-q
        if u<0.52: return 'ball',0,0
        q=lerp(0,34*k,ss((u-0.52)/0.48));return 'ball',q,-q
    if mode=='turn':
        if u<0.75: return 'heel',0,0
        q=lerp(0,12*k,ss((u-0.75)/0.25));return 'ball',q,-q
    return 'heel',0,0
def plan_feet(n,COM,cycle,duty,f0,mode,full_step,lift_h,loop,heading=lambda f:0.0,skip=0.03,offL=0.0):
    """returns per-frame foot state {s:[(piv,pitch,toe,plant_xy,h,swing_u)]} and support signal"""
    sw=(1-duty)*cycle;st=cycle-sw;out={}
    for s,off in (('Left',offL),('Right',offL+cycle/2)):
        lands=[f0+off+k*cycle for k in range(-4,int(n/cycle)+6)]
        cur_pos=None;cur_land=None;events=[]  # (lift,land,from,to,k)
        for l in lands:
            lift=l-sw;tm=l+st/2
            tgt=COM(tm)+rest_xy(s);ht=heading(min(max(tm,0),n))
            if cur_pos is None: cur_pos=COM(lift-st/2)+rest_xy(s) if loop else COM(-1e9)+rest_xy(s);cur_h=heading(-1e9) if not loop else heading(0)
            if not loop and (tgt-cur_pos).length<skip and abs(ht-cur_h)<4: continue
            events.append((lift,l,cur_pos.copy(),tgt.copy(),cur_h,ht));cur_pos=tgt;cur_h=ht
        st_list=[]
        for f in range(n+1):
            prev=[e for e in events if e[1]<=f];nxt=[e for e in events if e[0]>f];cur=[e for e in events if e[0]<=f<e[1]]
            if cur:
                lift,l,a,b,ha,hb=cur[0];u=(f-lift)/(l-lift);step=(b-a).length;k=min(1,max(0.25,step/full_step))
                pv1,q1,o1=stance_pose(1.0,mode,k);pv0,q0,o0=stance_pose(0.0,mode,k)
                hor=ss(min(1,u/0.86));hh=lerp(ha,hb,ss(min(1,u/0.8)))
                A1=ankle_world(s,pv1,q1,ha,a);A2=ankle_world(s,pv0,q0,hb,b)
                pitch=lerp(q1,q0,ss(u));toe=lerp(o1,0,min(1,u*2.5)) if u<0.6 else lerp(0,o0,ss((u-0.6)/0.4))
                lh=lift_h*min(1,0.35+0.65*k)*math.sin(math.pi*min(1,u**0.85))**0.9
                st_list.append(('swing',A1.lerp(A2,hor)+Vector((0,0,lh)),pitch,toe,hh,u))
            else:
                land=prev[-1][1] if prev else None;pos=prev[-1][3] if prev else (events[0][2] if events else COM(0)+rest_xy(s))
                hh=prev[-1][5] if prev else (events[0][4] if events else heading(0))
                nl=nxt[0][0] if nxt else None
                step=(prev[-1][3]-prev[-1][2]).length if prev else full_step;k=min(1,max(0.25,step/full_step))
                if nl is not None:k2=min(1,max(0.25,(nxt[0][3]-nxt[0][2]).length/full_step));k=max(k,k2) if land is None else k
                if land is not None and nl is not None: u=(f-land)/(nl-land)
                elif land is None and nl is not None: u=max(0.3,1-(nl-f)/st)
                elif land is not None: u=min(0.5,(f-land)/st)
                else: u=0.5
                piv,q,o=stance_pose(u,mode,k)
                st_list.append(('stance',ankle_world(s,piv,q,hh,pos),q,o,hh,u))
        out[s]=st_list
    sup=np.zeros(n+1)
    for f in range(n+1):
        xs=[(out[s][f][1]) for s in ('Left','Right') if out[s][f][0]=='stance']
        if not xs: xs=[(out['Left'][f][1]+out['Right'][f][1])/2]
        c=sum(xs,Vector((0,0,0)))/len(xs);sup[f]=c.x
    return out,sup
# ---------------- body ----------------
def spine_lean(L,h):
    a=axw(0,'X');rot_world(ob,'Spine',a,L*0.5);rot_world(ob,'Chest',a,L*0.35);rot_world(ob,'Neck',a,-L*0.4);rot_world(ob,'Head',a,-L*0.3)
def arms_walk(phi,A,h,mode,elbase=16):
    for s,sg,ph in (('Left',1,0.0),('Right',-1,0.5)):
        amp=A*VAR['arm_'+s[0]]
        if mode=='run':
            y0=REST[s+'UpperArm'].translation.y;sz=REST[s+'UpperArm'].translation.z
            q=2*math.pi*(phi-ph-VAR['ph_arm']);sv=-math.cos(q)*sp('swing')*amp;fwd=softpos(-math.cos(q),1.3)*amp;bk=softpos(math.cos(q),1.3)*amp
            el=0.02*math.cos(q-0.6)
            solve_arm(s,(sg*(max(HIPW,TORW-0.02,0.21)+0.05+sp('arm_out',0.0)-0.07*fwd+0.04*bk),y0-0.06-0.25*fwd+0.17*bk,sz-0.30+0.10*fwd+0.03*bk+el),(0,-0.8,0.5),(-sg,0,0),(sg*0.3,0.6,-1),bone='Chest')
            curl(ob,s,HA['grip']*0.75);continue
        q=2*math.pi*(phi-ph-VAR['ph_arm']);sw=sp('swing')*17*amp*(math.cos(q)+0.12*math.cos(2*q+0.8))
        rot_world(ob,s+'Shoulder',axw(0,'X'),2.5*amp*math.cos(q+0.25))
        rot_world(ob,s+'UpperArm',axw(0,'Y'),sg*(64-2.0*amp*softpos(math.cos(q))));rot_world(ob,s+'UpperArm',axw(0,'X'),sw)
        elb=elbase+15*amp*softpos(-math.cos(q-2*math.pi*0.07))
        rot_world(ob,s+'LowerArm',axw(0,'Z'),-sg*elb)
        rot_world(ob,s+'Hand',axw(0,'Y'),sg*6);rot_world(ob,s+'Hand',axw(0,'X'),5*amp*math.cos(q-2*math.pi*0.13))
        curl(ob,s,HA['relaxed']*(1.0+0.08*math.cos(q-1.0)))
def body_frame(c,h,hz,lat,yaw,roll,tilt,lean,phi,A,mode,crouch=0.0,lags=(0.02,0.04,0.06),head_extra=(0,0),arm_mode=None,yaw_fn=None):
    side=axw(h,'X')
    set_hips(side*lat+Vector((0,0,hz)),h+yaw,roll,tilt,c)
    spine_lean(sp('lean',2)+lean,h)
    # trunk counter-rotation, growing lag up the spine
    for b,w,lg in (('Spine',0.45,lags[0]),('Chest',0.35,lags[1]),('UpperChest',0.2,lags[2])):
        rot_world(ob,b,axw(0,'Z'),-1.7*w*yaw_fn(phi-lg))
        pass
    rot_world(ob,'Chest',axw(0,'Y'),-0.5*roll)
    # head: stabilised (cancels most of thorax yaw and pelvis tilt) + small natural nod
    thor=yaw_fn(phi)-1.7*yaw_fn(phi-lags[1])
    rot_world(ob,'Neck',axw(0,'Z'),-0.45*thor+0.4*head_extra[0]);rot_world(ob,'Head',axw(0,'Z'),-0.4*thor+0.6*head_extra[0])
    rot_world(ob,'Head',axw(0,'X'),-0.7*tilt+0.6*A*math.cos(4*math.pi*(phi-0.12))+head_extra[1])
    rot_world(ob,'Head',axw(0,'Y'),-0.6*roll)
    upd();arms_walk(phi,A,h,arm_mode or mode)
def build_gait(name,n,cycle,duty,full_step,lift_h,bob,vfun,mode,loop,lean0=0.0,f0=0.0,heading=lambda f:0.0,speedmod=0.08,
               arm_mode=None,crouch=0.0,acc_lean=5.0,offL=0.0):
    act=new_action(name)
    # COM along -Y (forward). vfun(f): m/frame (mean); intra-step modulation added
    fine=np.linspace(-6*cycle,n+6*cycle,int((n+12*cycle)*20)+1)
    vb=np.array([vfun(min(max(x,0),n)) for x in fine]);vmax=max(1e-6,max(vfun(f) for f in range(n+1)))
    ph=(fine-f0)/cycle;v=vb*(1+speedmod*np.cos(4*math.pi*ph))
    if not loop: v[fine<0]=vb[fine<0]*(1+speedmod*np.cos(4*math.pi*ph[fine<0]))
    dx=np.gradient(fine);pos=np.cumsum(v*dx);pos-=np.interp(0,fine,pos)
    if loop:
        D=float(np.interp(n,fine,pos))
        def COM(f):
            k=math.floor(f/n);r=f-k*n;return Vector((0,-(k*D+float(np.interp(r,fine,pos))),0))
    else:
        def COM(f): return Vector((0,-float(np.interp(f,fine,pos)),0))
    feet,sup=plan_feet(n,COM,cycle,duty,f0,mode if mode!='run' else 'run',full_step,lift_h,loop,heading,offL=offL)
    lat=0.30*gauss_smooth(sup,cycle*0.09,loop);lat=np.roll(lat,-2) if not loop else np.append(np.roll(lat[:-1],-2),np.roll(lat[:-1],-2)[0])
    A=np.array([vfun(f)/vmax for f in range(n+1)])
    acc=np.gradient(np.array([vfun(f) for f in range(n+1)]))*30*30   # m/s^2
    leanf=filt2(acc_lean*acc,0.16,0.45) if not loop else np.zeros(n+1)
    Aarm=filt2(A,0.12,0.55,x0=A[0]) if not loop else A
    yaw_fn=lambda p: VAR['yaw']*(1.4 if mode=='run' else 1.0)*(-math.cos(2*math.pi*(p-0.02))-0.1*math.cos(4*math.pi*p+0.5))
    for f in range(n+1):
        clear(ob);upd();phi=(f-f0)/cycle;a=A[f];h=heading(f)
        lo=duty/2 if mode=='run' else 0.06
        hz=-crouch-(0.02 if mode!='run' else 0.04)-a*bob*sp('bounce')*(math.cos(4*math.pi*(phi-lo))+0.22*math.cos(8*math.pi*(phi-lo)))
        hz-=VAR['step_asym']*bob*a*math.cos(2*math.pi*(phi-lo))
        roll=-a*VAR['roll']*(1.1 if mode=='run' else 1.0)*math.sin(2*math.pi*(phi+0.08))
        tilt=a*(2.2 if mode=='run' else 1.2)*math.cos(4*math.pi*(phi-0.1))
        body_frame(COM(f),h,hz,float(lat[f]),a*yaw_fn(phi),roll,tilt,lean0*a+float(leanf[f]),phi,float(Aarm[f]),mode,crouch,
                   arm_mode=arm_mode,yaw_fn=lambda p,a=a:a*yaw_fn(p))
        upd()
        for s in ('Left','Right'):
            kind,anc,pitch,toe,hh,u=feet[s][f];solve_leg_h(s,anc,pitch,toe,hh)
        key_all(f)
    return feet
# ---------------- idle ----------------
def build_idle3(name,n=240):
    act=new_action(name)
    for f in range(n+1):
        t=f/n;clear(ob);upd()
        w=math.tanh(2.6*math.sin(2*math.pi*(t+0.1)))/math.tanh(2.6)        # +1 weight on right, -1 on left
        br=math.sin(2*math.pi*2*t)+0.25*math.sin(2*math.pi*4*t+0.9)         # 2 breaths in 8 s
        lat=-0.028*w;yaw=2.0*w;roll=2.6*w
        set_hips(Vector((lat,0.004*math.sin(2*math.pi*t),-0.016-0.004*abs(w)+0.0015*br)),yaw,roll,0.8*math.sin(2*math.pi*t*2),Vector((0,0,0)))
        spine_base(0);rot_world(ob,'Chest','Y',-1.6*w);rot_world(ob,'UpperChest','Y',-0.8*w);rot_world(ob,'Spine','Z',-1.4*w)
        rot_world(ob,'Chest','X',-1.1*br);rot_world(ob,'UpperChest','X',-0.5*br)
        g1=math.exp(-((t-0.32)/0.07)**2);g2=math.exp(-((t-0.78)/0.05)**2);dn=math.exp(-((t-0.55)/0.06)**2)
        look=(22 if VAR['look']>0.5 else -22)*g1-12*math.copysign(1,(VAR['look']-0.5))*g2
        rot_world(ob,'Neck','Z',0.35*look+1.5*math.sin(2*math.pi*t+1.0));rot_world(ob,'Head','Z',0.65*look+2*math.sin(2*math.pi*t+1.3))
        rot_world(ob,'Head','X',-8*dn+0.6*br);rot_world(ob,'Head','Y',1.2*w)
        for s,sg in (('Left',1),('Right',-1)):
            rot_world(ob,s+'Shoulder','Z',-sg*0.0);rot_world(ob,s+'Shoulder','X',0.8*br)
            rot_world(ob,s+'UpperArm','Y',sg*(63-0.8*br));rot_world(ob,s+'UpperArm','Z',-sg*6)
            rot_world(ob,s+'UpperArm','X',1.8*math.sin(2*math.pi*t-0.6+(0 if s=='Left' else 1.2))+0.8*math.sin(2*math.pi*3*t+sg))
            rot_world(ob,s+'LowerArm','Z',-sg*(14+1.5*br+2*math.sin(2*math.pi*t+sg)));rot_world(ob,s+'Hand','Y',sg*8);rot_world(ob,s+'Hand','X',2*math.sin(2*math.pi*t+2))
            curl(ob,s,HA['relaxed']*(1+0.15*math.sin(2*math.pi*t+(0.5 if s=='Left' else 2.5))))
        upd()
        for s in ('Left','Right'):
            A0,H0,B0=foot_points(s);solve_leg(s,A0+Vector((A0.x*(sp('stance')-1),0,0)),0,0)
        key_all(f)
# ---------------- turn in place ----------------
def build_turn(name,deg,n=44):
    act=new_action(name);sg=1 if deg>0 else -1
    T0,T1=5,34
    def H(f): return deg*ss((f-T0)/(T1-T0))
    lead=[s for s in ('Left','Right')] if deg>0 else ['Right','Left']
    steps=[(lead[0],6,16,0.5),(lead[1],15,26,1.0),(lead[0],25,35,1.0)]
    # foot states
    state={s:[] for s in ('Left','Right')}
    for s in ('Left','Right'):
        my=[e for e in steps if e[0]==s];prev_h=0.0
        for f in range(n+1):
            cur=[e for e in my if e[1]<=f<e[2]];done=[e for e in my if e[2]<=f];nxt=[e for e in my if e[1]>f]
            hp=done[-1][3]*deg if done else 0.0
            if cur:
                _,a,b,fr=cur[0];u=(f-a)/(b-a);ha=done[-1][3]*deg if done else 0.0;hb=fr*deg
                h=lerp(ha,hb,ss(min(1,u/0.85)));z=0.05*math.sin(math.pi*u)**0.9
                p=Rz(h)@(foot_points(s)[0]+rest_xy(s))
                q=lerp(10,0,ss(u));state[s].append((p+Vector((0,0,z)),q*0 ,0,h,'swing'))
            else:
                h=hp;nl=nxt[0][1] if nxt else None;u=max(0.0,1-(nl-f)/8) if nl is not None else 0.0
                q=10*ss(u);piv='ball' if q>0.5 else 'heel'
                anc=ankle_world(s,piv,q,h,(0,0)) if piv=='ball' else Rz(h)@(foot_points(s)[0]+rest_xy(s))
                if piv=='ball':
                    A0,H0,B0=foot_points(s);pw=Vector((B0.x+rest_xy(s).x,B0.y,B0.z));anc=Rz(h)@pw+Rz(h)@(Matrix.Rotation(math.radians(q),3,'X')@(A0-Vector((B0.x,B0.y,B0.z))))
                state[s].append((anc,q,-q,h,'stance'))
    # support signal for lateral weight shift (non-causal)
    sup=np.zeros(n+1)
    for f in range(n+1):
        xs=[state[s][f][0] for s in ('Left','Right') if state[s][f][4]=='stance'] or [state['Left'][f][0]]
        c=sum(xs,Vector((0,0,0)))/len(xs);sup[f]=c.x
    sup2=np.zeros(n+1)
    for f in range(n+1):
        h=H(f);c=Rz(-h)@Vector((sup[f],0,0));xs=[Rz(-h)@state[s][f][0] for s in ('Left','Right') if state[s][f][4]=='stance'] or [Rz(-h)@state['Left'][f][0]]
        sup2[f]=sum(x.x for x in xs)/len(xs)
    lat=0.35*gauss_smooth(sup2,2.5,False);lat=np.roll(lat,-2);lat[-2:]=lat[-3]
    om=np.gradient(np.array([H(f) for f in range(n+1)]))
    for f in range(n+1):
        clear(ob);upd();h=H(f);hd=H(min(n,f+4))-h;hc=H(min(n,f+2))-h
        a=min(1.0,abs(om[f])/4.0)
        set_hips(axw(h,'X')*float(lat[f])+Vector((0,0,-0.02-0.012*a)),h,-1.5*sg*a,0.6*a,Vector((0,0,0)))
        spine_lean(sp('lean',2)+1.5*a,h)
        rot_world(ob,'Chest',axw(0,'Z'),0.8*hc);rot_world(ob,'UpperChest',axw(0,'Z'),0.4*hc)
        rot_world(ob,'Neck',axw(0,'Z'),0.45*hd);rot_world(ob,'Head',axw(0,'Z'),0.75*hd)
        lag=om[max(0,f-3)]
        for s,sgn in (('Left',1),('Right',-1)):
            rot_world(ob,s+'UpperArm',axw(0,'Y'),sgn*(63-3*a));rot_world(ob,s+'UpperArm',axw(0,'Z'),-1.6*lag)
            rot_world(ob,s+'UpperArm',axw(0,'X'),4*a*sgn*sg)
            rot_world(ob,s+'LowerArm',axw(0,'Z'),-sgn*(16+6*a));rot_world(ob,s+'Hand',axw(0,'Y'),sgn*7);curl(ob,s,HA['relaxed'])
        upd()
        for s in ('Left','Right'):
            anc,q,o,hh,kind=state[s][f];solve_leg_h(s,anc,q,o,hh)
        key_all(f)
# shotgun low-ready: with the forearm twist bone the distal forearm no longer collapses, so it reached the chest;
# carry the gun 4 cm further out and 3 cm forward in the idle pose
_shotgun_old=shotgun
def shotgun(t,mode):
    if mode!='idle': return _shotgun_old(t,mode)
    global gun_frame
    _gf=gun_frame
    def gun_frame(pos_rest,**kw): return _gf((pos_rest[0]-0.04,pos_rest[1]-0.03,pos_rest[2]),**kw)
    try: return _shotgun_old(t,mode)
    finally: gun_frame=_gf
# ---------------- build ----------------
V=sp('speed');S=sp('stride')
LEGLEN=hips0.z-0.5*(Vector(lm['Left']['ankle']).z+Vector(lm['Right']['ankle']).z);CR=min(0.30,0.36*LEGLEN);print('LEGLEN',LEGLEN,'CR',CR)
WC=round(32/V);WS=1.30*S;vW=WS/WC          # walk cycle frames, stride (m per cycle), m/frame
RC=round(20/V);RS=2.0*S;vR=RS/RC
build_idle3('Idle')
build_gait('Walk',WC,WC,0.6,WS/2,0.085,0.020,lambda f:vW,'fwd',True)
build_gait('Run',RC,RC,0.34,RS/2,0.20,0.032,lambda f:vR,'run',True,lean0=10,speedmod=0.05)
# start: 0.35 s still, weight shift, then accelerate; ends on a left heel strike at walk speed (joins Walk frame 0)
NST=3*WC+8
def v_start(f): return vW*ss((f-8)/(1.25*WC))
build_gait('Walk_Start',NST,WC,0.6,WS/2,0.085,0.020,v_start,'fwd',False,f0=NST,acc_lean=4.0)
# stop: starts on a left heel strike at walk speed (joins Walk end), brakes over ~1.4 steps, settles
NSP=2*WC+30
def v_stop(f): return vW*(1-ss(f/(1.15*WC)))
build_gait('Walk_Stop',NSP,WC,0.6,WS/2,0.085,0.020,v_stop,'fwd',False,f0=0,acc_lean=4.0)
build_turn('Turn_Left_90',90);build_turn('Turn_Right_90',-90)
# remaining clips from the previous set, now with the helper bones driven
build_loco('Walk_Back',(0,1),round(36/V),1.00*S,0.62,0.07,0.014,lean=2,arm='walk')
build_loco('Strafe_Left',(1,0),round(30/V),0.32*S,0.62,0.06,0.012,arm='walk',heel_toe=False,width=0.5)
build_loco('Strafe_Right',(-1,0),round(30/V),0.32*S,0.62,0.06,0.012,arm='walk',heel_toe=False,width=0.5)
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
