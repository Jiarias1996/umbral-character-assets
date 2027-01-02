"""captured start, then an articulated body whose muscles fade by parts.   sim(ref, spec) -> Q at 120 Hz"""
from mu_body import *
FPS=120;SUB=8
GR={'Spine':'tr','Chest':'tr','UpperChest':'tr','Neck':'ne','Head':'ne','Shoulder':'ar','UpperArm':'ar','LowerArm':'el','Hand':'mu','UpperLeg':'ca','LowerLeg':'ro','Foot':'to','Toes':'to'}     # tr trunk, ne neck, ar shoulder, el elbow, mu wrist, ca hip, ro knee, to ankle ; add L/R to address one side
def limp(**o):
    """joint rest of a body without tone, degrees: hinge values and small rotations of the balls, about bone axes"""
    d=dict(knee=18,hip=14,hipz=8,hipy=-14,elbow=32,wrist=12,toe=0,UpperLeg=(-36,0,0));d.update(o);return d
_m=None
def get(hipball=False,fric=.75):
    global _m
    if _m is None or _m[2]!=(hipball,fric): m,ms=model(fric=fric,hipball=hipball);_m=(m,Map(m),(hipball,fric),sum(ms.values()))
    return _m
def clip(nm,n=None):
    n=n or MUN;f=nm if '/' in nm else (W+f'H/{n}/cmp/{nm}.npz' if n!='01' else next(p for p in(W+f'M/cmp/{nm}.npz',W+f'PK/{nm}.npz') if os.path.exists(p)));d=np.load(f);return d['G'].astype(float),d['H'].astype(float)
def cur(k,t):
    """piecewise smooth curve: list of (s, value) or a number"""
    if np.isscalar(k): return float(k)
    for (a,x),(b,y) in zip(k,k[1:]):
        if t<b: return x if t<=a else x+(y-x)*(lambda u:u*u*(3-2*u))((t-a)/(b-a))
    return k[-1][1]
