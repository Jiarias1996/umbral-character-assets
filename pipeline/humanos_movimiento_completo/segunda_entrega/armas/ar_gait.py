"""walking and running with the upper body of other captures. What a manner of 100STYLE changes against the neutral walk of the same actor (arms, shoulder blades, chest, neck, head),
phase by phase, is laid over the clips of humano 01; steps, pelvis and path stay hers. Every clip that leaves or reaches a loop is matched to it pose by pose, so the joins stay exact."""
import os,sys
os.environ['W_']='/home/claude/work/N/';os.environ['N_']='/home/claude/work/N/';sys.path[:0]=['/home/claude/scripts','/home/claude/work/V2/armas/sc']
_v=sys.argv;sys.argv=['x'];import rs_arma,nn_bk_arma as BK,arma;sys.argv=_v
import numpy as np
from arma import N,I,RR,RH,ENDS,RUNW,Ro,tr,unit,lg,ex,smooth,gf
from h_rt import base as rbase,Smooth,cross,softmin
CYC=np.load('/home/claude/work/V2/armas/tmp/ciclos.npz');FULL={'L':'Left','R':'Right'};SG={'L':1.,'R':-1.}
RAW={}
def raw(n):
    """a clip of humano 01, N/cmp, as a dict"""
    if n not in RAW:
        d=np.load(f'/home/claude/work/N/cmp/{n}.npz');RAW[n]={k:d[k] for k in('G','H','fps','TV','travel','yaw','turn') if k in d.files}
    return RAW[n]
LG=[f'{s}{b}' for s in FULL.values() for b in('UpperLeg','LowerLeg')]
def feat(d): Z=np.asarray(d['G'])[:,0]@RR[0].T;return np.concatenate([np.einsum('nji,nj->ni',Z,np.asarray(d['G'])[:,I[b],:,1]) for b in LG],1)
LOOP={}
def loopinfo(n):
    if n in LOOP: return LOOP[n]
    d=raw(n);H=d['H'];L=len(H)-1;x=-(H[:-1,I['LeftFoot'],1]-H[:-1,I['RightFoot'],1]);m=.35;from_=gf(x,3,mode='wrap');t3=np.tile(from_,3)
    from scipy.signal import find_peaks
    a=find_peaks(t3,distance=int(L*(.3 if n=='Walk' else .6)),prominence=.1)[0];b=find_peaks(-t3,distance=int(L*(.3 if n=='Walk' else .6)),prominence=.1)[0];pts=sorted([(i,0) for i in a]+[(i,1) for i in b]);xs=[p[0]-L for p in pts];ph=[pts[0][1]*.5+.5*i for i in range(len(pts))];assert all(p[1]!=q[1] for p,q in zip(pts,pts[1:])),n
    LOOP[n]=(L,np.interp(np.arange(L+1),xs,ph),feat(d));return LOOP[n]
def track(d,loop,f0=None,f1=None):
    """position in the loop (frames, growing) that best fits the legs of each frame of a clip"""
    L,_,F=loopinfo(loop);F=F[:-1];X=feat(d);n=len(X);C=((X[:,None]-F[None])**2).sum(2);D=np.full((n,L),1e9);B=np.zeros((n,L),int);S=3;D[0]=C[0] if f0 is None else np.where(np.arange(L)==f0%L,0,1e6)
    for t in range(1,n):
        o=np.stack([np.roll(D[t-1],s)+(.004 if s in(0,3) else .002 if s==2 else 0) for s in range(S)]);B[t]=o.argmin(0);D[t]=o.min(0)+C[t]
    j=int(D[-1].argmin()) if f1 is None else f1%L;p=np.zeros(n);p[-1]=j;st=j
    for t in range(n-1,0,-1): s=B[t][st];st=(st-s)%L;p[t-1]=p[t]-s
    q=gf(np.r_[p[0]-np.arange(60,0,-1),p,p[-1]+np.arange(1,61)],14)[60:-60];e0,e1=(p[0]-q[0]) if f0 is not None else 0,(p[-1]-q[-1]) if f1 is not None else 0;t=np.arange(n);return q+e0*np.exp(-.5*(t/16)**2)+e1*np.exp(-.5*((n-1-t)/16)**2)
