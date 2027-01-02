"""fists and kicks: the same captured blows, each human with his own guard, his own turn of the shoulders, his own timing around the (unmoved) instant of contact, his own height of kick."""
from ar_gait import *
from h_rt import softmin
PK='/home/claude/work/PK2/';import json,sys,os
MODE=os.environ.get('PELEA','puno')
_e=json.load(open('/mnt/project-files/umbral-piloto/combate_y_capsula/eventos.json'));_e=_e['punos_y_patadas' if MODE=='puno' else 'cuchillo'];_e={k:v for k,v in _e.items() if isinstance(v,dict) and 'segundos' in v};CL=sorted(_e)
HIT={c:tuple(int(x['cuadro']) for x in _e[c].get('contactos',[])) for c in CL if _e[c].get('contactos')}
GI='Fight_Idle' if MODE=='puno' else 'Knife_Idle'
BN=lambda c:c.replace('_Impact','')
KLEG={k+x:v for k,v in {'Kick_Front':'R','Kick_Round':'R','Kick_Low':'R','Kick_Shove':'L','Knee_Strike':'R'}.items() for x in('','_Impact')}
# L, R: guard hand (out, forward, up) in metres;  codo: elbows out (degrees);  giro: turn of the shoulders;  antes/despues: timing before and after the contact (+ early, - late);  llega: reach;  aparta: looks away;  patada: height of the kicks;  rebote: bounce of the guard;  baja: knees
M={
'02':dict(L=(.01,.03,.02),R=(.01,.02,.035),codo=10,giro=1.35,antes=-.04,despues=.10,llega=1.02,aparta=0,patada=.95,rebote=1.6,baja=.01),
'03':dict(L=(-.035,-.06,.05),R=(-.03,.01,.065),codo=-8,giro=.7,antes=-.12,despues=.13,llega=.95,aparta=18,patada=.85,rebote=1.3,baja=.0),
'04':dict(L=(.02,-.05,-.07),R=(.0,-.02,-.05),codo=-2,giro=1.1,antes=.06,despues=-.08,llega=.98,aparta=0,patada=.78,rebote=.7,baja=.0),
'05':dict(L=(.08,-.01,-.10),R=(.08,.01,-.08),codo=8,giro=1.25,antes=.10,despues=-.10,llega=.98,aparta=0,patada=.7,rebote=.6,baja=.0),
'06':dict(L=(.10,.02,-.13),R=(.09,.03,-.10),codo=14,giro=1.3,antes=.12,despues=-.06,llega=1.0,aparta=0,patada=.76,rebote=.45,baja=.0),
'07':dict(L=(-.01,.10,-.01),R=(-.02,-.01,.05),codo=-4,giro=1.0,antes=-.06,despues=.06,llega=1.02,aparta=0,patada=1.04,rebote=.9,baja=.010),
'08':dict(L=(.03,.05,-.06),R=(.01,.0,-.015),codo=2,giro=1.08,antes=.0,despues=-.03,llega=1.0,aparta=0,patada=.97,rebote=1.,baja=.014),
'09':dict(L=(.05,.06,-.12),R=(.03,-.03,-.13),codo=10,giro=.72,antes=.08,despues=-.13,llega=.93,aparta=7,patada=.68,rebote=.6,baja=.0),
'10':dict(L=(-.01,.0,.03),R=(-.03,.01,.05),codo=-6,giro=1.1,antes=-.10,despues=.13,llega=1.02,aparta=0,patada=.92,rebote=.7,baja=.008),
'11':dict(L=(.06,.03,-.155),R=(.0,.0,-.01),codo=6,giro=1.3,antes=.05,despues=-.05,llega=1.0,aparta=0,patada=.9,rebote=1.3,baja=.0),
'12':dict(L=(.0,.05,.0),R=(.03,-.04,-.08),codo=4,giro=.65,antes=.10,despues=-.14,llega=.93,aparta=4,patada=.6,rebote=.5,baja=.0),
'13':dict(L=(-.045,-.05,.065),R=(-.045,.0,.085),codo=-10,giro=.85,antes=-.08,despues=.05,llega=.97,aparta=11,patada=.9,rebote=1.1,baja=.01),
'14':dict(L=(.01,.05,.01),R=(-.01,.02,.03),codo=2,giro=1.2,antes=-.08,despues=.10,llega=1.03,aparta=0,patada=1.05,rebote=1.7,baja=.022)}
mv=lambda A,v:np.einsum('nij,nj->ni',A,v);mc=lambda A,v:np.einsum('nij,j->ni',A,v)
_g=np.load(PK+GI+'.npz');G0,H0=_g['G'][0].astype(float),_g['H'][0].astype(float)
def pinned(x,sg):
    n=len(x);t=np.arange(n);q=gf(np.r_[np.full(40,x[0]),x,np.full(40,x[-1])],sg)[40:-40];return q+(x[0]-q[0])*np.exp(-.5*(t/(1.5*sg))**2)+(x[-1]-q[-1])*np.exp(-.5*((n-1-t)/(1.5*sg))**2)
