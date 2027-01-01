"""Humano 01 — arms rebuilt with anatomical forward kinematics, on the corrected skeleton.
Every arm pose is defined by anatomical angles in the chest frame:
  shoulder flexion (+ forward), abduction (+ out), humeral rotation (+ internal), elbow flexion,
  forearm pronation (+ palm turns back), wrist flexion and deviation, clavicle protraction / elevation.
Abduction is not a fixed number: each frame it is the smallest value that keeps the upper arm, elbow,
forearm and hand outside the torso and pelvis (measured on the real mesh), then smoothed over time.
The run, walk, idle, start, stop and turns use arm key poses per gait phase (hand-set, from running and
walking biomechanics), interpolated with a periodic spline. Legs keep the planned-step model of anim_human3.
Usage: anim_human4.py rig_fix.blend out landmarks.json style_id styles.json"""
import sys,os,math,json
_here=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,_here)
_src3=open(os.path.join(_here,'anim_human3.py')).read();_head3=_src3.split("# ---------------- build ----------------")[0]
exec(compile(_head3,'anim_human3_head','exec'))
from mathutils import Quaternion
FW=Vector((0,-1,0))
# ---------- torso / pelvis clearance fields from the rest mesh ----------
_names=[g.name for g in _me.vertex_groups];_W=np.zeros((len(_v),len(_names)))
for v in _me.data.vertices:
    for g in v.groups: _W[v.index,g.group]=g.weight
def _wsum(*bs): return sum(_W[:,_names.index(b)] for b in bs if b in _names)
def _field(mask,cell=0.02):
    pts=_v[mask];F={}
    for p in pts:
        k=(int(math.floor(p[2]/cell)),int(math.floor(p[1]/cell)));F[k]=max(F.get(k,0.0),abs(p[0]))
    return F,cell
F_CHEST=_field((_wsum('Spine','Chest','UpperChest')>0.5))
F_HIPS=_field((_wsum('Hips')>0.5)|((_wsum('LeftUpperLeg','RightUpperLeg')>0.5)&(_v[:,2]>0.62)))
def hw(F,z,y,r):
    D,c=F;best=0.0;n=int(math.ceil(r/c))+1
    for iz in range(int(math.floor(z/c))-n,int(math.floor(z/c))+n+1):
        for iy in range(int(math.floor(y/c))-n,int(math.floor(y/c))+n+1):
            v=D.get((iz,iy))
            if v is not None and v>best: best=v
    return best
def to_rest(bone,p): return REST[bone]@P[bone].matrix.inverted()@p
# ---------- anatomical arm ----------
def rotv(v,axis,deg): return Quaternion(axis.normalized(),math.radians(deg))@v
L_UA={s:(REST[s+'LowerArm'].translation-REST[s+'UpperArm'].translation).length for s in ('Left','Right')}
L_FA={s:(REST[s+'Hand'].translation-REST[s+'LowerArm'].translation).length for s in ('Left','Right')}
def rest_frame(n):
    Yr=(REST[n].to_3x3()@Vector((0,1,0))).normalized();Hr=Yr.cross(FW).normalized();return Yr,Hr
RF={n:rest_frame(n) for s in ('Left','Right') for n in (s+'UpperArm',s+'LowerArm',s+'Hand')}
def set_bone(n,head,Y,H):
    Yr,Hr=RF[n];R=frame_mat(Y,H)@frame_mat(Yr,Hr).transposed()
    set_mat(n,Matrix.Translation(head)@R.to_4x4()@REST[n].to_3x3().to_4x4())