TRK={};CARR=('Stealth','Strafe_Left','Strafe_Right','Walk_Back','Walk_Back_Start','Walk_Back_Stop')   # no manner was captured for these: only the carriage of the arms (the mean of the walk) is his
def weights(n):
    """for a clip: [(loop, position, weight)]"""
    if n in TRK: return TRK[n]
    b=n.split('@')[0];d=raw(b);m=len(d['G']);t=np.arange(m)
    if b in('Walk','Run'): o=[(b,t.astype(float),np.ones(m))]
    elif b in CARR: x=t/(m-1);o=[('M',t,smooth(x/.9) if b.endswith('_Start') else 1-smooth((x-.1)/.9) if b.endswith('_Stop') else np.ones(m))]
    else:
        a,z=ENDS[n];o=[];pr=lambda e:(e.split('@')[0],int((e.split('@')+['0'])[1]));(a,fa),(z,fz)=pr(a),pr(z);x=t/(m-1);up=smooth((x-.08)/.84);rw=RUNW[n](x) if n in RUNW else None
        for lp in('Walk','Run'):
            A,Z=a==lp,z==lp
            if not(A or Z): continue
            w=np.ones(m) if A and Z else up if Z else 1-up
            if rw is not None and lp=='Run': w=np.maximum(rw,w) if 0 else (rw if {a,z}>={'Run'} else w)
            if rw is not None and lp=='Walk' and 'Run' in(a,z): w=1-rw
            if 'Idle' in(a,z): w=w*smooth(x/.25) if a=='Idle' else w*smooth((1-x)/.25)
            if '_180' in b: w=w*(1-.5*smooth(x/.35)*smooth((1-x)/.35))
            o.append((lp,track(d,lp,fa if A else None,fz if Z else None),w))
    TRK[n]=o;return o
def cyc(st,k,x,p):
    M=CYC[f'{st}_{k}_{x}'];q=(p%1)*120;i=np.minimum(q.astype(int),119);w=(q-i)[:,None,None];A=M[i]*(1-w)+M[i+1]*w;u,_,v=np.linalg.svd(A);return u@v
_DL={}
def dev(st,k,x,p):
    """rotation vector (degrees) manner against neutral at phase p; and its mean over the cycle"""
    g=(st,k,x)
    if g not in _DL:
        q=np.arange(121)/120.;q[-1]=0;v=lg(cyc(st,k,x,q)@tr(cyc('Neutral',k,x,q)));v=gf(v[:-1],2,axis=0,mode='wrap');_DL[g]=(np.r_[v,v[:1]],v.mean(0))
    V,m=_DL[g];q=(p%1)*120;i=np.minimum(q.astype(int),119);w=(q-i)[:,None];return V[i]*(1-w)+V[i+1]*w,m
def gaps(B,G,H,k,Q=None):
    F=FULL[k];A,E,W=(H[:,I[F+x]] for x in('UpperArm','LowerArm','Hand'));Hd=G[:,I[F+'Hand']]
    if Q is not None: E=A+np.einsum('nij,nj->ni',Q,E-A);W=A+np.einsum('nij,nj->ni',Q,W-A);Hd=Q@Hd
    p,r=B.armpts(k,A,E,W,Hd);return softmin((np.minimum(B.gaptrunk(B.totrunk(G,H,p))[0],B.gapthigh(G,H,p))-r)[:,1:6],.006)