def sim(G,H,sp,hipball=False,dbg=None):
    """G,H: clip on this body, kinematic up to frame T0.  sp: T0, dur (s after T0), tone {group[L/R]: curve}, goal [(s, {bone: local rotation | 'clip frame'})], imp [(s, ms, bone, (x,y,z) N s, (offset))], spin, root (assist curve), soft (pose of the limp joints), fric"""
    m,M,_,mass=get(hipball,sp.get('fric',.75));d=mujoco.MjData(m);ks=mass/75.;T0=sp['T0'];n=int(sp['dur']*FPS);Qr=M.q(G[:T0+2],H[:T0+2,1]);
    # the captured speeds at the hand-over
    v=np.zeros(m.nv);mujoco.mj_differentiatePos(m,v,2/FPS if T0>0 else 1.,Qr[max(T0-1,0)],Qr[T0+1] if T0>0 else Qr[0]);d.qpos[:]=Qr[T0];d.qvel[:]=v*(1 if T0>0 else 0)+0.
    mujoco.mj_forward(m,d);rg=np.random.default_rng(sp.get('seed',0));sz=sp.get('ruido',0.)
    jn=[(b,c,m.joint(b if c is None else f'{b}_{c}').id) for b in DRV[1:] for c in((None,) if KIND[base(b)]!='h3' else 'xzy')];qa=m.jnt_qposadr;da=m.jnt_dofadr
    side=lambda b:'L' if b.startswith('Left') else 'R' if b.startswith('Right') else ''
    tone=sp['tone'];TC={b:tone.get(GR[base(b)]+side(b),tone.get(GR[base(b)],0.)) for b in DRV[1:]};var={b:1+sz*rg.normal()*.5 for b in DRV[1:]}
    # goals in qpos
    goals=[]
    for t,g in sp.get('goal',[]):
        L=LOC(G[T0:T0+1]).copy()
        for b,x in g.items(): L[0,I[b]]=x
        q=M.q(GLO(L),H[T0:T0+1,1])[0];goals.append((t,q,set(g)))
    q0=Qr[T0].copy();lp=limp(**sp.get('soft',{}));spr=q0.copy();lz=np.zeros(m.nq)
    def limpq(b,c,j):
        bb=base(b);sg=1 if side(b)=='L' else -1;k=sg*0
        r=lambda a:np.radians(a+rg.normal()*10*sz)
        if bb=='LowerLeg': return -r(lp['knee'])
        if bb=='LowerArm': return r(lp['elbow'])
        if bb=='Toes': return r(lp['toe'])
        if bb=='UpperLeg': return r({'x':lp['hip'],'z':-sg*lp['hipz'],'y':sg*lp['hipy']}[c])
        if bb=='Hand': return r({'x':lp['wrist'],'z':0,'y':0}[c])
    LQ={}
    for b,c,j in jn:
        if m.jnt_type[j]==3: LQ[j]=limpq(b,c,j)
        else:
            e=np.radians(np.array(lp.get(b,lp.get(base(b),(0,0,0))),float)+rg.normal(size=3)*(8*sz));LQ[j]=Ro.from_rotvec(e).as_quat()[[3,0,1,2]] if base(b)!='UpperArm' else None
    Q=np.zeros((n+1,m.nq));Q[0]=d.qpos;bid={b:m.body(b).id for b in DRV};con=[];zf=sp.get('zeta',1.);root=sp.get('root',0.);R0=m2R(q0[3:7])
    def nl(a,b_,w):
        if (a*b_).sum()<0: b_=-b_
        q=a*(1-w)+b_*w;return q/np.linalg.norm(q)
    fl=sp.get('flojo',1.)
    for k in range(n):
        t=k/FPS
        # goal pose at t: each goal is reached at its time from the previous one
        cq=q0.copy();pt=0.;
        for tg,gq,_ in goals:
            ti,tf=(tg if isinstance(tg,tuple) else (pt,tg));w=np.clip((t-ti)/max(tf-ti,1e-3),0,1);w=w*w*(3-2*w);pt=tf
            if w>0:
                for b,c,j in jn:
                    a=qa[j]
                    if m.jnt_type[j]==3: cq[a]=cq[a]*(1-w)+gq[a]*w
                    else: cq[a:a+4]=nl(cq[a:a+4],gq[a:a+4],w)
        for b,c,j in jn:
            bb=base(b);a=cur(TC[b],t)*var[b] if not np.isscalar(TC[b]) else TC[b]*var[b];KT=a*TONE[bb]*ks;KS=SOFT[bb]*ks*(1-min(a,1)*.8)*fl;K=KT+KS;w=KS/max(K,1e-6);m.jnt_stiffness[j]=K
            if bb=='Hand' and c=='y': m.jnt_stiffness[j]=K*.7
            if m.jnt_type[j]==3: m.qpos_spring[qa[j]]=cq[qa[j]]*(1-w)+LQ[j]*w;nd=1
            else:
                q=cq[qa[j]:qa[j]+4]
                if LQ[j] is not None: q=nl(q,LQ[j],w)
                m.qpos_spring[qa[j]:qa[j]+4]=q;nd=3
                if LQ[j] is None: m.jnt_stiffness[j]=KT+.15*KS
            m.dof_damping[da[j]:da[j]+nd]=(PASS[bb]*fl*(1+.3*min(a,1))+.055*KT*zf)*ks*(.35 if c=='y' and bb=='Hand' else 1)
        for s in range(SUB):
            ts=t+s/FPS/SUB;d.xfrc_applied[:]=0
            for ti,ms_,b,J,of in sp.get('imp',[]):
                if ti<=ts<ti+ms_/1000: 
                    f=np.array(J,float)*ks/(ms_/1000);i=bid[b];d.xfrc_applied[i,:3]+=f;d.xfrc_applied[i,3:]+=np.cross(d.xmat[i].reshape(3,3)@np.array(of,float)+d.xpos[i]-d.xipos[i],f)
            r=cur(root,t)
            if r>0: # balance of a living person: a torque on the pelvis and the chest towards a posture, never a force
                for b,kk in(('Hips',330),('UpperChest',230)):
                    i=bid[b];Rb=d.xmat[i].reshape(3,3);B=Rb@RR[I[b]].T;yw=np.arctan2(B[1,0],B[0,0]);pi,ro=[cur(c,t) for c in sp['postura'][b]];sw=sp['_vaiven'](t) if '_vaiven' in sp else (0,0)
                    Rt=Ro.from_euler('ZXY',[yw,np.radians(pi+sw[0]),np.radians(ro+sw[1])]).as_matrix()@RR[I[b]];e=Ro.from_matrix(Rt@Rb.T).as_rotvec();d.xfrc_applied[i,3:]+=r*ks*(kk*e-.16*kk*d.cvel[i,:3])
            ha=sp.get('hacia')
            if ha:   # a living body rolls by itself to the way of lying it wants: torque on the pelvis, any heading
                r2=cur(ha[0],t)
                if r2>0:
                    i=bid['Hips'];Rb=d.xmat[i].reshape(3,3);A_=Rb@ha[1].T;ps=np.arctan2(A_[1,0]-A_[0,1],A_[0,0]+A_[1,1]);Rt=Ro.from_euler('z',ps).as_matrix()@ha[1];e=Ro.from_matrix(Rt@Rb.T).as_rotvec();d.xfrc_applied[i,3:]+=r2*ks*(160*e-22*d.cvel[i,:3])
            up=sp.get('lift')
            if up: fz=cur(up,t);d.xfrc_applied[bid['Hips'],2]+=fz*mass*9.81*.6;d.xfrc_applied[bid['UpperChest'],2]+=fz*mass*9.81*.4
            mujoco.mj_step(m,d)
        if not np.isfinite(d.qpos).all() or np.abs(d.qvel).max()>200: return None
        Q[k+1]=d.qpos;con.append(float(np.abs(d.qvel).max()))
    return Q,con
def run(G,H,sp,**k):
    r=sim(G,H,sp,**k)
    if r is None: return None
    m,M,_,_=get(k.get('hipball',False),sp.get('fric',.75));Gs,P=M.G(r[0]);T0=sp['T0'];GG=np.concatenate([G[:T0],Gs]);PP=np.concatenate([H[:T0,1],P]);return GG,PP
