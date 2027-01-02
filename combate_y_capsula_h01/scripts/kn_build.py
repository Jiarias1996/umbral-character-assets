"""knife: guard, blade control, and move() of the punches with a knife in the right hand. kn_build.py clip [clip ...]   -> KN/cmp"""
import sys;sys.path.insert(0,'/home/claude/scripts')
import pk_build as B
from pk_build import *
import kn_prop
from scipy.optimize import least_squares
import gp_build as _GB
_sl0=sl
def slc(A,B_,w):
    """blend along time without the jump of 360 degrees when two poses pass through opposite orientations"""
    if A.ndim<3 or len(A)<3: return _sl0(A,B_,w)
    rv=Ro.from_matrix((tr(A)@B_).reshape(-1,3,3)).as_rotvec().reshape(len(A),-1,3);m=np.linalg.norm(rv,axis=2,keepdims=True);alt=rv*(1-2*np.pi/np.maximum(m,1e-9))
    if m.max()>2.2:
        ww=np.broadcast_to(w,A.shape[:-2]).reshape(len(A),-1).mean(1);a=int(np.argmin(np.abs(ww-.5)))      # the branch is chosen where the blend happens
        for rg,d in((range(a+1,len(rv)),-1),(range(a-1,-1,-1),1)):
            for t in rg: k=np.linalg.norm(alt[t]-rv[t+d],axis=1)<np.linalg.norm(rv[t]-rv[t+d],axis=1);rv[t][k]=alt[t][k]
    return A@Ro.from_rotvec((rv*np.broadcast_to(w,A.shape[:-2]).reshape(len(A),-1,1)).reshape(-1,3)).as_matrix().reshape(A.shape)
sl=slc;_GB.sl=slc
def soft(G,sig=1.5,who=('Left','Right')):
    L=LOC(G)
    for i,b in enumerate(N):
        if b.startswith(who) and any(k in b for k in('Shoulder','UpperArm','LowerArm','Hand')) and 'Twist' not in b: x=L[:,i];u,_,v=np.linalg.svd(gf(x,sig,axis=0,mode='nearest'));y=u@v;y[0]=x[0];y[-1]=x[-1];L[:,i]=y
    return GLO(L)
KN=W+'KN/';OUT=KN+'cmp/';REF=KN+'ref/'
GRIP=np.load(KN+'src/grip.npz');KNIFE=GRIP['KNIFE'];WS=I['WeaponSocket_R'];WL=IL[WS]
BP=kn_prop.points()@KNIFE[:3,:3].T+KNIFE[:3,3];TIPS=KNIFE[:3,:3]@[0,-.0045*-1*-1,kn_prop.ZT]+KNIFE[:3,3];BL_,ED_=KNIFE[:3,2],KNIFE[:3,1]        # in the socket
def knifepts(G,H,pts=BP): return H[:,WS][:,None]+np.einsum('nij,pj->npi',G[:,WS],pts)
def tip(G,H): return knifepts(G,H,TIPS[None])[:,0]
# ---- blade in the collision tools: the knife counts as part of the right arm
_sk=skinv;_RA=PC.ARM['Right'];KNFAT=np.concatenate([BP,BP[:25]+ED_*.010,BP[25:50]-ED_*.010,BP[50:]+KNIFE[:3,0]*.010,BP[50:]-KNIFE[:3,0]*.010,(np.array([[0,0,-.066]])@KNIFE[:3,:3].T+KNIFE[:3,3])])
def skink(G,H,idx):
    Y=_sk(G,H,idx)
    return np.concatenate([Y,knifepts(G,H,KNFAT)],1) if idx is _RA or (len(idx)==len(_RAP) and np.array_equal(idx,_RAP)) else Y
_RAP=np.where(SW[:,PC.ARMV['Right']].sum(1)>.9)[0][::4];PC.skin=skink
# ---- hands
R_F=[i for i in FING if N[i].startswith('Right')];L_F=[i for i in FING if N[i].startswith('Left')]
def openhand(c=(14,24,14),sp=6,th=(6,8)):
    L=IL.copy()
    for i in FING:
        b=N[i];rr=RR[par[i]].T@RR[i];sg=1 if b.startswith('Left') else -1
        if 'Thumb' in b: L[i]=IL[i]@eu('x',-th[0] if 'Metacarpal' not in b else 0);continue
        k=dict(Index=.7,Middle=.95,Ring=1.15,Little=1.3)[next(f for f in('Index','Middle','Ring','Little') if f in b)];s=dict(Index=-1.,Middle=-.2,Ring=.6,Little=1.5)[next(f for f in('Index','Middle','Ring','Little') if f in b)]
        L[i]=rr@(eu('z',-sg*s*sp) if 'Proximal' in b else np.eye(3))@eu('x',-k*c[0 if 'Proximal' in b else 1 if 'Intermediate' in b else 2])
    return L