def chest(G): return G[:,I['UpperChest']]@RR[I['UpperChest']].T
def inchest(G,H,k): return mv(tr(chest(G)),H[:,I[FULL[k]+'Hand']]-H[:,I['UpperChest']])
GQ={k:inchest(G0[None],H0[None],k)[0] for k in'LR'}
def sample(d,x):
    n=len(d['G'])-1;i=np.minimum(x.astype(int),n-1);w=x-i;G=np.asarray(d['G'],float);H=np.asarray(d['H'],float);sh=G[i].shape;R=G[i]@ex((lg((tr(G[i])@G[i+1]).reshape(-1,3,3)).reshape(len(x),-1,3)*w[:,None,None]).reshape(-1,3)).reshape(sh);return R,H[i]*(1-w)[:,None,None]+H[i+1]*w[:,None,None]
def warp(n,hits,a,b):
    t=np.arange(n+1.);e=[0,*hits,n];o=t.copy()
    for j,(p,q) in enumerate(zip(e,e[1:])):
        L=q-p;s=(t>=p)&(t<=q);x=(t[s]-p)/L;amp=b if j==len(e)-2 else a
        if len(hits)>1 and 0<j<len(e)-2: amp=0
        if not hits: amp=(a+b)/2
        o[s]=t[s]+amp*L*16*x**2*(1-x)**2/3.2*1.6
    return np.clip(o,0,n)
SAFE={}
def safe(p):
    """the low guards go round the belly: as far forward as the sleeves need (on humano 01; h_rt keeps that distance on each body)"""
    if p.get('ya'): return p
    k_=str(p)
    if k_ in SAFE: return SAFE[k_]
    q=dict(p,ya=1);B=rbase();SAFE[k_]=q
    for it in range(6):
        o=make(GI,q);G,H=o['G'][:1],o['H'][:1];bad=False
        for k in'LR':
            g=float(gaps(B,G,H,k)[0]);g0=float(gaps(B,G0[None],H0[None],k)[0])
            if g<min(g0,.02)-.002: q[k]=(q[k][0]+.003,q[k][1]+.01,q[k][2]);bad=True
        if not bad: break
    return q