def layer(n,mk):
    """mk: dict(walk=[(manner,share)..], run=[..], arm_m, arm_d, tr_d, hd_d, lift, rlift, elb, out)"""
    b=n.split('@')[0];d=raw(b);o=dict(d)
    if mk and b.startswith('Turn_') and mk.get('gira'): return headlead(d,*mk['gira'])
    if not mk or (b not in('Walk','Run')+CARR and n not in ENDS): return o
    if b not in('Walk','Run')+CARR and not({'Walk','Run'}&{e.split('@')[0] for e in ENDS[n]}): return o
    B=rbase();G=np.array(d['G'],float);H0=np.array(d['H'],float);m=len(G);Z=G[:,0]@RR[0].T;V={x:np.zeros((m,3)) for x in('T','N','D','Lu','Lf','Lc','Ru','Rf','Rc')};wt=np.zeros(m);lf=np.ones(m);sw=np.zeros((m,2))
    for lp,pos,w in weights(n):
        wt+=w
        if lp=='M':
            for st,sh in mk['walk']:
                for x in('Lu','Lf','Lc','Ru','Rf','Rc'): V[x]+=(w*sh)[:,None]*(mk.get('arm_m',.5)*1.3*dev(st,'FW',x,np.zeros(1))[1])
            sw+=w[:,None]*[mk.get('elb',0.),mk.get('out',0.)];continue
        L,ph,_=loopinfo(lp);p=np.interp(pos%L,np.arange(L+1),ph)+0.;k='FW' if lp=='Walk' else 'FR'
        for st,sh in mk['walk' if lp=='Walk' else 'run']:
            for x in V:
                v,mn=dev(st,k,x,p);am,ad=(mk.get('arm_m',.5),mk.get('arm_d',1.)) if x[-1] in'uf' else (mk.get('cla',.5),)*2 if x[-1]=='c' else (0.,mk.get('tr_d',.8)) if x=='T' else (0.,mk.get('hd_d',.6));V[x]+=(w*sh)[:,None]*(am*mn+ad*(v-mn))
        e=mk.get('elb' if lp=='Walk' else 'relb',0.);a=mk.get('out' if lp=='Walk' else 'rout',0.);sw+=w[:,None]*[e,a];lf+=w*(mk.get('lift' if lp=='Walk' else 'rlift',1.)-1)
    for x in V: nn=np.linalg.norm(V[x],axis=1,keepdims=True);V[x]*=np.tanh(nn/55)*55/np.maximum(nn,1e-6)   # nothing wild
    T=G[:,I['UpperChest']]@RR[I['UpperChest']].T;QT=Z@ex(V['T'])@tr(Z);old=G.copy()
    for bn,w in(('Spine',.30),('Chest',.68),('UpperChest',1.)): G[:,I[bn]]=Z@ex(V['T']*w)@tr(Z)@G[:,I[bn]]
    G[:,I['Neck']]=Z@ex(V['N'])@tr(Z)@G[:,I['Neck']];G[:,I['Head']]=Z@ex(V['D'])@tr(Z)@G[:,I['Head']];T2=QT@T;low=99
    for k,F in FULL.items():
        loc=lambda q:tr(T)@old[:,I[F+q]];G[:,I[F+'Shoulder']]=T2@ex(V[k+'c'])@loc('Shoulder');ua,la=loc('UpperArm'),loc('LowerArm');c0=np.cross(ua[:,:,1],la[:,:,1]);sgn=float(np.sign(np.median((c0*ua[:,:,0]).sum(1))))
        u2=ex(V[k+'u'])@ua;u2=arma.E('y',0)[None]@ex(np.c_[sw[:,1]*0,-SG[k]*sw[:,1],sw[:,1]*0])@u2;f2=ex(V[k+'f'])@la;f2=ex(np.c_[sw[:,1]*0,-SG[k]*sw[:,1],sw[:,1]*0])@f2;f2=ex(u2[:,:,0]*(sgn*sw[:,0])[:,None])@f2
        an0=np.degrees(np.arctan2((c0*ua[:,:,0]*sgn).sum(1),(ua[:,:,1]*la[:,:,1]).sum(1)));y,z,hx=u2[:,:,1],f2[:,:,1],u2[:,:,0]*sgn;c=np.cross(y,z);s=(c*hx).sum(1);an=np.degrees(np.arctan2(s,(y*z).sum(1)));low=min(low,an.min());add=np.maximum(4*np.logaddexp(0,(8-an)/4)-4*np.logaddexp(0,(8-an0)/4),0);z=np.einsum('nij,nj->ni',ex(hx*add[:,None]),z);c=np.cross(y,z);nn=np.linalg.norm(c,axis=1)   # the elbow never bends backwards
        def frs(y,z,hx):
            c=np.cross(y,z);nn=np.linalg.norm(c,axis=1);wq=smooth((np.degrees(np.arcsin(np.clip(nn,0,1)))-5)/20)[:,None];X=unit(unit(c)*wq+hx*(1-wq))*sgn;fr=lambda y_:(lambda x_:np.stack([x_,y_,np.cross(x_,y_)],-1))(unit(X-(X*y_).sum(1,keepdims=True)*y_));return fr(y),fr(z)
        (a1,b1),(a0,b0)=frs(y,z,hx),frs(ua[:,:,1],la[:,:,1],ua[:,:,0]*sgn)
        hand=tr(old[:,I[F+'LowerArm']])@old[:,I[F+'Hand']];twist=np.eye(3);G[:,I[F+'UpperArm']]=T2@a1@tr(a0)@ua;G[:,I[F+'LowerArm']]=T2@b1@tr(b0)@la;G[:,I[F+'Hand']]=G[:,I[F+'LowerArm']]@hand
    # feet lower or higher in the swing
    Clip=C_();sm=Smooth(old,KEYS.get(b,()),loop=b in('Walk','Run'))
    DR=G[:,I['Hips']]@RR[I['Hips']].T;P=H0[:,I['Hips']]-np.einsum('nij,j->ni',DR,RH[I['Hips']]-Clip.hc);H=H0
    if np.abs(lf-1).max()>1e-6:
        for k,F in FULL.items():
            c=B.clear(k,old,H0);dz=(lf-1)*.006*np.logaddexp(0,(c-.012)/.006)*(c>.0005);D0=np.linalg.norm(H0[:,I[F+'Foot']]-H0[:,I[F+'UpperLeg']],axis=1);dz=dz*smooth((.99-D0/(Clip.LT[F]+Clip.LS[F] if F in Clip.LT else Clip.LT[F[0]]+Clip.LS[F[0]]))/.05);dz=sm.v(np.where(c<.003,0,dz)*smooth(c/.02));A=H0[:,I[F+'Foot']]+np.c_[dz*0,dz*0,dz];leg(G,DR,P,A,F,D0)
    AX=T2@np.array([0,1.,0]);XS=np.array([0,3,6,10,15,21.]);H=fkb(B,G,H0)
    for k,F in FULL.items():
        g0=gaps(B,old,H0,k);M=np.maximum.accumulate(np.stack([gaps(B,G,H,k,ex(AX*(-SG[k]*x)) if x else None) for x in XS],1)+np.linspace(0,1e-5,6),axis=1);x=sm.v(cross(M,XS,np.minimum(np.maximum(g0,.004),.012)));x=np.maximum(x,0)*np.clip(wt,0,1);Q=ex(AX*(-SG[k]*x)[:,None])
        for q in('UpperArm','LowerArm','Hand'): G[:,I[F+q]]=Q@G[:,I[F+q]]
        o.setdefault('abre',[]).append(round(float(x.max()),1))
        # wrist: fingers and helpers ride with the hand
        D=G[:,I[F+'Hand']]@tr(old[:,I[F+'Hand']])
        for i,q in enumerate(N):
            if q.startswith(F) and any(f in q for f in('Thumb','Index','Middle','Ring','Little')) or q=='WeaponSocket_'+k: G[:,i]=D@old[:,i]
        G[:,I[F+'LowerArmTwist']]=G[:,I[F+'LowerArm']]@tr(old[:,I[F+'LowerArm']])@old[:,I[F+'LowerArmTwist']];G[:,I[F+'ElbowHelper']]=arma.sl(G[:,I[F+'UpperArm']],G[:,I[F+'LowerArm']],np.full(m,.5))
    o['G'],o['H']=G,fkb(B,G,H0);o['codo']=round(float(low),1);return o