POSE=dict(idle=IL,fist=FIST,cover=openhand(),open=openhand((2,8,6),9),claw=openhand((28,48,30),5),grab=openhand((52,62,38),2),grip=GRIP['L'],loose=np.load(KN+'src/grip_loose.npz')['L'])
def fingk(n,kr,kl):
    out=np.repeat(IL[None],n,0)
    for ks,idx in((kr,R_F),(kl,L_F)):
        for (a,p),(b,q) in zip(ks,ks[1:]):
            for f in range(max(a,0),min(b,n-1)+1):
                for m,i in enumerate(idx):
                    lag=.10*(('Ring' in N[i])*1+('Little' in N[i])*1.6+('Middle' in N[i])*.5);u=smooth5(np.array((f-a)/max(b-a,1)*(1+.16)-lag));out[f,i]=sl(POSE[p][i][None],POSE[q][i][None],float(u))[0]
    return out
# ---- blade: orientation of the hand against the forearm inside human limits
HX=RR[I['RightLowerArm']].T@RR[I['RightHand']];SH=RR[I['RightHand']].T@RR[WS]@np.eye(3)
SOCKL=WL                                 # socket in the hand, the one helpers() uses
LIM=dict(tw=(-85.,80.),fl=(-42.,36.),dv=(-32.,16.))
def handloc(tw,fl,dv): return eu('y',tw)@HX@eu('z',dv)@eu('x',fl)
def handang(L):
    q=least_squares(lambda a:(handloc(*a)-L).ravel(),[0,0,0],method='lm');return q.x
def solveblade(LA,bl,ed,we=.35,x0=(0,0,0),wb=1.):
    bl=unit(np.asarray(bl,float));ed=None if ed is None else np.asarray(ed,float);ed=None if ed is None else unit(ed-bl*(ed@bl))
    def r(a):
        S=LA@handloc(*a)@SOCKL;o=[2*wb*(S@BL_-bl)];
        if ed is not None: o.append(2*we*(S@ED_-ed))
        o.append((np.asarray(a)-[x0[0],x0[1]*.4,x0[2]*.4-4])*[.0045,.009,.009]);return np.concatenate(o)
    lo=np.array([LIM[k][0] for k in('tw','fl','dv')]);hi=np.array([LIM[k][1] for k in('tw','fl','dv')]);b=min((least_squares(r,np.clip(np.array(x,float),lo+1,hi-1),bounds=(lo,hi),diff_step=1e-3) for x in((0,0,0),(-60,0,0),(50,0,0),x0)),key=lambda z:z.cost);S=LA@handloc(*b.x)@SOCKL
    return b.x,np.degrees(np.arccos(np.clip(S@BL_@bl,-1,1))),None if ed is None else np.degrees(np.arccos(np.clip(S@ED_@ed,-1,1)))
def blade(G,P,keys,a0,a1,verb=True):
    """keys [(frame, blade dir, edge dir | 'v' | None)]; a0,a1 angles of the hand in the first and last pose. The three angles are interpolated, so the wrist always stays inside its range"""
    n=len(G);H=FK(G,P,P*0);v=np.gradient(H[:,I['RightHand']],axis=0);K=[(0,a0)]
    for f,bl,*r_ in keys:
        if not r_: K.append((f,np.array(bl,float)));continue
        ed,*ww=r_
        wb,we=(list(ww)+[1.,.35][len(ww):])[:2]
        if isinstance(ed,str): ed=v[f]*(1 if ed=='v' else -1)
        x,e1,e2=solveblade(G[f,I['RightLowerArm']],bl,ed,we,K[-1][1],wb);K.append((f,x));verb and print('   filo',f,'antebrazo',G[f,I['RightLowerArm'],:,1].round(1),'giro/flex/desv',np.round(x).astype(int),'error hoja',round(e1),'filo',None if e2 is None else round(e2))
    K.append((n-1,a1));A=np.stack([PchipInterpolator([k for k,_ in K],[x[j] for _,x in K])(np.arange(n)) for j in range(3)],1);A=gf(A,2.2,axis=0,mode='nearest');A[0]=a0;A[-1]=a1
    L=np.stack([handloc(*a) for a in A]);G=G.copy();G[:,I['RightHand']]=G[:,I['RightLowerArm']]@L;return G