def make(c,p):
    p=safe(p)
    if MODE!='puno' and not p.get('cu'): p=dict(p,cu=1,L=tuple(.6*v for v in p['L']),R=tuple(.45*v for v in p['R']),codo=p['codo']*.5,llega=1+(p['llega']-1)*.7,aparta=p['aparta']*.5)
    d=np.load(PK+c+'.npz');d={k:d[k] for k in d.files};n=len(d['G'])-1;o=dict(d)
    G,H=sample(d,warp(n,HIT.get(c,()),p['antes'],p['despues'])) if c!=GI else (np.asarray(d['G'],float),np.asarray(d['H'],float));G=G.copy();H=H.copy();B=rbase();m=n+1;t=np.arange(m);old,oH=G.copy(),H.copy();Z=G[:,0]@RR[0].T;C=C_()
    en=smooth(t/n) if c.endswith('_Enter') else 1-smooth(t/n) if c.endswith('_Exit') else np.zeros(m) if BN(c) in('Punch_Desperate','Kick_Shove') else np.ones(m)   # how much of the guard
    # ---- pelvis: bounce of the guard and bend of the knees
    dz=-p['baja']*en;dxy=np.zeros((m,2))
    if c==GI: q=H[:,I['Hips']]-H[:1,I['Hips']];dz=dz+(p['rebote']-1)*q[:,2];dxy=(p['rebote']-1)*.6*q[:,:2]
    D=np.c_[dxy,dz];DR=G[:,I['Hips']]@RR[I['Hips']].T;P=H[:,I['Hips']]-mc(DR,RH[I['Hips']]-C.hc)+D
    if np.abs(D).max()>1e-6:
        for k,F in FULL.items(): cl=B.clear(k,old,oH);air=smooth((cl-.02)/.12);A=oH[:,I[F+'Foot']]+D*air[:,None];leg(G,DR,P,A,F,np.linalg.norm(oH[:,I[F+'Foot']]-oH[:,I[F+'UpperLeg']],axis=1))
    # ---- kick: the whole leg lower, turned at the hip
    if c in KLEG and p['patada']!=1:
        F=FULL[KLEG[c]];cl=B.clear(KLEG[c],old,oH);u=G[:,I[F+'UpperLeg'],:,1];el=np.degrees(np.arcsin(np.clip(u[:,2],-1,1)));hz=u*[1,1,0];hz=unit(hz+1e-9);ax=np.c_[hz[:,1],-hz[:,0],hz[:,0]*0]   # turns the thigh up
        w=smooth((cl-.02)/.24);an=-(1-p['patada'])*8*np.logaddexp(0,(el+62)/8)*w*smooth(np.linalg.norm(u[:,:2],axis=1)/.5);an=gf(an,5.5,mode='nearest')*smooth(t/8)*smooth((n-t)/8);Q=ex(ax*an[:,None])
        for b in('UpperLeg','LowerLeg','Foot','Toes','KneeHelper'): G[:,I[F+b]]=Q@G[:,I[F+b]]
        # never through the floor
    hips=H[:,I['Hips']]+D
    # ---- shoulders
    T=chest(old);yw=np.degrees(np.unwrap(np.arctan2((T@np.array([0,-1.,0]))[:,0],-(T@np.array([0,-1.,0]))[:,1])));dy=yw-yw[0]
    if c in HIT:
        k_=1+(p['giro']-1)*(.5 if 'Kick' in c or 'Knee' in c else 1.);ad=(k_-1)*30*np.tanh(dy/30)
        for b,w in(('Spine',.3),('Chest',.68),('UpperChest',1.)): G[:,I[b]]=arma.Rz(ad*w)@G[:,I[b]]
        for s in FULL.values(): G[:,I[s+'Shoulder']]=arma.Rz(ad)@G[:,I[s+'Shoulder']]
    T2=chest(G);Hn=B.fk(G,H[:,0],hips);QT=T2@tr(T)
    strike=np.zeros(m);sp={}
    for k in'LR': q=inchest(old,oH,k);sp[k]=pinned(smooth(1-np.linalg.norm(q-GQ[k],axis=1)/.46),5)
    if c.endswith(('_Enter','_Exit')): sp={k:v*en for k,v in sp.items()}   # Idle has no guard
    if BN(c) in('Punch_Desperate','Kick_Shove'): sp={k:v*0 for k,v in sp.items()}
    for k,F in FULL.items():
        sg=SG[k];w=sp[k][:,None];iA,iE,iW=(I[F+x] for x in('UpperArm','LowerArm','Hand'));a,b=B.UA[k],B.FA[k];A0,E0,W0=oH[:,iA],oH[:,iE],oH[:,iW];An=Hn[:,iA];off=np.array([sg*p[k][0],-p[k][1],p[k][2]])
        carried=Hn[:,I['UpperChest']]+mv(QT,W0-oH[:,I['UpperChest']])+mc(T2,off);dl=D*(np.ones(m)[:,None]);free=W0+D
        r_=np.linalg.norm(W0-A0,axis=1)/(a+b);ext=smooth((r_-.70)/.25)[:,None]*(1-w)*((smooth(t/12)*smooth((n-t)/12))[:,None] if c in HIT else 0);f2=free+(free-An)*(p['llega']-1)*ext*[1,1,0];Wt=f2*(1-w)+carried*w
        d_=Wt-An;DD=np.linalg.norm(d_,axis=1);L=a+b;q_=.005*L;r0=np.linalg.norm(W0-A0,axis=1);D2=DD-q_*(np.logaddexp(0,(DD-.985*L)/q_)-np.logaddexp(0,(r0-.985*L)/q_));D2=np.clip(D2,abs(a-b)+.03,L*.999);c_=lambda D_:np.arccos(np.clip((D_*D_-a*a-b*b)/(2*a*b),-1,1));th=c_(D2);nr=pinned(smooth((np.radians(65)-th)/np.radians(35)),3);th=th+nr*(pinned(th,2.6)-th);D2=np.sqrt(a*a+b*b+2*a*b*np.cos(th));e=unit(d_);e0=unit(W0-A0)
        def tri(D_,e_,po): x=(a*a-b*b+D_*D_)/(2*D_);h=np.sqrt(np.maximum(a*a-x*x,0));po=unit(po-(po*e_).sum(1,keepdims=True)*e_);kk=e_*x[:,None]+po*h[:,None];X=unit(np.cross(kk,e_*D_[:,None]-kk)+1e-9);fr=lambda y:(lambda y:np.stack([X,y,np.cross(X,y)],-1))(unit(y));return kk,fr(kk),fr(e_*D_[:,None]-kk)
        po0=E0-A0;Qe=arma.sl(np.tile(np.eye(3),(m,1,1)),QT,np.ones(m));pp=unit(po0-(po0*e0).sum(1,keepdims=True)*e0);f0=mv(Qe,e0);ax_=np.cross(f0,e);sn=np.linalg.norm(ax_,axis=1);ang=np.degrees(np.arctan2(sn,(f0*e).sum(1)));po=mv(ex(ax_/np.maximum(sn,1e-9)[:,None]*ang[:,None]),mv(Qe,pp));sw=ex(e*(-sg*p['codo']*sp[k])[:,None]);po=mv(sw,unit(po-(po*e).sum(1,keepdims=True)*e));k0,u0,l0=tri(np.linalg.norm(W0-A0,axis=1),e0,po0);k1,u1,l1=tri(D2,e,po)
        HR=arma.sl(old[:,iW],QT@old[:,iW],sp[k]);hv=u1@tr(u0)@old[:,iA];lv=l1@tr(l0)@old[:,iE]
        # the hand keeps its bend on the forearm in the guard, and its aim in the blow
        HR=arma.sl(HR,lv@tr(old[:,iE])@old[:,iW],.6*sp[k]);G[:,iA],G[:,iE],G[:,iW]=hv,lv,HR;Dh=HR@tr(old[:,iW])
        for i,q in enumerate(N):
            if q.startswith(F) and any(f in q for f in('Thumb','Index','Middle','Ring','Little')) or q=='WeaponSocket_'+k: G[:,i]=Dh@old[:,i]
        G[:,I[F+'LowerArmTwist']]=G[:,iE]@tr(old[:,iE])@old[:,I[F+'LowerArmTwist']];G[:,I[F+'ElbowHelper']]=arma.sl(G[:,iA],G[:,iE],np.full(m,.5))
    if p['aparta'] and c in HIT:   # eyes shut, face turned away from the blow
        q=np.maximum.reduce([np.exp(-.5*((t-h)/9.)**2) for h in HIT[c]])*smooth(t/10)*smooth((n-t)/10);s=-1. if BN(c) in('Punch_Jab','Punch_Hook','Punch_Desperate','Kick_Shove') else 1.
        for b,w in(('Neck',.4),('Head',1.)): G[:,I[b]]=arma.Rz(s*p['aparta']*q*w)@Ro.from_euler('x',(-.35*p['aparta']*q*w)[:,None],degrees=True).as_matrix()@G[:,I[b]]
    o['G']=G;o['H']=B.fk(G,H[:,0],hips);return o