HR_SIGN={'Left':1,'Right':1};PR_SIGN={'Left':1,'Right':1};CL_SIGN={'Left':1,'Right':1}
def arm_geometry(s,Rc,sh,flex,abd,hrot,elbow,pron=0.0,wflex=0.0,wdev=0.0):
    sg=1 if s=='Left' else -1
    d=Matrix.Rotation(math.radians(-flex),3,'X')@Matrix.Rotation(math.radians(-sg*abd),3,'Y')@Vector((0,0,-1))
    h=d.cross(FW)
    if h.length<1e-4: h=Vector((-sg,0,0))
    h.normalize()
    # keep the forearm in a near-sagittal plane: abducting the upper arm tilts the elbow hinge, which would send a flexed
    # forearm across the body; compensate with external humeral rotation proportional to abduction and elbow flexion
    hr_eff=hrot-0.75*abd*min(1.0,elbow/90.0)
    h=rotv(h,d,HR_SIGN[s]*hr_eff)
    e=rotv(d,h,elbow);g=e.cross(h).normalized()
    Q=Quaternion(e,math.radians(PR_SIGN[s]*pron))@Quaternion(g,math.radians(wflex))@Quaternion(h,math.radians(wdev))
    hd_=Q@e;hh=Q@h
    dW,hW,eW,hdW,hhW=[(Rc@x).normalized() for x in (d,h,e,hd_,hh)]
    el=sh+dW*L_UA[s];wr=el+eW*L_FA[s]
    return dict(d=dW,h=hW,e=eW,hd=hdW,hh=hhW,el=el,wr=wr)
def chest_R(): return (P['UpperChest'].matrix.to_3x3()@REST['UpperChest'].to_3x3().inverted()).normalized()
def penetration(s,G,sh):
    sg=1 if s=='Left' else -1;worst=-1.0
    # near the armpit the upper arm rests against the torso in any lowered pose (soft contact, hidden): only the lower half of
    # the upper arm, the elbow, forearm and hand must clear the torso and pelvis
    samples=[(sh.lerp(G['el'],t),0.04) for t in (0.6,0.85)]+[(G['el'],0.04),(G['el'].lerp(G['wr'],0.5),0.035),(G['wr'],0.03),(G['wr']+G['hd']*0.07,0.028)]
    for p,r in samples:
        for bone,F in (('UpperChest',F_CHEST),('Hips',F_HIPS)):
            q=to_rest(bone,p)
            if sg*q.x<0: continue
            pen=hw(F,q.z,q.y,r)+r-abs(q.x)
            if pen>worst: worst=pen
    return worst
def needed_abd(s,Rc,sh,prm,lo=0.0,hi=42.0):
    """smallest abduction that clears the body; when the hand would touch the chest in the forward swing, first try
    less internal rotation of the humerus (hand stays further out in front) before opening the elbow sideways"""
    a=lo
    while a<hi:
        for dh in (0,-6,-12):
            G=arm_geometry(s,Rc,sh,prm['flex'],a,prm['hrot']+dh,prm['elbow'],prm.get('pron',0),prm.get('wflex',0),prm.get('wdev',0))
            if penetration(s,G,sh)<=0:
                prm['_hrot_fix']=dh;return a
        a+=1.0
    prm['_hrot_fix']=0;return hi
def pose_arm(s,prm,abd):
    sg=1 if s=='Left' else -1
    rot_world(ob,s+'Shoulder','Z',CL_SIGN[s]*sg*prm.get('clav_pro',0.0));rot_world(ob,s+'Shoulder',Vector((0,1,0)),-sg*prm.get('clav_up',0.0));upd()
    Rc=chest_R();sh=P[s+'UpperArm'].head.copy()
    G=arm_geometry(s,Rc,sh,prm['flex'],abd,prm['hrot'],prm['elbow'],prm.get('pron',0),prm.get('wflex',0),prm.get('wdev',0))
    set_bone(s+'UpperArm',sh,G['d'],G['h']);set_bone(s+'LowerArm',G['el'],G['e'],G['h']);set_bone(s+'Hand',G['wr'],G['hd'],G['hh'])
    curl(ob,s,prm.get('curl',HA['relaxed']))
    return G
def calibrate_signs():
    """one-off numerical check of rotation signs (internal rotation moves the hand medially, pronation turns the palm back,
    clavicle protraction moves the shoulder forward)"""
    clear(ob);upd();Rc=chest_R()
    for s,sg in (('Left',1),('Right',-1)):
        sh=P[s+'UpperArm'].head.copy()
        a=arm_geometry(s,Rc,sh,30,10,0,90);b=arm_geometry(s,Rc,sh,30,10,15,90)
        if sg*b['wr'].x>sg*a['wr'].x: HR_SIGN[s]=-1
        a=arm_geometry(s,Rc,sh,0,10,0,10,pron=0);b=arm_geometry(s,Rc,sh,0,10,0,10,pron=30)
        pa=a['hh'];pb=b['hh']   # hinge carried by the hand; with palm medial the hinge points laterally, pronation swings it back
        if (pb.y-pa.y)<0: PR_SIGN[s]=-1
        clear(ob);rot_world(ob,s+'Shoulder','Z',sg*5);upd();p1=P[s+'UpperArm'].head.copy();clear(ob);upd();p0=P[s+'UpperArm'].head.copy()
        if p1.y>p0.y: CL_SIGN[s]=-1
    clear(ob);upd();print('SIGNS',HR_SIGN,PR_SIGN,CL_SIGN)