ES=6.   # smoothing (frames) of the direction of the elbow: with the arm almost straight it is noise
# ---- arm by inverse kinematics
LA_,LB_=np.linalg.norm(hd('RightLowerArm')-hd('RightUpperArm')),np.linalg.norm(hd('RightHand')-hd('RightLowerArm'))
def armik(G,P,s,wr,pole=None,w=1.):
    """wrist to wr (n,3); pole: direction of the elbow (None: keeps the captured one)"""
    F=full[s];n=len(G);H=FK(G,P,P*0);S=H[:,I[F+'UpperArm']];wr=np.broadcast_to(wr,(n,3));D=wr-S;d=np.linalg.norm(D,axis=1);d=np.clip(d,.12,(LA_+LB_)*.993);y=unit(D);e=H[:,I[F+'LowerArm']]-S if pole is None else np.broadcast_to(np.asarray(pole,float),(n,3));e=e if pole is not None else gf(unit(e-y*(e*y).sum(1)[:,None]),ES,axis=0,mode='nearest');e=unit(e-y*(e*y).sum(1)[:,None]);c=(LA_**2+d**2-LB_**2)/(2*LA_*d);E=S+y*(LA_*c)[:,None]+e*(LA_*np.sqrt(np.maximum(1-c*c,0)))[:,None];W_=S+y*d[:,None];u=unit(E-S);f=unit(W_-E);h=unit(np.cross(u,f));UA,LA=frame(u,h),frame(f,h);L0=tr(G[:,I[F+'LowerArm']])@G[:,I[F+'Hand']];G=G.copy();w=np.broadcast_to(w,(n,))
    a=sl(G[:,I[F+'UpperArm']],UA,w);rel=tr(G[:,I[F+'UpperArm']])@G[:,I[F+'LowerArm']];G[:,I[F+'LowerArm']]=a@sl(rel,tr(UA)@LA,w);G[:,I[F+'UpperArm']]=a;G[:,I[F+'Hand']]=G[:,I[F+'LowerArm']]@L0;return G