KEYS={'Walk':(60,126,192),'Run':(46,)}
def C_():
    sys.argv=['x'];import compose;sys.argv=_v;return compose
def fkb(B,G,H0): return B.fk(G,H0[:,0],H0[:,I['Hips']])
def leg(G,DR,P,A,F,D0=None):
    C=C_();s=F[0];a,b=C.LT[s],C.LS[s];Hp=P+np.einsum('nij,j->ni',DR,RH[I[F+'UpperLeg']]-C.hc);d=A-Hp;D=np.linalg.norm(d,axis=1);q_=(a+b)*.004;M_=(a+b)*.994;D=D if D0 is None else D-q_*(np.logaddexp(0,(D-M_)/q_)-np.logaddexp(0,(D0-M_)/q_));D=np.minimum(D,(a+b)*.9995);e=unit(d);hx=G[:,I[F+'UpperLeg'],:,0];hx=unit(hx-(hx*e).sum(1,keepdims=True)*e);x=(a*a-b*b+D*D)/(2*D);h=np.sqrt(np.maximum(a*a-x*x,0));fw=np.cross(hx,e);fw*=np.sign((fw*np.einsum('nij,j->ni',DR,[0,-1,0])).sum(1,keepdims=True));k=Hp+e*x[:,None]+fw*h[:,None]
    fr=lambda y:(lambda y:np.stack([hx,y,np.cross(hx,y)],-1))(unit(y));G[:,I[F+'UpperLeg']]=fr(k-Hp);G[:,I[F+'LowerLeg']]=fr(Hp+e*D[:,None]-k);G[:,I[F+'KneeHelper']]=arma.sl(G[:,I[F+'UpperLeg']],G[:,I[F+'LowerLeg']],np.full(len(G),.5))