calibrate_signs()
# ---------- arm key poses per gait phase (left arm; right arm uses phase + 0.5) ----------
def cr_periodic(keys,phi):
    """periodic Catmull-Rom through (phase, value) keys"""
    ks=sorted(keys);n=len(ks);phi%=1.0
    for i in range(n):
        p1,v1=ks[i];p2,v2=ks[(i+1)%n];p2=p2+(1 if i==n-1 else 0)
        pp=phi if phi>=p1 else phi+1
        if p1<=pp<=p2:
            p0,v0=ks[i-1];p0=p0-(1 if i==0 else 0);p3,v3=ks[(i+2)%n];p3=p3+(1 if i+2>=n else 0)
            t=(pp-p1)/(p2-p1)
            m1=(v2-v0)/(p2-p0)*(p2-p1);m2=(v3-v1)/(p3-p1)*(p2-p1)
            t2,t3=t*t,t*t*t
            return (2*t3-3*t2+1)*v1+(t3-2*t2+t)*m1+(-2*t3+3*t2)*v2+(t3-t2)*m2
    return ks[0][1]
# RUN: at the left foot contact (phase 0) the left arm is fully back and the right arm fully forward.
# Forward swing: shoulder ~+35 deg, elbow closes to ~100 deg, the hand comes to chest height near the midline.
# Back swing: shoulder ~-40 deg, elbow opens to ~75 deg, the hand passes beside the hip.
RUN_KEYS={'flex':[(0.02,-40),(0.16,-24),(0.30,6),(0.44,34),(0.53,42),(0.66,26),(0.80,-8),(0.92,-34)],
          'elbow':[(0.02,74),(0.18,78),(0.34,88),(0.50,100),(0.60,102),(0.74,94),(0.88,82)],
          'hrot':[(0.02,0),(0.30,4),(0.53,8),(0.80,4)],
          'pron':[(0.02,8),(0.53,-4)],
          'wflex':[(0.05,4),(0.40,-6),(0.60,-2),(0.85,6)],
          'clav_pro':[(0.02,-5),(0.53,6)],'clav_up':[(0.02,0),(0.53,2.5)]}
WALK_KEYS={'flex':[(0.03,-17),(0.20,-9),(0.36,4),(0.53,15),(0.70,8),(0.86,-8)],
           'elbow':[(0.03,12),(0.25,14),(0.45,22),(0.57,27),(0.75,20),(0.92,13)],
           'hrot':[(0.03,4),(0.53,9)],'pron':[(0.03,22),(0.53,14)],'wflex':[(0.05,6),(0.55,-3)],
           'clav_pro':[(0.03,-2.5),(0.53,3)],'clav_up':[(0.0,0),(0.5,0.5)]}
def keys_at(K,phi,A=1.0,neutral=None):
    out={k:cr_periodic(v,phi) for k,v in K.items()}
    if neutral is not None:
        for k in out: out[k]=neutral.get(k,0.0)+(out[k]-neutral.get(k,0.0))*A
    return out
NEUTRAL={'flex':0.0,'elbow':13.0,'hrot':5.0,'pron':20.0,'wflex':4.0,'clav_pro':0.0,'clav_up':0.0}
def arm_params(mode,phi,A):
    if mode=='run':
        L=keys_at(RUN_KEYS,phi,A,NEUTRAL);R=keys_at(RUN_KEYS,phi+0.5,A,NEUTRAL);c=HA['grip']*0.55
    else:
        L=keys_at(WALK_KEYS,phi,A,NEUTRAL);R=keys_at(WALK_KEYS,phi+0.5,A,NEUTRAL);c=HA['relaxed']
    L['curl']=c;R['curl']=c
    # dominant right arm a bit quieter
    for k in ('flex',):
        R[k]*=0.9
    return {'Left':L,'Right':R}