# ---- guard
def kguard(): d=np.load(KN+'src/KGUARD.npz');return d['G'],d['P'],d['a']
KGZ=.764
def Knife_Idle():
    """56_04, 226 to 356 (the actor waiting with his hands up), three rounds of different speed and size, under the slow sway of Idle (82_08); arms in another place, by hand"""
    G0,P0=B.Fight_Idle();r=166;G0=face_fwd(G0,GYAW);Lc=LOC(G0);mean=np.stack([Ro.from_matrix(Lc[:,i]).mean().as_matrix() for i in range(len(N))]);dv=Ro.from_matrix((tr(mean)[None]@Lc).reshape(-1,3,3)).as_rotvec().reshape(len(Lc),-1,3);pm=P0.mean(0);dp=P0-pm
    n=624;f=np.arange(n);D=[196,172,256];e=np.cumsum([0]+D);ph=np.zeros(n)
    for k in range(3): u=(f-e[k])/D[k];m=(u>=0)&(u<1);ph[m]=(k%2*0+u[m])*r
    # speed without corners: the phase is smoothed as a whole
    sp=np.concatenate([np.full(d,r/d) for d in D]);sp=gf(sp,22,mode='wrap');ph=np.cumsum(np.r_[0,sp[:-1]]);ph*=3*r/(sp.sum());am=np.concatenate([np.full(d,a) for d,a in zip(D,(1.,.62,.85))]);am=gf(am,28,mode='wrap')
    k_=smooth5((np.arange(r+1)-(r-30))/60);g_=(1-.38*k_)[:,None];dd=dv[:r+1]/g_[...,None];d2=dp[:r+1]/g_;ra=(np.arange(r+1)/r)[:,None];dd=dd-ra[...,None]*(dd[-1]-dd[0]);d2=d2-ra*(d2[-1]-d2[0]);x=ph%r;sv=lambda A,x:sample(A.reshape(len(A),-1),x).reshape(len(x),-1,3);dv=sv(dd,x)*am[:,None,None];dp=sample(d2,x)*am[:,None];leg=[i for i,b in enumerate(N) if any(k in b for k in('Leg','Foot','Toes','Knee'))];armr=[i for i,b in enumerate(N) if b.startswith('Right') and i not in leg];arml=[i for i,b in enumerate(N) if b.startswith('Left') and i not in leg]
    dv[:,armr]=sv(np.concatenate([dd[:r]]*2),(x-7)%r)[:,armr]*(am*.8)[:,None,None];dv[:,arml]=sv(np.concatenate([dd[:r]]*2),(x+5)%r)[:,arml]*(am[::-1]*.9)[:,None,None]
    q=np.linspace(0,len(IG)-1,n+1)[:-1];LI=LOC(IG);ds=Ro.from_matrix((tr(LI[0])[None]@LI[np.round(q).astype(int)]).reshape(-1,3,3)).as_rotvec().reshape(n,-1,3);ds=gf(ds,6,axis=0,mode='wrap');ds[:,leg]=0
    G=GLO(mean[None]@Ro.from_rotvec((dv+.7*ds).reshape(-1,3)).as_matrix().reshape(n,-1,3,3));P=dp*[1,1,.8]+np.array([OFFI[0],OFFI[1],KGZ])+np.array([-.010,-.012,0])
    br=np.sin(2*np.pi*(f/n*3+.1)+.5*np.sin(2*np.pi*f/n))
    for b,a_ in(('Chest',-.5),('UpperChest',-1.2),('Neck',.6),('Head',.4)): G=turn(G,b,eu('x',a_*br))
    G=turn(G,'Spine',eu('x',np.full(n,5.)));G=turn(G,'UpperChest',eu('x',np.full(n,4.)));G=turn(G,'LeftShoulder',eu('y',np.full(n,-5.)));G=turn(G,'RightShoulder',eu('y',np.full(n,4.)))
    # arms: the mean goes to its mark, the captured deviation of each wrist stays (60 per cent)
    for s,(mk,pole) in ARMG.items():
        H=FK(G,P,P*0);w=H[:,I[full[s]+'Hand']];c=H[:,I['UpperChest']];R_=w-c;dev=R_-R_.mean(0);G=armik(G,P,s,c+np.array(mk)+dev*.55+np.array([.004*np.sin(2*np.pi*f/n*2+1),.005*np.sin(2*np.pi*f/n+2.),.004*np.sin(2*np.pi*f/n*3)]).T,pole)
    H=FK(G,P,P*0);a,e1,e2=solveblade(G[0,I['RightLowerArm']],BLG,EDG);print('guardia: mano',np.round(a),'error hoja/filo',e1,e2);wv=lambda k,p:np.sin(2*np.pi*(f/n*k+p));A=a+np.stack([3.5*wv(2,.1)+2*wv(5,.4),2.5*wv(3,.3)+1.2*wv(7,.2),2.*wv(2,.6)+1.*wv(5,.9)],1)
    G[:,I['RightHand']]=G[:,I['RightLowerArm']]@np.stack([handloc(*x) for x in A]);hl=lefthand(G);G[:,I['LeftHand']]=G[:,I['LeftLowerArm']]@hl@eu('x',2.5*wv(2,.35)+1.5*wv(5,.1))@eu('z',2*wv(3,.7))
    G=gaze(np.concatenate([G]*3),0,-6,keep=.9)[n:2*n];G=turn(G,'Head',Rz(np.radians(4.*np.exp(-((f-395)/34.)**2)-3.5*np.exp(-((f-150)/40.)**2))));G=np.concatenate([G,G[:1]]);P=np.concatenate([P,P[:1]])
    fg=fingk(n+1,[(0,'grip'),(210,'grip'),(236,'loose'),(262,'grip'),(470,'grip'),(486,'loose'),(506,'grip'),(n,'grip')],[(0,'cover'),(120,'cover'),(170,'open'),(300,'claw'),(430,'cover'),(520,'claw'),(n,'cover')]);fg[-1]=fg[0]
    G=helpersf(G,fg);G,_=PC.unclip(G,FK(G,P,P*0),rounds=6,step=6,lock=-1);pl={s:[(0,n+1,GM[s],GY[s])] for s in'LR'};G[-1]=G[0]
    G,tg,pw=feet(G,P,pl);G,P,_=floorfix(G,P,tg,pw);G=helpersf(G,fg);G[-1]=G[0];P[-1]=P[0]
    aa=handang(tr(G[0,I['RightLowerArm']])@G[0,I['RightHand']]);np.savez(KN+'src/KGUARD.npz',G=G[0],P=P[0],a=aa);H=save(OUT+'Knife_Idle.npz',G,P,np.zeros((n+1,3)),grip=1);t=tip(G,H);print('punta',t[0].round(3),'mano D',H[0,I['RightHand']].round(3),'mano I',H[0,I['LeftHand']].round(3),'rodillas',[kneeflex(G,F).round().min() for F in full.values()])
ARMG=dict(R=((-.180,-.290,-.180),(-.55,.55,-.75)),L=((.080,-.345,-.010),(.70,.15,-.85)))      # wrists from UpperChest; elbow side
BLG=(.22,-.84,.50);EDG=(.0,-.45,-.85)
def lefthand(G): return np.broadcast_to(RR[I['LeftLowerArm']].T@RR[I['LeftHand']],(len(G),3,3))@eu('x',16.)@eu('y',LHR)
LHR=0.
if __name__=='__main__':
    import kn_moves as M
    for k in sys.argv[1:]: print('##',k);(Knife_Idle if k=='guard' else getattr(M,k))()