MX={}
def knee(G,H,T,keys=(),sg=4.,pisa=False):
    """a leg in the air never snaps straight: the last degree of the knee is eased (joins and planted feet untouched)"""
    from h_rt import mc
    n=len(G);t=np.arange(n);w=np.ones(n)
    for k in {0,n-1,*keys}: w=w*smooth(np.abs(t-k)/10)
    G=G.copy();ch=False
    for k,F in FULL.items():
        a,b=T.LT[k],T.LS[k];L=a+b;iU,iL,iF=(T.I[F+x] for x in('UpperLeg','LowerLeg','Foot'));d=H[:,iF]-H[:,iU];D=np.linalg.norm(d,axis=1);c=T.clear(k,G,H);ww=w*smooth((c-.012)/.035);ww=-__import__('scipy.ndimage',fromlist=['x']).maximum_filter1d(-ww,11,origin=-5,mode='nearest') if 0 else np.min(np.stack([np.r_[ww[j_:],np.full(j_,ww[-1])] for j_ in range(0,13,2)]),0);ww=gf(ww,3,mode='nearest')*w;ww=w*.9 if pisa else ww;th=np.arccos(np.clip((D*D-a*a-b*b)/(2*a*b),-1,1));ts=gf(th,sg,mode='nearest');near=smooth((np.radians(50)-th)/np.radians(25));near=gf(near,4,mode='nearest');t2=th+ww*near*(ts-th);D2=np.sqrt(a*a+b*b+2*a*b*np.cos(t2));MX[F]=float(np.abs(D-D2).max())
        if np.abs(D-D2).max()<2e-4: continue
        ch=True;e=unit(d);x=(a*a-b*b+D2*D2)/(2*D2);h=np.sqrt(np.maximum(a*a-x*x,0));hx=G[:,iU,:,0];hx=unit(hx-(hx*e).sum(1,keepdims=True)*e);fw=np.cross(hx,e);kn=H[:,iL]-H[:,iU];fw=fw*np.sign(np.median((fw*kn).sum(1)));k1=e*x[:,None]+fw*h[:,None];fr=lambda y:(lambda y:np.stack([hx,y,np.cross(hx,y)],-1))(unit(y));x0=(a*a-b*b+D*D)/(2*D);h0=np.sqrt(np.maximum(a*a-x0*x0,0));k0=e*x0[:,None]+fw*h0[:,None]
        # as a correction over what was there
        G[:,iU]=fr(k1)@tr(fr(k0))@G[:,iU];G[:,iL]=fr(e*D2[:,None]-k1)@tr(fr(e*D[:,None]-k0))@G[:,iL];G[:,T.I[F+'KneeHelper']]=arma.sl(G[:,iU],G[:,iL],np.full(n,.5))
    return (G,T.fk(G,H[:,0],H[:,T.I['Hips']])) if ch else (G,H)

def headlead(d,lead,gainh):
    """turning on the spot: who looks first and then turns, and who turns all in one piece"""
    o=dict(d);G=np.array(d['G'],float);n=len(G);t=np.arange(n);B=rbase()
    def yaw(b): f=np.einsum('nij,kj,k->ni',G[:,I[b]],RR[I[b]],np.array([0,-1.,0]));y=np.degrees(np.unwrap(np.arctan2(f[:,0],-f[:,1])));return y
    h,c=yaw('Head'),yaw('UpperChest');h=h-360*np.round((h[0]-c[0])/360);g=smooth(t/20)*smooth((n-1-t)/20);tt=np.clip(t+lead*g,0,n-1);h2=np.interp(tt,t,h);r=h2-c;r=70*np.tanh(r/70)*g+r*(1-g);h3=c+r*(1+(gainh-1)*g);da=gf(h3-h,4,mode='nearest')*smooth(t/10)*smooth((n-1-t)/10)
    for b,w in(('Neck',.5),('Head',1.)): G[:,I[b]]=Ro.from_euler('z',(da*w)[:,None],degrees=True).as_matrix()@G[:,I[b]]
    o['G']=G;o['H']=B.fk(G,np.array(d['H'][:,0],float),np.array(d['H'][:,I['Hips']],float));return o