# ---------- body + arms (two passes: abduction needed, then smoothed) ----------
def body_core(c,h,hz,lat,yaw,roll,tilt,lean,phi,A,counter,yaw_fn,lags=(0.02,0.04,0.06),head_extra=(0,0)):
    side=axw(h,'X')
    set_hips(side*lat+Vector((0,0,hz)),h+yaw,roll,tilt,c)
    spine_lean(sp('lean',2)+lean,h)
    for b,w,lg in (('Spine',0.45,lags[0]),('Chest',0.35,lags[1]),('UpperChest',0.2,lags[2])):
        rot_world(ob,b,'Z',-counter*w*yaw_fn(phi-lg))
    rot_world(ob,'Chest','Y',-0.5*roll)
    thor=yaw_fn(phi)-counter*yaw_fn(phi-lags[1])
    rot_world(ob,'Neck','Z',-0.45*thor+0.4*head_extra[0]);rot_world(ob,'Head','Z',-0.4*thor+0.6*head_extra[0])
    rot_world(ob,'Head','X',-0.7*tilt+0.6*A*math.cos(4*math.pi*(phi-0.12))+head_extra[1])
    rot_world(ob,'Head','Y',-0.6*roll);upd()
def smooth_abd(arr,loop,sig=2.0):
    a=np.array(arr,float);n=len(a);m=a.copy()
    for i in range(n):  # running max over +-3 frames so the smoothed curve stays above every need
        idx=[(i+k)%(n-1 if loop else n) if loop else min(max(i+k,0),n-1) for k in range(-1,2)];m[i]=max(a[j] for j in idx)
    return gauss_smooth(m,sig,loop)
def build_gait4(name,n,cycle,duty,full_step,lift_h,bob,vfun,mode,loop,lean0=0.0,f0=0.0,heading=lambda f:0.0,speedmod=0.08,acc_lean=5.0,offL=0.0):
    act=new_action(name)
    fine=np.linspace(-6*cycle,n+6*cycle,int((n+12*cycle)*20)+1)
    vb=np.array([vfun(min(max(x,0),n)) for x in fine]);vmax=max(1e-6,max(vfun(f) for f in range(n+1)))
    ph=(fine-f0)/cycle;v=vb*(1+speedmod*np.cos(4*math.pi*ph))
    dx=np.gradient(fine);pos=np.cumsum(v*dx);pos-=np.interp(0,fine,pos)
    if loop:
        D=float(np.interp(n,fine,pos))
        def COM(f):
            k=math.floor(f/n);r=f-k*n;return Vector((0,-(k*D+float(np.interp(r,fine,pos))),0))
    else:
        def COM(f): return Vector((0,-float(np.interp(f,fine,pos)),0))
    feet,sup=plan_feet(n,COM,cycle,duty,f0,mode,full_step,lift_h,loop,heading,offL=offL)
    lat=0.30*gauss_smooth(sup,cycle*0.09,loop);lat=np.roll(lat,-2) if not loop else np.append(np.roll(lat[:-1],-2),np.roll(lat[:-1],-2)[0])
    A=np.array([vfun(f)/vmax for f in range(n+1)])
    acc=np.gradient(np.array([vfun(f) for f in range(n+1)]))*30*30
    leanf=filt2(acc_lean*acc,0.16,0.45) if not loop else np.zeros(n+1)
    Aarm=filt2(A,0.12,0.55,x0=A[0]) if not loop else A
    counter=2.6 if mode=='run' else 1.9
    yaw_fn0=lambda p: VAR['yaw']*(1.4 if mode=='run' else 1.0)*(-math.cos(2*math.pi*(p-0.02))-0.1*math.cos(4*math.pi*p+0.5))
    arm_mode='run' if mode=='run' else 'walk'
    def pose_body(f):
        clear(ob);upd();phi=(f-f0)/cycle;a=A[f];h=heading(f)
        lo=duty/2 if mode=='run' else 0.06
        hz=-(0.02 if mode!='run' else 0.04)-a*bob*sp('bounce')*(math.cos(4*math.pi*(phi-lo))+0.22*math.cos(8*math.pi*(phi-lo)))-VAR['step_asym']*bob*a*math.cos(2*math.pi*(phi-lo))
        roll=-a*VAR['roll']*(1.1 if mode=='run' else 1.0)*math.sin(2*math.pi*(phi+0.08))
        tilt=a*(2.2 if mode=='run' else 1.2)*math.cos(4*math.pi*(phi-0.1))
        body_core(COM(f),h,hz,float(lat[f]),a*yaw_fn0(phi),roll,tilt,lean0*a+float(leanf[f]),phi,float(Aarm[f]),counter,lambda p,a=a:a*yaw_fn0(p))
        return phi
    need={'Left':[],'Right':[]};HFIX={'Left':[],'Right':[]}
    for f in range(n+1):
        phi=pose_body(f);prm=arm_params(arm_mode,phi,float(Aarm[f]))
        for s in ('Left','Right'):
            sg=1 if s=='Left' else -1
            rot_world(ob,s+'Shoulder','Z',CL_SIGN[s]*sg*prm[s].get('clav_pro',0.0));upd()
            need[s].append(needed_abd(s,chest_R(),P[s+'UpperArm'].head.copy(),prm[s],lo=4.0));HFIX[s].append(prm[s]['_hrot_fix'])
    ABD={s:smooth_abd(need[s],loop,1.5) for s in need}
    NEED_LOG[name]={s:[round(x,1) for x in need[s]] for s in need}
    HF={s:gauss_smooth(np.minimum.accumulate(np.array(HFIX[s],float)) if False else np.array(HFIX[s],float),1.5,loop) for s in HFIX}
    for f in range(n+1):
        phi=pose_body(f);prm=arm_params(arm_mode,phi,float(Aarm[f]))
        for s in ('Left','Right'):
            prm[s]['hrot']+=float(HF[s][f]);pose_arm(s,prm[s],float(ABD[s][f]))
        upd()
        for s in ('Left','Right'):
            kind,anc,pitch,toe,hh,u=feet[s][f];solve_leg_h(s,anc,pitch,toe,hh)
        key_all(f)
    return {s:(round(float(min(ABD[s])),1),round(float(max(ABD[s])),1)) for s in ABD}
def build_idle4(name,n=240):
    act=new_action(name)
    def pose_body(t):
        clear(ob);upd()
        w=math.tanh(2.6*math.sin(2*math.pi*(t+0.1)))/math.tanh(2.6);br=math.sin(2*math.pi*2*t)+0.25*math.sin(2*math.pi*4*t+0.9)
        set_hips(Vector((-0.028*w,0.004*math.sin(2*math.pi*t),-0.016-0.004*abs(w)+0.0015*br)),2.0*w,2.6*w,0.8*math.sin(2*math.pi*t*2),Vector((0,0,0)))
        spine_base(0);rot_world(ob,'Chest','Y',-1.6*w);rot_world(ob,'UpperChest','Y',-0.8*w);rot_world(ob,'Spine','Z',-1.4*w)
        rot_world(ob,'Chest','X',-1.1*br);rot_world(ob,'UpperChest','X',-0.5*br)
        g1=math.exp(-((t-0.32)/0.07)**2);g2=math.exp(-((t-0.78)/0.05)**2);dn=math.exp(-((t-0.55)/0.06)**2)
        look=(22 if VAR['look']>0.5 else -22)*g1-12*math.copysign(1,(VAR['look']-0.5))*g2
        rot_world(ob,'Neck','Z',0.35*look+1.5*math.sin(2*math.pi*t+1.0));rot_world(ob,'Head','Z',0.65*look+2*math.sin(2*math.pi*t+1.3))
        rot_world(ob,'Head','X',-8*dn+0.6*br);rot_world(ob,'Head','Y',1.2*w);upd()
        prm={}
        for s,sg in (('Left',1),('Right',-1)):
            q=2*math.pi*t+(0 if s=='Left' else 1.3)
            prm[s]={'flex':1.5*math.sin(q-0.6)+0.6*br,'elbow':13+1.5*br+1.5*math.sin(q),'hrot':6,'pron':24+3*math.sin(q+1),'wflex':5+2*math.sin(q+2),
                    'clav_pro':0.0,'clav_up':0.6*br,'curl':HA['relaxed']*(1+0.15*math.sin(2*math.pi*t+(0.5 if s=='Left' else 2.5)))}
        return prm
    need={'Left':[],'Right':[]}
    for f in range(n+1):
        prm=pose_body(f/n)
        for s in ('Left','Right'): need[s].append(needed_abd(s,chest_R(),P[s+'UpperArm'].head.copy(),prm[s],lo=3.0))
    ABD={s:smooth_abd(need[s],True,4.0) for s in need}
    for f in range(n+1):
        prm=pose_body(f/n)
        for s in ('Left','Right'): pose_arm(s,prm[s],float(ABD[s][f]))
        upd()
        for s in ('Left','Right'):
            A0,H0,B0=foot_points(s);solve_leg(s,A0+Vector((A0.x*(sp('stance')-1),0,0)),0,0)
        key_all(f)
    return {s:(round(float(min(ABD[s])),1),round(float(max(ABD[s])),1)) for s in ABD}
# turn in place: same footwork as anim_human3, arms now anatomical (slight lag from the turn's angular speed)
_build_turn3=build_turn
def build_turn4(name,deg,n=44):
    global pose_arm_override
    om_hist={}
    def arms_turn(f,h,a,lag,sg_turn):
        prm={}
        for s,sg in (('Left',1),('Right',-1)):
            prm[s]={'flex':2*a*sg*sg_turn,'elbow':15+8*a,'hrot':6-0.8*lag*sg,'pron':22,'wflex':4,'clav_pro':-0.4*lag*sg,'curl':HA['relaxed']}
        return prm
    return arms_turn
# ---------------- build ----------------
V=sp('speed');S=sp('stride')
LEGLEN=hips0.z-0.5*(Vector(lm['Left']['ankle']).z+Vector(lm['Right']['ankle']).z);CR=min(0.30,0.36*LEGLEN)
WC=round(32/V);WS=1.30*S;vW=WS/WC;RC=round(20/V);RS=2.0*S;vR=RS/RC
INFO={};NEED_LOG={}
INFO['Idle']=build_idle4('Idle')
INFO['Walk']=build_gait4('Walk',WC,WC,0.6,WS/2,0.085,0.020,lambda f:vW,'fwd',True)
INFO['Run']=build_gait4('Run',RC,RC,0.34,RS/2,0.20,0.032,lambda f:vR,'run',True,lean0=9,speedmod=0.05)
NST=3*WC+8
def v_start(f): return vW*ss((f-8)/(1.25*WC))
INFO['Walk_Start']=build_gait4('Walk_Start',NST,WC,0.6,WS/2,0.085,0.020,v_start,'fwd',False,f0=NST,acc_lean=4.0)
NSP=2*WC+30
def v_stop(f): return vW*(1-ss(f/(1.15*WC)))
INFO['Walk_Stop']=build_gait4('Walk_Stop',NSP,WC,0.6,WS/2,0.085,0.020,v_stop,'fwd',False,f0=0,acc_lean=4.0)
# run start / stop (new): 0 -> run speed in ~0.9 s, and run speed -> 0 in ~0.8 s
NRS=4*RC
def v_rstart(f): return vR*ss((f-4)/(2.2*RC))
INFO['Run_Start']=build_gait4('Run_Start',NRS,RC,0.34,RS/2,0.20,0.032,v_rstart,'run',False,lean0=9,f0=NRS,acc_lean=3.0,speedmod=0.05)
NRP=3*RC+24
def v_rstop(f): return vR*(1-ss(f/(2.0*RC)))
INFO['Run_Stop']=build_gait4('Run_Stop',NRP,RC,0.34,RS/2,0.20,0.032,v_rstop,'run',False,lean0=9,f0=0,acc_lean=3.0,speedmod=0.05)
print('ABD_RANGES',json.dumps(INFO));print('NEED',json.dumps({k:v for k,v in NEED_LOG.items() if k in ('Run','Walk')}))
for a in ACTS:
    ob.animation_data.action=None;tr=ob.animation_data.nla_tracks.new();tr.name=a.name;tr.strips.new(a.name,0,a);tr.mute=True
clear(ob);bpy.ops.wm.save_as_mainfile(filepath=out+'.blend');print("ANIM_OK",len(ACTS),[a.name for a in ACTS])
