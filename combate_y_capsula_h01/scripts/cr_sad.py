"""resigned: pose sitting and everything that leaves from it"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from cr_lib import *
import cr_lib
ANK=dict(L=np.array([.135,-.395]),R=np.array([-.150,-.455]));FYAW=dict(L=np.radians(9.),R=np.radians(-13.))      # ankles (from the pelvis, plus OFFI) and yaw of the feet, sitting
ANKZ={s:float(RH[I[full[s]+'Foot'],2]-V[SOLE[s],2].min()+.003) for s in'LR'};print('suela en reposo mm',{s:round(float(V[SOLE[s],2].min()*1000),1) for s in'LR'})
def footflat(G,yaw,which='LR'):
    for s in which:
        F=full[s];D=Rz(np.broadcast_to(yaw[s],(len(G),)));G[:,I[F+'Foot']]=D@RR[I[F+'Foot']];G[:,I[F+'Toes']]=D@RR[I[F+'Toes']]
    return G
SEAT=['Hips','LeftUpperLeg','RightUpperLeg']
def seated(G,P,ank=None,yaw=None,z=None):
    """sitting body: the seat rests on the floor, the ankles on their marks"""
    n=len(G);ank=ank or {s:np.broadcast_to(np.r_[ANK[s]+OFFI[:2],ANKZ[s]],(n,3)) for s in'LR'};yaw=yaw or FYAW;G=footflat(G.copy(),yaw);P=P.copy()
    for k in range(3):
        q=lowz(G,P,SEAT);P[:,2]-=gf(q,2,mode='nearest') if n>1 else q
        x0=P.copy();G,P=legs(G,P,ank,bend=7.);P[:,2]=x0[:,2];G=helpers2(G)
    return G,P
def SITpose(dbg=False):
    """114_16 frame ~800: sitting with the knees up, looking ahead. By hand: feet placed, forearms on the knees, hands hanging"""
    m=cap('114_16',330,960,[(0,796),(8,804)],stand=(10,300),face=796);G=m['G'][4:5];L=LOC(G)
    Gh=eu('x',np.array([-24.]))@RR[1];L[:,1]=sl(Gh,G[:,1],np.array([.0]))
    for b,a in(('Spine',17.),('Chest',18.),('UpperChest',11.),('Neck',10.),('Head',12.)): i=I[b];L[:,i]=RR[par[i]].T@eu('x',np.array([a]))@eu('y',np.array([1.2]))@eu('z',np.array([-1.5]))@RR[i]
    for F in full.values(): i=I[F+'Shoulder'];L[:,i]=RR[par[i]].T@eu('x',np.array([6.]))@RR[i]
    for F,sg in(('Left',1),('Right',-1)): L[:,I[F+'UpperLeg']]=RR[1].T@eu('y',np.array([-sg*6.]))@eu('x',np.array([-95.]))@RR[I[F+'UpperLeg']]
    G=GLO(L);P=OFFI[None]+[0,0,.1];G=helpers(G);G,P=seated(G,P);H=fk(G,P);print('rodillas',H[0,I['LeftLowerLeg']].round(3),H[0,I['RightLowerLeg']].round(3),'hombros',H[0,I['LeftUpperArm']].round(3),'pelvis',P.round(3),[kneeflex(G,F).round() for F in full.values()])
    G=arms_knees(G,P);G=setf(G,curls(1,L=((0,.25),(1,.25)),R=((0,.18),(1,.18)),amp=0));posesave('SITB',G[0],P[0]);put('zz_SIT',np.repeat(G,2,0),np.repeat(P,2,0));return G,P
WR=dict(Left=dict(pos=(.085,-.115,.60),fing=(-.35,-.8,-.55),palm=(-.15,.45,-.9),el=(1,-.1,-.5)),Right=dict(pos=(-.085,-.105,.60),fing=(.45,-.72,-.6),palm=(.1,.5,-.9),el=(-1,-.1,-.5)))
def arms_knees(G,P,w=1.,it=5,only=('Left','Right'),**kw):
    """forearms lying on the knees: the wrists just in front of them"""
    H=fk(G,P);n=len(G)
    for F in only:
        r=WR[F];kn=H[:,I[F+'LowerLeg']];sg=1 if F=='Left' else -1;T=kn+np.array([-sg*.045,-.085,.085]);Rh=handrot(F,wdir(G,None,r['fing']),wdir(G,None,r['palm']));G=armik(G,P,F,T,w,Rh,wdir(G,'UpperChest',r['el']))
        G=press(G,P,F,np.ones(n)*w,'legs','fore',it=it,step=3,**kw)
    return G
def S0(): return poseload('SIT0')
def knee_t(G,P,F,base=None):
    """wrist, hand and elbow as in the sitting pose, carried by the shin"""
    g,p=base or S0();g=g[None];p=p[None];h=fk(g,p);b=I[F+'LowerLeg'];H=fk(G,P);M=G[:,b]@tr(g[0,b]);T=H[:,b]+np.einsum('nij,j->ni',M,h[0,I[F+'Hand']]-h[0,b]);Rh=M@g[0,I[F+'Hand']];a,c,w=h[0,I[F+'UpperArm']],h[0,I[F+'LowerArm']],h[0,I[F+'Hand']];e=unit(w-a);k=c-a;k=unit(k-(k@e)*e);u=I['UpperChest'];el=np.einsum('nij,j->ni',G[:,u]@tr(g[0,u]),k);return T,Rh,el
def target(G,P,F,at,pos,fing,palm,el,wrist=False,elb='UpperChest'):
    H=fk(G,P);Rh=handrot(F,wdir(G,at,fing),wdir(G,at,palm));C=world(G,H,at,pos);return (C if wrist else wristfor(F,C,Rh)),Rh,wdir(G,elb,el)
def capt(G,P,F,m,at='Head'):
    """the captured hand, relative to a bone of the capture (the head)"""
    Gs,Ps=m['G'],m['P'];Hs=fk(Gs,Ps);H=fk(G,P);b=I[at];M=G[:,b]@tr(Gs[:,b]);T=H[:,b]+np.einsum('nij,nj->ni',M,Hs[:,I[F+'Hand']]-Hs[:,b]);e=unit(Hs[:,I[F+'Hand']]-Hs[:,I[F+'UpperArm']]);k=Hs[:,I[F+'LowerArm']]-Hs[:,I[F+'UpperArm']];k=unit(k-(k*e).sum(1)[:,None]*e);u=I['UpperChest'];return T,M@Gs[:,I[F+'Hand']],np.einsum('nij,nj->ni',G[:,u]@tr(Gs[:,u]),k)
def arms(G,P,F,tg,bump=None,base=None,w0=1.):
    """tg: [(weight n, (T,Rh,el))] over the hand lying on the knee; the passages are made in the joints"""
    n=len(G);T,Rh,el=knee_t(G,P,F,base);G0=armik(G,P,F,T,1.,Rh,el);L=LOC(G0)
    for w,(t,r,e) in tg:
        Lt=LOC(armik(G0,P,F,t,1.,r,e))
        for b in('UpperArm','LowerArm','Hand'): i=I[F+b];L[:,i]=slc(L[:,i],Lt[:,i],w)
    G=helpers2(GLO(L))
    if bump is not None: H=fk(G,P);G=armik(G,P,F,H[:,I[F+'Hand']]+bump,1.)
    return G
def sitloop(n,src=('82_05',20,1500),K=90,gain=1.,hz=3,bones=('Spine','Chest','UpperChest','Neck','Head')):
    """drift of a person sitting on the floor, closed in a loop of n frames -> rotation vectors per bone"""
    m=cap(src[0],src[1],src[2],stand=(src[1],src[2]),hz=hz);L=LOC(m['G']);o={}
    for b in bones:
        x=L[:n+K,I[b]];d=Ro.from_matrix(Ro.from_matrix(x).mean().as_matrix().T@x).as_rotvec();w=smooth5((np.arange(n)-(n-K))/K)[:,None];y=d[K:n+K].copy();y=y*(1-w)+np.r_[np.zeros((n-K,3)),d[:K]]*w;y=np.r_[y,y[:1]];o[b]=np.clip(y,-.16,.16)*gain
    return o
def addrot(G,o,w=1.):
    L=LOC(G)
    for b,d in o.items(): i=I[b];L[:,i]=L[:,i]@Ro.from_rotvec(d*np.broadcast_to(w,(len(G),))[:,None]).as_matrix()
    return GLO(L)
def breath(G,t,a,sob=None):
    """t phase 0..1 (inhale up), a degrees"""
    G=overlay(G,[]);n=len(G);b=a*t
    for bn,k in(('Chest',-.35),('UpperChest',-.8),('Neck',.45),('Head',.35)): G=turn(G,bn,eu('x',k*b))
    for F,sg in(('Left',1),('Right',-1)): G=turn(G,F+'Shoulder',eu('y',-sg*.9*b))
    return G
def breaths(n,times,cyc=False):
    """times: [(start s, rise s, fall s, size)]"""
    y=np.zeros(n);f=np.arange(n)/120
    for a,r,d,s in times: y+=s*smooth5((f-a)/r)*(1-smooth5((f-a-r*1.08)/d))
    return y
def base(n): g,p=S0();return np.repeat(g[None],n,0),np.repeat(p[None],n,0)
def sitbody(G,P,hip=None,ank=None,yaw=None,hipz=()):
    """the trunk moves over a seat that stays; hip: [(axis, keys)] small turns of the pelvis"""
    n=len(G);L=LOC(G);
    if hip:
        for ax,ks in hip: L[:,1]=eu(ax,key(n,*ks))@L[:,1]
        # the trunk keeps part of its own attitude
        G=GLO(L)
    return seated(G,P,ank,yaw)
def lastsit(nm,G,P,fg,cont=(),press_=(),cyc=False,apartR=False,**x):
    G=setf(G,fg);Z=S0()
    for F,w,surf,part,*r in press_:
        if F=='stack': G=stack(G,P,w,surf,part,cyc=cyc);continue
        G=press(G,P,F,w,surf,part,cyc=cyc,**(r[0] if r else {}))
    for _ in range(2):
        G=unclip(G,P,lock=-1 if cyc else 1,rounds=4)
        if apartR: G=helpers2(PC.apart(G.copy(),fk(G,P),'Right',rounds=5,step=4)[0])
    G=setf(G,LOC(G))
    for F,w,surf,part,*r in press_:          # the last word is of the contact
        if F=='stack': G=stack(G,P,w,surf,part,cyc=cyc,it=7)
        elif surf in('head','legs'): G=press(G,P,F,w,surf,part,cyc=cyc,**(r[0] if r else {}))
    if not cyc: G,P=pin(G,P,Z,Z,20,20)
    put(nm,G,P,cont=cont,cyc=cyc,**x);return G,P
SAD='Capsule_Sad_'
def Sit_Idle(n=1320):
    """11 s. Drift of 82_05 (a person sitting on the floor), slow breath, a longer sigh, the head sinks and comes back"""
    g,p=B0=poseload('SITB');G,P=np.repeat(g[None],n+1,0),np.repeat(p[None],n+1,0);G=addrot(G,sitloop(n,gain=.55));b=breaths(n+1,[(.7,1.5,2.2,.9),(4.5,1.2,1.9,.7),(6.6,1.85,2.3,1.25)])
    G=breath(G,b,2.6);G=overlay(G,[('head','x',[(0,0),(300,4),(620,7),(820,-3),(980,2),(n,0)]),('head','z',[(0,0),(360,-5),(600,-6),(900,5),(1120,4),(n,0)]),('torso','x',[(0,0),(500,2),(860,-1.5),(1010,2.5),(n,0)]),('torso','y',[(0,0),(420,1.2),(1000,-1.2),(n,0)])])
    G=settlefirst(G);G,P=sitbody(G,P);
    for F in full.values(): G=arms(G,P,F,[],base=B0)
    fg=curls(n+1,L=((0,.25),(430,.12),(700,.36),(n,.25)),R=((0,.18),(260,.3),(820,.1),(n,.18)),seed=3,amp=.04,cyc=True);w=np.ones(n+1)
    G=press(G,P,'Left',w,'legL','fore',cyc=True);G=press(G,P,'Right',w,'legR','fore',cyc=True)
    G[-1]=G[0];P[-1]=P[0];G=setf(G,fg);G=unclip(G,P,lock=-1,rounds=3);G[-1]=G[0];posesave('SIT0',G[0],P[0]);put(SAD+'Sit_Idle',G,P,cyc=True,cont=[(0,n,'foreL','legL'),(0,n,'foreR','legR')])
def settlefirst(G):
    return G
TORSO=('Spine','Chest','UpperChest','Neck','Head','LeftShoulder','RightShoulder')
def capd(src,keys,bones=TORSO,gain=1.,hz=8,stand=None,face=None,mirror=False,close=True,hp=None):
    """captured rotations of the trunk and head, from its first frame; close: what is left at the end fades out"""
    m=cap(src[0],src[1],src[2],keys,stand=stand or(src[1],src[2]),face=face,hz=hz,mirror=mirror);L=LOC(m['G']);o={};n=len(L);u=smooth5(np.arange(n)/(n-1))[:,None]
    for b in bones:
        x=L[:,I[b]];d=Ro.from_matrix(x[0].T@x).as_rotvec()
        if hp: d=d-gf(d,hp,axis=0,mode='nearest');e=np.minimum(1,np.minimum(np.arange(n),n-1-np.arange(n))/20)[:,None];d=d*e
        elif close: d=d-d[-1]*u
        if not hp: d=gf(d,2.5,axis=0,mode='nearest');d=d-d[0]*(1-u)-d[-1]*u if close else d-d[0]
        o[b]=d*(gain[b] if isinstance(gain,dict) and b in gain else gain if not isinstance(gain,dict) else gain.get('',1.))
    return o,m
def idlelayer(n,w=1.,k0=0):
    """the sitting drift keeps going under the gesture (fades at both ends)"""
    o=sitloop(1320,gain=.5);e=ramp(n,0,40,n-41,n-1)*w;return {b:(np.roll(d[:-1],-k0,0)[np.arange(n)%1320]-0)*e[:,None] for b,d in o.items()}
from scipy.spatial import cKDTree
HA=np.where(SW[:,I['Head']]>.9)[0];HA=HA[V[HA,1]<.1][::2]
def headgap(G,P,f,surf=('armL','armR')):
    """smallest distance skin to skin, head - arms (no sign)"""
    g=G[f:f+1];h=fk(g,P[f:f+1]);Y=skinv(g,h,HA)[0];return min(cKDTree(skinv(g,h,SURF[q][0])[0]).query(Y)[0].min() for q in surf)
def Sit_Sob(n=980):
    """8.2 s. Forearms crossed on the knees, face hidden in them, sobs of 79_72 (crying) on trunk, neck and shoulders"""
    w=ramp(n,40,170,n-190,n-40);wa=ramp(n,26,120,n-170,n-50);G0,P0=base(n);G0=addrot(G0,idlelayer(n))
    o,_=capd(('79_72',60,880),[(0,110),(n-1,850)],gain=1.15,hp=26,hz=14);sb=ramp(n,130,200,n-230,n-120)
    b=breaths(n,[(.25,.7,.9,1.1)]+[(1.9+.62*i+.06*(i%3),.16,.34,.55+.25*((i*7)%3)) for i in range(7)]+[(n/120-1.75,.8,1.0,1.3)])
    def body(k):
        G=overlay(G0,[('torso','x',[(0,0),(22,-3),(40,-2)]+[(t,k*x) for t,x in((100,8),(170,17),(330,18),(520,16.5),(700,18),(n-190,17))]+[(n-90,3),(n-45,-2.5),(n-1,0)]),('head','x',[(0,0),(22,-4),(60,2),(165,17),(n-200,18),(n-110,8),(n-50,-3),(n-1,0)]),('head','z',[(0,0),(60,-3),(170,7),(n-200,9),(n-60,-4),(n-1,0)]),('torso','y',[(0,0),(170,-2),(n-190,-2.5),(n-1,0)])])
        G=addrot(G,o,sb);G=breath(G,b,3.2);return sitbody(G,P0)
    def hands(G,P):
        H=fk(G,P);KL,KR=H[:,I['LeftLowerLeg']],H[:,I['RightLowerLeg']]
        tl=(KR+np.array([.035,.005,.078]),handrot('Left',wdir(G,None,(-1,-.25,-.12)),wdir(G,None,(.05,.15,-1))),wdir(G,None,(.8,-.15,-.35)))
        tr_=(KL+np.array([-.03,-.085,.135]),handrot('Right',wdir(G,None,(1,-.25,-.1)),wdir(G,None,(-.05,.25,-1))),wdir(G,None,(-.8,-.2,-.3)))
        G=arms(G,P,'Left',[(wa,tl)],bump=np.outer(ramp(n,26,70,80,130)+ramp(n,n-175,n-120,n-110,n-60),[0,-.02,.05]));G=arms(G,P,'Right',[(np.roll(wa,9),tr_)],bump=np.outer(ramp(n,35,80,90,140)+ramp(n,n-165,n-110,n-100,n-50),[0,-.03,.08]));return G
    k=-.3
    while k<1.6:          # with the arms already one over the other, how far can the head come down
        G,P=body(k);T=hands(G,P);d=[]
        for f in(300,420,560,700): q=slice(f,f+2);t=T[q];o1=np.ones(2);t=press(t,P[q],'Left',o1,'legs','fore',it=4,verb=False);t=stack(t,P[q],'Right','Left',o1,it=5);d.append(headgap(t,P[q],0))
        d=min(d);print('  cara-brazos mm',round(d*1000),'k',round(k,2))
        if d<.016: break
        k+=max(.03,min(.25,(d-.012)*2.5))
    G=T
    fg=curls(n,L=((0,.25),(150,.42),(400,.55),(n-200,.35),(n,.25)),R=((0,.18),(160,.5),(420,.38),(n-200,.5),(n,.18)),seed=5)
    W1=(wa>.99)*1.;lastsit(SAD+'Sit_Sob',G,P,fg,press_=[('Left',1-np.minimum(1,ramp(n,20,40,n-62,n-42)),'legL','fore'),('Left',wa**2,'legs','fore'),('stack','Right','Left',np.roll(wa,9)**2)],cont=[(190,n-200,'foreL','legs'),(190,n-200,'foreR','armL'),(200,n-220,'head','arms')])
def Sit_Hold_Head(n=1020):
    """8.5 s. Both hands grab the head, the trunk rocks (79_72 crying: trunk and trembling of the head), lets go"""
    wl=ramp(n,24,150,n-210,n-60);wr=ramp(n,44,178,n-180,n-36);G,P=base(n);G=addrot(G,idlelayer(n));o,m=capd(('79_72',60,880),[(0,70),(200,240),(n-200,640),(n-1,870)],gain=dict({'':.45},Head=.5,Neck=.45),hz=9);G=addrot(G,o)
    G=overlay(G,[('torso','x',[(0,0),(26,-3),(160,6),(300,10),(390,5),(480,10),(570,4.5),(660,9.5),(760,7),(n-150,2),(n-60,-2),(n-1,0)]),('head','x',[(0,0),(26,-5),(160,5),(420,9),(740,5),(n-90,-4),(n-1,0)]),('head','y',[(0,0),(200,-4),(380,5),(520,-5),(690,4),(n-120,0),(n-1,0)])]);G=breath(G,breaths(n,[(.3,.8,1.2,1.2),(3.0,.5,.9,.8),(4.8,.5,.8,.9),(n/120-1.9,.9,.9,1.3)]),3.);G,P=sitbody(G,P)
    sl_=key(n,(0,0),(330,0),(470,.03),(640,.005),(n,0))[:,None]*np.array([0,1.,.3])
    L_=target(G,P,'Left','Head',(.095,.005,1.645),(-.25,.55,.8),(-1,-.1,-.25),(.8,-.9,-.5));R_=target(G,P,'Right','Head',(-.095,-.012,1.625),(.2,.45,.85),(1,-.15,-.2),(-.8,-.9,-.5));M=G[:,I['Head']]@RR[I['Head']].T;off=np.einsum('nij,nj->ni',M,sl_);L_=(L_[0]+off,)+L_[1:];R_=(R_[0]+off*.7,)+R_[1:]
    G=arms(G,P,'Left',[(wl,L_)],bump=np.outer(ramp(n,30,80,90,145)+ramp(n,n-205,n-140,n-130,n-70),[.03,-.07,0]));G=arms(G,P,'Right',[(wr,R_)],bump=np.outer(ramp(n,50,100,110,170)+ramp(n,n-175,n-120,n-110,n-50),[-.03,-.075,0]))
    fg=curls(n,L=((0,.25),(100,-.1),(190,.3),(420,.5),(600,.28),(n-210,.35),(n-130,.05),(n,.25)),R=((0,.18),(130,-.1),(215,.35),(380,.25),(560,.52),(n-180,.3),(n-100,.0),(n,.18)),seed=8)
    lastsit(SAD+'Sit_Hold_Head',G,P,fg,press_=[('Left',wl**2,'head','hand'),('Right',wr**2,'head','hand')],cont=[(160,n-220,'handL','head'),(190,n-190,'handR','head')])
def Sit_Look_Out(n=940):
    """7.8 s. 82_05 (sitting on the floor): looks to one side, to the other, and lets the head fall"""
    o,m=capd(('82_05',10,2000),[(0,262),(120,395),(330,640),(440,760),(700,1210),(n-130,1700),(n-1,1960)],gain=dict({'':.8},Head=.62,Neck=.62,Chest=.7));G,P=base(n);G=addrot(G,idlelayer(n,.6));G=addrot(G,o)
    G=overlay(G,[('head','x',[(0,0),(24,3),(100,-26),(300,-31),(430,-27),(680,-33),(n-190,-20),(n-80,5),(n-30,2.5),(n-1,0)]),('torso','x',[(0,0),(100,-4),(600,-5),(n-120,2.5),(n-1,0)])]);G=breath(G,breaths(n,[(.5,1.,1.4,.9),(3.6,1.1,1.5,.8),(5.5,.9,1.6,1.4)]),3.);G,P=sitbody(G,P)
    for F in full.values(): G=arms(G,P,F,[])
    fg=curls(n,L=((0,.25),(260,.08),(700,.3),(n,.25)),R=((0,.18),(400,.35),(n-100,.1),(n,.18)),seed=9);w=ramp(n,10,40,n-41,n-10);lastsit(SAD+'Sit_Look_Out',G,P,fg,press_=[('Left',w,'legL','fore'),('Right',w,'legR','fore')],cont=[(0,n,'foreL','legL'),(0,n,'foreR','legR')])
def Sit_Sigh(n=760):
    """6.3 s. Head back, deep breath in, held, long sigh, everything sinks. 82_05 underneath"""
    o,m=capd(('82_05',10,2000),[(0,1200),(n-1,1680)],gain=.5);G,P=base(n);G=addrot(G,idlelayer(n,.5));G=addrot(G,o)
    G=overlay(G,[('torso','x',[(0,0),(60,2),(210,-9),(330,-11),(420,-5),(540,4),(640,2.5),(n-1,0)]),('head','x',[(0,0),(50,3),(190,-44),(320,-52),(400,-44),(520,2),(590,7),(n-60,2),(n-1,0)]),('head','z',[(0,0),(200,4),(420,9),(560,3),(n-1,0)])]);G=breath(G,breaths(n,[(.9,1.75,1.5,2.4),(5.0,.5,.7,.5)]),3.4);G,P=sitbody(G,P,hip=[('x',[(0,0),(220,-3),(350,-3.5),(540,1),(n-1,0)])])
    for F in full.values(): G=arms(G,P,F,[])
    fg=curls(n,L=((0,.25),(250,.45),(420,.05),(n,.25)),R=((0,.18),(270,.4),(450,.02),(n,.18)),seed=10);w=ramp(n,10,40,n-41,n-10);lastsit(SAD+'Sit_Sigh',G,P,fg,press_=[('Left',w,'legL','fore'),('Right',w,'legR','fore')],cont=[(0,n,'foreL','legL'),(0,n,'foreR','legR')])
def Sit_Wipe_Face(n=720):
    """6 s. The right hand wipes one cheek and then the other, sniffs. Timing of the hand from 80_45 / 79_71, path by hand"""
    o,m=capd(('79_71',80,480),[(0,90),(110,160),(420,360),(n-1,470)],gain=.35,hz=10);G,P=base(n);G=addrot(G,idlelayer(n,.6));G=addrot(G,o)
    G=overlay(G,[('torso','x',[(0,0),(40,-2),(140,-3),(400,-2),(n-160,1.5),(n-1,0)]),('head','x',[(0,0),(40,-4),(130,-9),(250,-5),(330,-12),(430,-7),(520,-13),(560,-6),(n-90,2),(n-1,0)]),('head','z',[(0,0),(110,8),(250,14),(300,-4),(430,-16),(510,-4),(n-1,0)]),('head','y',[(0,0),(140,-3),(260,-6),(400,5),(n-200,0),(n-1,0)])]);G=breath(G,breaths(n,[(.25,.5,.7,.8),(4.1,.13,.2,1.1),(4.5,.13,.25,1.3),(4.95,.5,.9,1.)]),3.);G,P=sitbody(G,P)
    w=ramp(n,36,112,452,560);u=smooth5((np.arange(n)-138)/88)-smooth5((np.arange(n)-258)/40)*1;c=smooth5((np.arange(n)-244)/58);v=smooth5((np.arange(n)-322)/104)
    A=target(G,P,'Right','Head',(-.062,-.085,1.585),(.75,.05,.65),(.55,.85,0),(-.7,-.6,-.9));B=target(G,P,'Right','Head',(-.078,-.045,1.535),(.55,.1,.85),(.9,.5,0),(-.7,-.6,-.9));C=target(G,P,'Right','Head',(.045,-.095,1.60),(.95,.2,.3),(-.2,1,.0),(-.8,-.5,-.7));D=target(G,P,'Right','Head',(.060,-.085,1.53),(.9,.25,.25),(-.35,.95,.1),(-.8,-.5,-.7))
    mixt=lambda a,b,q:(a[0]*(1-q)[:,None]+b[0]*q[:,None],sl(a[1],b[1],q),unit(a[2]*(1-q)[:,None]+b[2]*q[:,None]));u=smooth5((np.arange(n)-138)/88);t=mixt(mixt(A,B,u),mixt(C,D,v),c);lift=world(G,fk(G,P),'Head',(0,-.14,1.56))-world(G,fk(G,P),'Head',(0,-.10,1.56));bp=ramp(n,232,268,276,316)
    G=arms(G,P,'Left',[]);G=arms(G,P,'Right',[(w,t)],bump=lift*bp[:,None]+np.outer(ramp(n,40,70,76,110)+ramp(n,466,500,510,552),[-.02,-.05,0]))
    fg=curls(n,L=((0,.25),(300,.12),(n,.25)),R=((0,.18),(100,.05),(200,.12),(330,.02),(440,.15),(560,.3),(n,.18)),seed=12);wl=ramp(n,10,40,n-41,n-10);pw=np.maximum(ramp(n,100,130,236,256),ramp(n,300,322,440,466))
    lastsit(SAD+'Sit_Wipe_Face',G,P,fg,press_=[('Left',wl,'legL','fore'),('Right',pw,'head','hand',dict(step=3))],cont=[(0,n,'foreL','legL'),(132,234,'handR','head'),(324,438,'handR','head')])
# ---------- to the floor and back ----------
SITBACK=.32          # the seat lands this far behind the place where she stood; Stand_Up brings her back to the same spot
def sitmarks(d=(0,0)):
    g,p=S0();b=balls(g[None],p[None]);return {s:b[s][0,:2]+np.array(d) for s in'LR'}
def floorpoint(G,P,F,a,b,d):
    """place on the floor that the arm reaches during the whole support"""
    h=fk(G,P)[a:b,I[F+'UpperArm']];c=(h[:,:2].max(0)+h[:,:2].min(0))/2+np.array(d);e=np.linalg.norm(h-np.r_[c,.09],axis=1);print('   hombro a apoyo m',e.min().round(3),e.max().round(3),'alcance .507');return np.r_[c,0.]
def floorbody(G,P,pl,zs,rot=None):
    """feet on marks, the seat never under the floor; zs weight of the seat on the floor"""
    G,tg,pw=feet(G,P,pl,rot);tg,CL=clearance(tg,pl,len(G));P=P.copy()
    for k in range(7):
        g,p=legs(G,P,tg,pw=pw);z=lowz(helpers2(g),P,SEAT);e=np.where(z<0,-z,-z*zs);P[:,2]+=gf(e,2,mode='nearest') if k<4 else e
    G1,P1,tg=floorfix(G,P,tg,pw,4,CL)
    for _ in range(3): z=lowz(helpers2(G1),P1,SEAT);P1=P1.copy();P1[:,2]+=np.maximum(-z,0);G1,P1=legs(G1,P1,tg,pw={s:0*pw[s] for s in pw})
    return helpers2(G1),P1
def Sit_Down(nm='Sit_Down',A=None,keys=((0,335),(40,372),(120,440),(205,520),(262,580),(330,650),(400,720),(470,790),(620,830))):
    """5.2 s. 114_16 (sit down and stretch): squats, left hand to the floor behind her, sits; then the feet are placed and the arms end on the knees"""
    A=A or IDLE;n=keys[-1][0]+1;m=cap('114_16',300,900,keys,stand=(10,300),face=335);G,P=m['G'],m['P'];f=np.arange(n);gs,ps=S0();D=np.array([0,SITBACK]);G=helpers(G)
    b=balls(G,P);c=np.mean([b[s][60:200,:2].mean(0) for s in'LR'],0);P[:,:2]+=np.mean([HOME[s] for s in'LR'],0)-c;P=level(G,P,30);P[:,2]=np.where(f>150,m['P'][:,2]+ (P[150,2]-m['P'][150,2]),P[:,2])
    hand=world(G,fk(G,P),'LeftHand',hd('LeftHand'))[300:430].mean(0);hr=G[300:430,I['LeftHand']]
    w=1-smooth5(f/60);G,P=mixpose(G,P,*A,w);v=smooth5((f-395)/(n-30-395));G,P=mixpose(G,P,gs,ps+np.r_[D,0],v)
    G=overlay(G,[('head','x',[(0,0),(60,6),(200,10),(330,4),(430,8),(n,0)]),('torso','x',[(0,0),(200,4),(380,0),(n,0)])])
    h=smooth5((f-235)/115)[:,None];P[:,:2]=P[:,:2]*(1-h)+(ps[:2]+D)*h
    S_=sitmarks(D);pl={'L':[(0,418,HOME['L'],HYAW['L']),(472,n,S_['L'],FYAW['L'])],'R':[(0,486,HOME['R'],HYAW['R']),(540,n,S_['R'],FYAW['R'])]};zs=smooth5((f-330)/60);G,P=floorbody(G,P,pl,zs)
    fg=curls(n,L=((0,0),(190,-.3),(262,-.95),(440,-.95),(480,.0),(560,.3),(n,0)),R=((0,0),(150,.3),(330,.2),(470,.05),(n,0)),seed=21);fa=LOC(A[0][None])[0];fb=LOC(gs[None])[0]
    fg=blendf(fg,fa,fb,n,40,90)
    G=setf(G,fg)
    hand=floorpoint(G,P,'Left',268,450,(.10,.03));Rh=handrot('Left',np.repeat(unit(np.array([.75,.66,0]))[None],n,0),np.repeat([[0,0,-1.]],n,0));wl=ramp(n,196,266,452,486);wk=smooth5((f-462)/96);T=wristfor('Left',np.repeat((hand+[0,0,.004])[None],n,0),Rh);G=armik(G,P,'Left',T,wl,Rh,np.repeat(unit(np.array([.5,.8,.5]))[None],n,0));G=press(G,P,'Left',wl**3,'floor','hand',gap=.0005,step=3)
    wr=smooth5((f-400)/110);G=arms2(G,P,'Right',wr,bump=np.outer(ramp(n,395,440,450,505),[0,-.02,.07]));G=arms2(G,P,'Left',wk,bump=np.outer(ramp(n,462,505,512,556),[.05,-.02,.10]))
    G=setf(G,fg);G=unclip(G,P,rounds=4);G=unclip(G,P,rounds=3);B=(gs,ps+np.r_[D,0]);G,P=pin(G,P,A,B,18,18);root=smoothroot(P,A[1],ps);put(SAD+nm,G,P,root,cont=[(270,450,'handL','floor'),(400,n,'seat','floor'),(n-40,n,'foreL','legs')])
def arms2(G,P,F,w,bump=None,t=None):
    """towards the knee (or t) with weight w, from the arm that the capture has"""
    G=jointo(G,P,F,w,t or knee_t(G,P,F))
    if bump is not None: H=fk(G,P);G=armik(G,P,F,H[:,I[F+'Hand']]+bump,1.)
    return G
def swiv(G,P,F,el,w):
    H=fk(G,P);e=unit(H[:,I[F+'Hand']]-H[:,I[F+'UpperArm']]);k=H[:,I[F+'LowerArm']]-H[:,I[F+'UpperArm']];k=unit(k-(k*e).sum(1)[:,None]*e+1e-9);return unit(k*(1-w)[:,None]+el*w[:,None]+1e-6)
def blendf(fg,fa,fb,n,a,b):
    f=np.arange(n);u=1-smooth5(f/a);v=smooth5((f-(n-1-b))/b)
    for i in FING:
        if fa is not None: fg[:,i]=sl(fg[:,i],np.broadcast_to(fa[i],(n,3,3)).copy(),u)
        if fb is not None: fg[:,i]=sl(fg[:,i],np.broadcast_to(fb[i],(n,3,3)).copy(),v)
    return fg
def Stand_Up(nm='Stand_Up',B=None,keys=((0,340),(60,352),(130,378),(190,412),(240,446),(300,490),(360,532),(430,572),(470,590))):
    """3.9 s. 140_09 (getting up from the floor): draws the feet in, right hand on the floor, weight over the feet, rises heavily"""
    B=B or IDLE;n=keys[-1][0]+1;m=cap('140_09',300,800,keys,stand=(650,800),face=660);G,P=helpers(m['G']),m['P'];f=np.arange(n);gs,ps=S0();D=np.array([0,-SITBACK]);b=balls(G,P);c=np.mean([b[s][140:300,:2].mean(0) for s in'LR'],0);tgt=np.mean([HOME[s] for s in'LR'],0)+D;P[:,:2]+=tgt-c
    w=1-smooth5((f-20)/120);G,P=mixpose(G,P,gs,ps,w);v=smooth5((f-340)/(n-30-340));G,P=mixpose(G,P,B[0],B[1]+np.r_[D,0],v)
    G=overlay(G,[('head','x',[(0,0),(60,4),(200,-6),(300,8),(400,10),(n,0)]),('torso','x',[(0,0),(170,7),(290,6),(n,0)]),('torso','y',[(0,0),(60,0),(105,-9),(150,-9),(215,0),(n,0)]),('thR','y',[(0,0),(120,0),(215,30),(270,28),(350,0),(n,0)]),('thL','y',[(0,0),(160,0),(240,-14),(350,0),(n,0)])])
    P[:,2]+=.035*ramp(n,150,200,270,330);h=smooth5((f-128)/120)[:,None];P[:,:2]=ps[:2]*(1-h)+P[:,:2]*h
    S_=sitmarks();pl={'L':[(0,116,S_['L'],FYAW['L']),(164,n,HOME['L']+D,HYAW['L'])],'R':[(0,40,S_['R'],FYAW['R']),(88,n,HOME['R']+D,HYAW['R'])]};zs=1-smooth5((f-120)/40);G,P=floorbody(G,P,pl,zs)
    fg=curls(n,L=((0,0),(150,.1),(300,.1),(n,0)),R=((0,0),(60,-.3),(90,-.95),(142,-.95),(215,.1),(n,0)),seed=22);fg=blendf(fg,LOC(gs[None])[0],LOC(B[0][None])[0],n,40,90)
    G=setf(G,fg)
    H=fk(G,P);hand=floorpoint(G,P,'Right',96,140,(-.09,.03));Rh=handrot('Right',np.repeat(unit(np.array([-.8,.6,0]))[None],n,0),np.repeat([[0,0,-1.]],n,0));wf=ramp(n,40,96,138,200);T=wristfor('Right',np.repeat((hand+[0,0,.004])[None],n,0),Rh)
    k0=1-smooth5((f-28)/50);G=arms2(G,P,'Right',k0,bump=np.outer(ramp(n,28,60,66,100),[-.06,.0,.09]));G=armik(G,P,'Right',T,wf,Rh,np.repeat(unit(np.array([-.5,.8,.5]))[None],n,0));H_=fk(G,P);print('   hombro',H_[[100,130,156],I['RightUpperArm']].round(2).tolist(),'muneca',H_[[100,130,156],I['RightHand']].round(2).tolist(),'pide',T[130].round(2));G=press(G,P,'Right',wf**3,'floor','hand',gap=.0005,step=3)
    # the left hand pushes on its knee while she rises
    push=target(G,P,'Left','LeftUpperLeg',(.128,-.098,.545),(-.1,-.15,-1),(0,1,0),(1,.1,-.2));kp=ramp(n,70,135,290,372);k1=1-smooth5((f-70)/65);G=arms2(G,P,'Left',k1);G=arms2(G,P,'Left',kp,t=push)
    G=setf(G,fg);G=press(G,P,'Left',k1**3*ramp(n,0,12,n,n+1),'legL','fore');G=press(G,P,'Left',kp**3,'legL','hand');G=unclip(G,P,rounds=4);G=unclip(G,P,rounds=3);Z=(B[0],B[1]+np.r_[D,0]);G,P=pin(G,P,(gs,ps),Z,18,18);root=smoothroot(P,ps,B[1]);put(SAD+nm,G,P,root,cont=[(104,136,'handR','floor'),(0,115,'seat','floor'),(145,280,'handL','legL')])
# ---------- standing, defeated ----------
def Stand_Idle(nm='Stand_Idle',n=1000,src=('111_28',860,1905)):
    """8.3 s. 111_28 (a person standing still, tired shifting of the weight) with the defeated carriage on top, slow breath"""
    K=36;m=cap(*src,hz=6);G,P,off=cycle(m,n,K);n1=n+1;P=P-np.linspace(0,1,n1)[:,None]*off;P=overfeet(P,G,0,n);P=level(G,P,200);P[:,:2]=P[:1,:2]*0+P[:,:2]
    G=slump(G,1.05);b=breaths(n1,[(.6,1.6,2.3,.9),(4.5,1.7,2.6,1.2)]);G=breath(G,b,2.4);G=overlay(G,[('head','x',[(0,0),(260,5),(520,-2),(780,6),(n,0)]),('head','z',[(0,0),(300,7),(640,-6),(n,0)])])
    # the arms of this person do not hang all the time: those of Idle (82_08) do, and they follow the trunk late
    q=np.round(np.linspace(0,len(IG)-1,n1)).astype(int);G=upper(G,IG[q],1.,bones=armb('Left')[1:]+armb('Right')[1:])
    G=helpers(G);fg=curls(n1,L=((0,.1),(400,.22),(800,.04),(n,.1)),R=((0,.05),(300,.16),(700,.02),(n,.05)),seed=31,cyc=True);G=setf(G,fg);G,P=standfeet(G,P,homemarks(n1));G=unclip(G,P,lock=-1,rounds=4);G,P=seal(G,P);P[-1]=P[0];put(SAD+nm,G,P,cyc=True)
def SLUMP(): return pose(SAD+'Stand_Idle')
def between(nm,A,B,n,src,lay=.8,ov=(),cap0=(0,0,0)):
    """passage between two standing poses with the same feet: the trunk starts, the head and the arms follow; captured sway under it"""
    f=np.arange(n);o,_=capd(src,[(0,src[1]+4),(n-1,src[2]-4)],gain=lay);La,Lb=LOC(A[0][None]),LOC(B[0][None]);L=np.repeat(La,n,0)
    dl=dict(Hips=0,Spine=0,Chest=.04,UpperChest=.07,Neck=.12,Head=.16,LeftShoulder=.1,RightShoulder=.07,LeftUpperArm=.16,RightUpperArm=.11,LeftLowerArm=.22,RightLowerArm=.18,LeftHand=.28,RightHand=.24)
    for i in range(1,len(N)): d=dl.get(N[i],.25 if i in FING else 0.);L[:,i]=sl(L[:,i],np.repeat(Lb[:,i],n,0),smooth5((f/(n-1)-d)/(1-.28-.0)) if d<.281 else smooth5(f/(n-1)))
    G=GLO(L);u=smooth5(f/(n*.72))[:,None];P=A[1]*(1-u)+B[1]*u;G=addrot(G,o);G=overlay(G,list(ov));G=helpers2(G);G,P=standfeet(G,P,homemarks(n));G=unclip(G,P,rounds=3);G,P=pin(G,P,A,B,16,16);put(nm,G,P,cap0=cap0)
def Stand_Enter(): between(SAD+'Stand_Enter',IDLE,SLUMP(),190,('142_05',70,300),ov=[('torso','x',[(0,0),(50,-2.5),(110,3),(189,0)]),('head','x',[(0,0),(40,-5),(120,5),(189,0)])])
def Stand_Exit(): between(SAD+'Stand_Exit',SLUMP(),IDLE,150,('142_05',70,250),ov=[('head','x',[(0,0),(40,4),(149,0)]),('torso','x',[(0,0),(60,-2),(149,0)])])
# ---------- walking in circles ----------
RC=.50               # radius of the circle (m), inside the capsule
def straight(mirror,a=150,b=1500,T=1.12):
    """142_05 (depressed walk), turned so that it goes along -Y, with its footprints"""
    m=cap('142_05',a,b,T=T,face=a+250,hz=8,mirror=mirror);G,P=m['G'],level(m['G'],m['P'],60);d=P[int(1000*T)]-P[int(330*T)];G,P=rigid(G,P,-np.degrees(np.arctan2(d[0],-d[1])));pl=withyaw(G,plants(G,P,v=.2,mn=14));return G,P,pl
def circle(sgn=1):
    """loop of four strides on the circle; sgn 1 = to her left"""
    T=1.12*1080/1079.;G,P,pl=straight(sgn<0,T=T);A=pl['L' if sgn>0 else 'R'];i0=1;f0,f1=A[i0][0]+20,A[i0+4][0]+20;L=f1-f0;adv=P[f0,1]-P[f1,1];print('  4 zancadas: avance',adv.round(3),'cuadros',L);sc=2*np.pi*RC/adv
    return G,P,pl,f0,f1,sc
def Pace_Loop(nm,sgn):
    G,P,pl,f0,f1,sc=circle(sgn);L=f1-f0;K=44;M=300                       # wraps: M extra frames at each side
    m=dict(G=G,P=P);x=np.arange(f0-K,f1+2);g,p,off=cycle(dict(G=G[x],P=P[x]),L,K);off=np.array([0,off[1],0]);dr=p[-1]-p[0]-off;p=p-np.linspace(0,1,L+1)[:,None]*dr*[1,0,1]
    e=np.arange(-M,L+M+1);q=e//L;r=e%L;G=g[r];P=p[r]+q[:,None]*off;pl=periodic(withyaw(G,plants(G,P,v=.2,mn=14)),M,L,off[:2])
    per=-off[1];path=Path([(0,sgn/RC)],2*per*sc+1);P0=P.copy();P[:,1]-=p[0,1];P[:,1]-=0;
    for s in pl: pl[s]=[(a,b,xy-[0,p[0,1]],y) for a,b,xy,y in pl[s]]
    path=Path([(0,sgn/RC)],2*per*sc+1.5);G=slump(G,.45);G=leadturn(G,sgn,5,15);G,P,pl=bend(G,P,path,pl,sc);pl=widen(G,P,pl,.085);G=armsout(kneesout(helpers(G),3.),7.);G=turnlean(helpers(G),sgn*1.5)
    fg=curls(len(G),L=((0,.1),(len(G),.1)),R=((0,.06),(len(G),.06)),seed=4,amp=.0);G=setf(G,fg);G,P=standfeet(G,P,pl);G=unclip(G,P,lock=-1,rounds=5,step=5);q=slice(M,M+L+1);G,P=G[q],P[q];G,P=seal(G,P);P[-1]=P[0]
    c=np.array([sgn*RC,0,0]);root=rootcirc(P,sgn,L);c0=root[0]-c;P=P-root[0];root=root-root[0];np.savez(CR+'src/'+nm+'_path.npz',c=c,root0=c0);put(SAD+nm,G,P,root,cyc=False,cap0=(c0[0],c0[1],0));return G,P
def turnlean(G,a):
    y=hipyaw(G);fw=np.stack([np.sin(y),-np.cos(y),0*y],-1);return turn(G,'Spine',eqrot(fw,np.full(len(G),np.radians(a))))
def rootcirc(P,sgn,L):
    """Root of the loop: constant speed on the circle, phase of the pelvis"""
    c=np.array([sgn*RC,0]);a=np.unwrap(np.arctan2(P[:,1]-c[1],P[:,0]-c[0]));t=np.arange(len(P))/L;b=a.mean()-(sgn*2*np.pi*t).mean();r=np.hypot(P[:,0]-c[0],P[:,1]-c[1]).mean();th=b+sgn*2*np.pi*t;q=np.c_[c[0]+r*np.cos(th),c[1]+r*np.sin(th),0*t]
    o=P[0]*[1,1,0]-q[0];return q
def Pace_L(): Pace_Loop('Pace_L',1)
def Pace_R(): Pace_Loop('Pace_R',-1)
# ---------- more gestures on the floor ----------
def Sit_Shift_Legs(n=900):
    """7.5 s. The left leg gives up and slides out (timing of 114_16, 818-920), the hand drops on the thigh; later it comes back. Trunk 82_05"""
    m=cap('114_16',300,960,[(0,810),(120,930)],stand=(10,300),face=335);y=m['J']['Lft'][:,1];u=np.clip((y[0]-y)/(y[0]-y[-1]),0,1);u=gf(u,3,mode='nearest');f=np.arange(n);e=np.interp(f,[90,210],[0,1]);e=np.interp(f-90,np.arange(121),u);bk=smooth5((f-590)/150);s_=e*(1-bk);ty=key(n,(0,0),(95,0),(210,8),(560,9),(740,0),(n,0))
    G,P=base(n);G=addrot(G,idlelayer(n,.8));o,_=capd(('82_05',10,2000),[(0,262),(260,560),(560,900),(n-1,1200)],gain=.35);G=addrot(G,o);G=overlay(G,[('torso','x',[(0,0),(70,3),(190,-5),(330,2),(560,4),(650,-4),(n-60,1),(n-1,0)]),('torso','y',[(0,0),(200,3),(560,2),(n-1,0)]),('head','x',[(0,0),(120,7),(330,4),(600,8),(n-60,0),(n-1,0)]),('head','z',[(0,0),(140,9),(330,-5),(620,8),(n-1,0)])]);G=breath(G,breaths(n,[(.5,.6,.8,.8),(1.9,1.,1.8,1.5),(5.0,.6,.9,1.),(6.4,.5,.7,.7)]),3.)
    ank={s:np.repeat(np.r_[ANK[s]+OFFI[:2],ANKZ[s]][None],n,0) for s in'LR'};lift=ramp(n,92,118,150,205)*.5+ramp(n,600,630,690,738);ank['L']=ank['L']+np.outer(s_,[.05,-.27,0])+np.outer(lift,[0,0,.022]);mv=ramp(n,290,312,330,352);ank['R']=ank['R']+np.outer(smooth5((f-290)/62)*(1-smooth5((f-690)/60)),[.01,.05,0])+np.outer(mv+ramp(n,690,712,730,750),[0,0,.018]);yaw={'L':FYAW['L']+np.radians(ty*1.6),'R':np.full(n,FYAW['R'])}
    G,P=sitbody(G,P,ank=ank,yaw=yaw);wt=ramp(n,120,215,590,700);t=target(G,P,'Left','LeftUpperLeg',(.125,-.115,.60),(-.15,-.1,-1),(0,1,0),(1,.1,-.4));G=arms(G,P,'Left',[(wt,t)],bump=np.outer(ramp(n,100,150,160,212)+ramp(n,596,640,650,700),[.02,0,.05]));G=arms(G,P,'Right',[])
    fg=curls(n,L=((0,.25),(215,.05),(560,.15),(n,.25)),R=((0,.18),(330,.3),(n,.18)),seed=14);w=ramp(n,10,40,n-41,n-10);lastsit(SAD+'Sit_Shift_Legs',G,P,fg,press_=[('Left',w*(1-wt)**2,'legL','fore'),('Left',wt**3,'legL','hand'),('Right',w,'legR','fore')],cont=[(225,580,'handL','legL'),(0,n,'foreR','legR')])
def Sit_Touch_Floor(n=880):
    """7.3 s. The right hand goes down to the floor beside her and drags its palm, slowly; she looks at it. Trunk 82_05, arm by hand"""
    f=np.arange(n);G,P=base(n);G=addrot(G,idlelayer(n,.8));o,_=capd(('82_05',10,2000),[(0,300),(300,520),(n-1,1100)],gain=.3);G=addrot(G,o);G=overlay(G,[('torso','x',[(0,0),(130,3),(600,4),(n-1,0)]),('torso','y',[(0,0),(60,1),(180,-11),(560,-12),(n-130,-1),(n-1,0)]),('torso','z',[(0,0),(180,-7),(560,-8),(n-120,0),(n-1,0)]),('head','z',[(0,0),(60,-14),(200,-26),(380,-20),(560,-30),(n-140,-4),(n-1,0)]),('head','x',[(0,0),(200,6),(560,8),(n-1,0)])]);G=breath(G,breaths(n,[(.4,.6,.9,.8),(2.2,1.,1.6,.9),(4.9,1.1,1.8,1.4)]),3.);G,P=sitbody(G,P)
    w=ramp(n,40,168,600,740);hd_=floorpoint(G,P,'Right',176,596,(-.10,-.02));a=key(n,(0,0),(190,0),(300,.55),(345,.5),(470,-.35),(520,-.3),(590,.15),(n,.15));one=np.ones((n,1));pt=one*(hd_+[0,0,.004])+np.c_[-.03*np.abs(a),-.085*a,0*a];ya=a*.35;fd=np.stack([-np.sin(.55-ya),-np.cos(.55-ya),0*a],1);Rh=handrot('Right',fd,one*np.array([0,0,-1.]));T=wristfor('Right',pt,Rh);el=one*unit(np.array([-.7,.7,.3]))
    G=arms(G,P,'Left',[]);G=arms(G,P,'Right',[(w,(T,Rh,el))],bump=np.outer(ramp(n,44,96,104,160)+ramp(n,612,668,676,732),[-.05,-.02,.05]));fg=curls(n,L=((0,.25),(400,.4),(n,.25)),R=((0,.18),(110,-.1),(170,-.9),(300,-.8),(470,-.55),(590,-.3),(700,.2),(n,.18)),seed=15);wl=ramp(n,10,40,n-41,n-10)
    lastsit(SAD+'Sit_Touch_Floor',G,P,fg,press_=[('Left',wl,'legL','fore'),('Right',w**4,'floor','hand',dict(gap=.0005))],cont=[(180,590,'handR','floor'),(0,n,'foreL','legL')])
def Stand_Look_Out(n=720):
    """6 s, standing: lifts the eyes, looks through the glass to one side and up, lets the head fall with a sigh. 111_28 under it, gaze by hand over 40_11 timing"""
    from cr_rest import still,done
    A=SLUMP();f=np.arange(n);m=cap('111_28',560,1400,[(0,580),(n-1,1290)],hz=7);pl={s:[(0,n,HOME[s],HYAW[s])] for s in'LR'};G,P,pl=still(m,0,A,A,ft=pl,sl_=.75);G=upper(G,np.repeat(A[0][None],n,0),.85,bones=armb('Left')[1:]+armb('Right')[1:]);G=slump(G,-.45*ramp(n,30,110,430,560));y=key(n,(0,0),(110,-10),(210,-38),(290,-36),(390,24),(480,20),(600,0),(n,0));p=key(n,(0,-20),(110,4),(290,2),(390,24),(480,18),(600,-34),(n,-20));G=gaze(G,y,p,ramp(n,24,90,520,n-30),keep=.4);G=breath(G,breaths(n,[(.5,1.,1.3,1.),(3.3,1.1,1.7,2.)]),2.8);fg=curls(n,L=((0,.1),(300,.3),(480,.05),(n,.1)),R=((0,.05),(260,.25),(n,.05)),seed=33);done(SAD+'Stand_Look_Out',setf(G,fg),P,pl,A,A)
# ---------- start and stop of the circle ----------
def solvepath(sgn,S,out,ye=None):
    """curve of length S: out: from the centre (heading 0) to the circle, tangent; in: from the circle to the centre, with final heading ye"""
    from scipy.optimize import least_squares
    k=sgn/RC
    def mk(u):
        if out: return Path([(0,0.),(S*.25,u[0]),(S*.62,u[1]),(S,k)],S)
        return Path([(0,k),(S*.3,u[0]),(S*.6,u[1]),(S,u[2])],S,at=(-sgn*RC,0))
    def err(u):
        q=mk(u);p=q.at(np.array([S]))[0];a=float(q.psi(np.array([S]))[0]);t=np.array([np.sin(a),-np.cos(a)]);reg=.012*np.array(u)
        if out: return np.r_[p-sgn*RC*np.array([t[1],-t[0]]),reg]
        return np.r_[p,(.0 if ye is None else ((a-ye+np.pi)%(2*np.pi)-np.pi)*.5),reg]
    best=None
    for u0 in([k,k],[k*2,k*.5],[0,k*2],[k*3,-k],[-k,2*k],[2*k,2*k]):
        r=least_squares(err,u0 if out else u0+[k]);best=r if best is None or r.cost<best.cost else best
    q=mk(best.x);a=float(q.psi(np.array([S]))[0]);print('  curva',best.x.round(2),'error',err(best.x)[:3].round(4),'giro final',round(np.degrees(a)));return q,a
def Pace_Start(sgn=1):
    """from the centre: a first hesitant step and a spiral out to the circle (142_05: its own start from standing)"""
    from cr_rest import ends_to
    nm='Pace_L' if sgn>0 else 'Pace_R';G,P,pl,f0,f1,sc=circle(sgn);A=pl['L' if sgn>0 else 'R'];e=A[2][0]+20;q=slice(36,e+1);G,P=G[q],P[q].copy();pl={s:[(max(a-36,0),b-36,xy,y) for a,b,xy,y in pl[s] if b-36>0 and a-36<e-36] for s in pl};S=(P[0,1]-P[-1,1])*sc;o=P[0,:2]*[0,1]+[P[:20,0].mean(),0];P[:,:2]-=o;pl={s:[(a,b,xy-o,y) for a,b,xy,y in pl[s]] for s in pl};path,a=solvepath(sgn,S,True)
    G=slump(G,.45);n=len(G);G=leadturn(G,sgn*smooth5(np.arange(n)/120),5,15);G,P,pl=bend(G,P,path,pl,sc);G=armsout(G,7*smooth5(np.arange(n)/120));G=helpers(turnlean(G,sgn*1.5*smooth5(np.arange(n)/120)));z=np.load(CR+'src/'+nm+'_path.npz')
    G,P=rigid(G,P,-np.degrees(a));R_=Rz(np.array([-a]))[0];G=setf(G,np.repeat(IL[None],n,0));ends_to(SAD+nm+'_Start',G,P,SLUMP(),(SAD+nm,z['root0'][:2]),'in',R_,np.zeros(2),-np.degrees(a),wa=90)
def Pace_Stop(sgn=1,ye=None,nm2=None):
    """leaves the circle, comes to the centre and stops, feet together"""
    from cr_rest import ends_to
    nm='Pace_L' if sgn>0 else 'Pace_R';G,P,pl,f0,f1,sc=circle(sgn);ts=np.load(OUT+SAD+nm+'_Start.npz');y0=float(ts['giro_inicio'])
    n=360;x=curve([(0,f0),(215,f0+215),(285,f0+272),(n-1,f0+292)],n);G=sample(G,x);P=sample(P,x);pl=withyaw(G,plants(G,P,v=.2,mn=10));P=P.copy();o=np.array([0,P[0,1]]);P[:,:2]-=o;pl={s:[(a,b,xy-o,y) for a,b,xy,y in pl[s]] for s in pl};S=-P[-1,1]*sc;path,a=solvepath(sgn,S,False,np.radians(y0))
    G=slump(G,.45);G=leadturn(G,sgn*(1-smooth5((np.arange(n)-120)/150)),5,15);G,P,pl=bend(G,P,path,pl,sc);G=armsout(G,7*(1-smooth5((np.arange(n)-120)/150)));G=helpers(turnlean(G,sgn*1.5*(1-smooth5((np.arange(n)-120)/150))));z=np.load(CR+'src/'+nm+'_path.npz');G=setf(G,np.repeat(IL[None],n,0))
    ends_to(SAD+nm+'_Stop',G,P,SLUMP(),(SAD+nm,z['root0'][:2]),'out',Rz(np.radians([y0]))[0],np.zeros(2),y0,wa=90)
def Pace_L_Start(): Pace_Start(1)
def Pace_R_Start(): Pace_Start(-1)
def Pace_L_Stop(): Pace_Stop(1)
def Pace_R_Stop(): Pace_Stop(-1)
def Sit_Down_Sad(): Sit_Down('Sit_Down_Sad',SLUMP())
def Stand_Up_Sad(): Stand_Up('Stand_Up_Sad',SLUMP())
def LineJ():
    from cr_rest import paceloop
    return paceloop('Line','143_29',150,894,.74,1.5,40,lim=.58,ov=.95,ph=67)
def Pace_Line():
    """9.3 s. To and fro: the plan of 143_29 (pacing) at 2/3 of its speed, with the defeated carriage"""
    from cr_rest import saveloop
    saveloop(SAD+'Pace_Line',LineJ(),.1,.08)
def Pace_Line_Start():
    from cr_rest import start_from
    start_from(SAD+'Pace_Line_Start',LineJ(),SAD+'Pace_Line',9,A=SLUMP())
def Pace_Line_Stop():
    from cr_rest import stop_at
    stop_at(SAD+'Pace_Line_Stop',LineJ(),SAD+'Pace_Line',389,B=SLUMP(),yaw=180.,tail=[(0,0),(198,198),(283,249),(388,263)])
# ---------- with the glass ----------
def glassdepth(G,P,vs,cap0):
    """how far the given skin goes past the glass (m), per frame"""
    return np.concatenate([(np.linalg.norm(skinv(G[a:a+60],fk(G[a:a+60],P[a:a+60]),vs)[...,:2]+np.array(cap0[:2]),axis=2)-CAPR).max(1) for a in range(0,len(G),60)])
NOPONY=~((SW[:,I['Head']]>.3)&(V[:,1]>hd('Head')[1]+.085))
BACKV=np.where((SW[:,[I[b] for b in('Hips','Spine','Chest','UpperChest','Neck','Head','LeftShoulder','RightShoulder','LeftUpperArm','RightUpperArm')]].sum(1)>.7)&NOPONY)[0][::3]
def Lean_Glass(n=1020):
    """8.5 s, from the GLASS point. Lets herself fall slowly against it: left forearm and forehead on the glass, breathes there, pushes away. Sway 111_28; the rest by hand"""
    from cr_rest import still,done
    cap0=(0,GLASS_Y,0);A=SLUMP();f=np.arange(n);m=cap('111_28',860,1890,[(0,870),(n-1,1880)],hz=6);pl={s:[(0,n,HOME[s],HYAW[s])] for s in'LR'};G0,P0,pl=still(m,0,A,A,ft=pl,sl_=1.);G0=upper(G0,np.repeat(A[0][None],n,0),.85,bones=armb('Left')[1:]+armb('Right')[1:]);e=ramp(n,40,235,n-290,n-60);k=.6;hold=slice(260,n-320)
    roll=key(n,(0,0),(240,0),(420,1),(560,-.4),(n-320,.5),(n-100,0),(n,0));br=breaths(n,[(.6,.9,1.3,1.),(2.9,1.2,1.9,1.1),(5.3,1.,1.5,1.5)])
    for _ in range(7):
        G=overlay(G0.copy(),[]);P=P0.copy();P[:,1]-=.17*k*e
        for b,a in(('Hips',5.),('Spine',5.),('Chest',5.),('UpperChest',3.),('Neck',4.),('Head',6.)): G=turn(G,b,eqrot(lateral(G),np.radians(a*k)*e))
        G=turn(G,'Head',Rz(np.radians(7*roll*e-9*e)));G=breath(G,br,2.);G=helpers(G);g,p=standfeet(G,P,pl);d=glassdepth(g[hold],p[hold],HA,cap0);print('  frente-vidrio mm',(d.min()*1000).round(1),(d.max()*1000).round(1),'k',round(k,3))
        if abs(d.mean()+.0)<.002: break
        k-=d.mean()/.42
    G,P=g,p
    for _ in range(5):       # the forehead stays on it: the pelvis takes the rest
        d=glassdepth(G,P,HA,cap0);c=np.where(d>-.001,d+.001,(d+.001)*np.minimum(1,e)**6);P=P.copy();P[:,1]+=gf(c,3,mode='nearest')*1.02;G,P=standfeet(G,P,pl)
    d=glassdepth(G[hold],P[hold],HA,cap0);print('  final',(d.min()*1000).round(1),(d.max()*1000).round(1))
    one=np.ones((n,1));gy=lambda x:-np.sqrt(CAPR**2-x*x)-GLASS_Y;fg=curls(n,L=((0,.1),(170,.0),(300,.35),(n-320,.3),(n,.1)),R=((0,.05),(400,.25),(n,.05)),seed=34);G=setf(G,fg);w=ramp(n,40,170,n-250,n-110);x0=.33;Rh=handrot('Left',one*unit(np.array([-.45,-.10,.9])),one*unit(np.array([.15,-1,0])));T=wristfor('Left',one*np.array([x0-.07,gy(x0-.07)+.01,1.47]),Rh);H=fk(G,P);hh=H[:,I['LeftHand']];G=armik(G,P,'Left',hh*(1-w)[:,None]+T*w[:,None]+np.outer(ramp(n,44,90,100,160),[.02,.0,0]),np.minimum(1,w*50),sl(G[:,I['LeftHand']],Rh,w),swiv(G,P,'Left',one*unit(np.array([.75,.55,-1.])),w))
    G=elbowclear(G,P,'Left',cap0)
    done(SAD+'Lean_Glass',G,P,pl,A,A,feetdone=True,cap0=cap0,press_=[('Left',w**3,'glass','both',dict(gap=.0))],again=[('Left',w**3,'glass','both',dict(gap=.0))],elbow=['Left'],cont=[(190,n-270,'bothL','glass')])
SITG_TILT=dict(Hips=-9.,Spine=-5.,Chest=-4.,UpperChest=-2.,Neck=2.,Head=3.)
def sitg(G):
    for b,a in SITG_TILT.items(): G=turn(G,b,eqrot(lateral(G),np.full(len(G),np.radians(a))))
    return G
def toglass(G,P,w,cap0,it=5,**kw):
    """the back comes to the glass where w>0"""
    for _ in range(it):
        d=glassdepth(G,P,BACKV,cap0);c=np.where(d>-.0005,d+.0005,(d+.0005)*w);P=P.copy();P[:,1]-=gf(c,2,mode='nearest');G,P=kw['legs'](G,P)
    return G,P
GC=(0,.62,0)         # Root of the clips against the glass behind her: cap0 of Give_Up is where she stands with the back almost on it
def Sit_Glass_Idle(n=1200):
    """10 s, sitting against the glass: the back rests on it, the head hangs, a long sigh. Drift of 82_05 (another stretch than Sit_Idle)"""
    g,p=S0();g1=np.repeat(g[None],n+1,0);P=np.repeat(p[None],n+1,0);o=sitloop(n,('82_05',700,2200),gain=.5);G=addrot(g1,o);G=sitg(G);G=breath(G,breaths(n+1,[(.8,1.5,2.2,.9),(4.2,1.8,3.0,1.5),(8.,.9,1.1,.4)]),2.5);G=overlay(G,[('head','x',[(0,0),(420,-6),(700,7),(1000,3),(n,0)]),('head','z',[(0,0),(350,8),(760,-4),(n,0)])]);cap0=(0,0,0)
    ank={s:np.repeat(np.r_[ANK[s]+OFFI[:2]+[0,-.03],ANKZ[s]][None],n+1,0) for s in'LR'}
    # the Root is placed once: back on the glass at y=+R
    G,P=seated(G,P,ank,FYAW);d=max(glassdepth(G[k:k+1],P[k:k+1],BACKV,(0,0,0))[0] for k in range(0,n,150));y0=0.
    for _ in range(6): d=np.mean(glassdepth(G[::60],P[::60],BACKV,(0,y0,0)));y0-=d
    cap0=(0,float(y0),0);print('  cap0 sentada contra el vidrio',cap0);M=60;e=np.arange(-M,n+M+1)%n;G2,P2=G[e],P[e]
    for _ in range(4):
        d=glassdepth(G2,P2,BACKV,cap0);P2=P2.copy();P2[:,1]-=gf(d,3,mode='nearest');G2,P2=seated(G2,P2,{s:ank[s][e] for s in ank},FYAW)
    G,P=G2[M:M+n+1],P2[M:M+n+1]
    for F in full.values(): G=arms(G,P,F,[])
    fg=curls(n+1,L=((0,.25),(600,.1),(n,.25)),R=((0,.18),(500,.34),(n,.18)),seed=35,cyc=True);G=setf(G,fg);w=np.ones(n+1);G=press(G,P,'Left',w,'legL','fore',cyc=True);G=press(G,P,'Right',w,'legR','fore',cyc=True);G[-1]=G[0];P[-1]=P[0];G=unclip(G,P,lock=-1,rounds=3);G[-1]=G[0];put(SAD+'Sit_Glass_Idle',G,P,cap0=cap0,cyc=True,cont=[(0,n,'foreL','legL'),(0,n,'foreR','legR')])
def slide(nm,way,n,tk):
    """standing with the back near the glass <-> sitting against it. tk: key frames"""
    ge,pe,d=load(SAD+'Sit_Glass_Idle');cs=d['cap0'];B=(ge[0],pe[0]);A=SLUMP();f=np.arange(n);yb=[glassdepth(A[0][None],A[1][None],BACKV,(0,y,0))[0] for y in(.6,.7,.8)];ys=float(np.interp(-.07,yb,[.6,.7,.8]));D=np.array([0,float(cs[1])-ys]);print('  Root parada',round(ys,3),'sentada',cs.round(3))
    t0,t1,t2,t3=tk                       # lean back, slide starts, seat on the floor, settled
    u=smooth5((f-t1)/(t2-t1));u=.86*u+.14*np.clip((f-t1)/(t2-t1),0,1);lean=smooth5((f-t0*.3)/(t0*.9));v=smooth5((f-t1)/(t3-t1))
    La,Lb=LOC(A[0][None]),LOC(B[0][None]);L=sl(np.repeat(La,n,0),np.repeat(Lb,n,0),v[:,None]);G=GLO(L);P=A[1]*(1-v)[:,None]+(B[1]+np.r_[D,0])*v[:,None];P[:,2]=A[1][2]*(1-u)+B[1][2]*u;o,_=capd(('111_28',860,1890),[(0,870),(n-1,870+min(n,1000))],gain=.5);G=addrot(G,o)
    bow=np.sin(np.pi*u);G=overlay(G,[('torso','x',[(0,0),(int(t0),-7),(int(t1),-7),(int((t1+t2)/2),-3),(t2,1),(t3,0),(n,0)]),('head','x',[(0,0),(int(t0*.8),-9),(int(t1),-4),(int((t1+t2)/2),9),(t2,13),(t3,3),(n,0)]),('head','z',[(0,0),(t1,-5),(t2,6),(n,0)]),('thR','x',[(0,0),(int(t0*.55)-6,0),(int(t0*.55)+20,-10),(int(t0*.55)+46,0),(n,0)]),('thL','x',[(0,0),(int(t0*.95)-6,0),(int(t0*.95)+20,-10),(int(t0*.95)+48,0),(n,0)])]);G=turn(G,'Hips',eqrot(lateral(G),np.radians(-6*bow)));G=helpers(kneesout(G,13*bow))
    gb=balls(B[0][None],B[1][None]);mk={s:gb[s][0,:2]+D for s in'LR'};yB={s:FYAW[s] for s in'LR'};h1={s:HOME[s]*.45+mk[s]*.55 for s in'LR'};a=int(t0);pl={'R':[(0,int(a*.55),HOME['R'],HYAW['R']),(int(a*.55)+44,int(t1+(t2-t1)*.52),h1['R'],HYAW['R']),(int(t1+(t2-t1)*.52)+46,n,mk['R'],yB['R'])],'L':[(0,int(a*.95),HOME['L'],HYAW['L']),(int(a*.95)+46,int(t1+(t2-t1)*.78),h1['L'],HYAW['L']),(int(t1+(t2-t1)*.78)+46,n,mk['L'],yB['L'])]};zs=smooth5((f-t2+14)/16);cap0=(0,ys,0);w=smooth5((f-t0*.35)/(t0*.6))
    br=breaths(n,[(t0/120*.3,.7,1.,1.),(t2/120-.1,.15,1.4,1.1)]);G=breath(G,br,2.6);G0=G.copy()
    for _ in range(4):
        d=glassdepth(G,P,BACKV,cap0);c=np.where(d>-.0005,d+.0005,(d+.0005)*w);P=P.copy();P[:,1]-=gf(c,3,mode='nearest');G,P=floorbody(G0.copy(),P,pl,zs)
    print('  espalda mm',(glassdepth(G,P,BACKV,cap0)[int(t0):]*1000).round(1).min(),(glassdepth(G,P,BACKV,cap0)*1000).round(1).max())
    # palms flat on the glass beside the hips while she slides, then the arms fall on the knees
    one=np.ones((n,1));H=fk(G,P)
    for F,sg,dl in(('Left',1,0),('Right',-1,14)):
        wg=ramp(n,t0*.5+dl,t0+dl,t2-60+dl,t2+dl);z=H[:,1,2]*.92+.04;x=sg*.37;yy=np.sqrt(CAPR**2-x*x)-ys;z=np.maximum(z,.16);nr=unit(np.array([x,yy+ys,0]));Rh=handrot(F,one*unit(np.array([sg*.35,-sg*0-.1,-1.])),one*nr);T=wristfor(F,np.c_[np.full(n,x),np.full(n,yy-.008),z],Rh);G=jointo(G,P,F,wg,(T,Rh,one*unit(np.array([sg*.9,-.9,.1]))))
        wk=smooth5((f-(t2-20+dl))/(t3-t2-10));G=arms2(G,P,F,wk,bump=np.outer(ramp(n,t2-20+dl,t2+30+dl,t2+40+dl,t3-4),[sg*.05,-.03,.06]))
    fg=curls(n,L=((0,.1),(int(t0),-.3),(t2-50,-.3),(t3,.25),(n,.25)),R=((0,.05),(int(t0),-.25),(t2-40,-.3),(t3,.18),(n,.18)),seed=36);fg=blendf(fg,LOC(A[0][None])[0],LOC(B[0][None])[0],n,30,40);G=setf(G,fg)
    for F,dl in(('Left',0),('Right',14)): G=press(G,P,F,ramp(n,t0*.5+dl,t0+dl,t2-60+dl,t2+dl)**3,'glass','hand',caps=cap0,gap=.0)
    G=unclip(G,P,rounds=4)
    for F in full.values(): G=elbowclear(G,P,F,cap0)
    Z=(B[0],B[1]+np.r_[D,0]);G,P=pin(G,P,A,Z,18,18);root=smoothroot(P,A[1],B[1]);return G,P,root,cap0,cs
def Give_Up():
    """5.3 s. The back finds the glass, the legs give way, slides down to the floor with the palms on the glass, sits against it"""
    tk=(110,150,440,560);G,P,root,cap0,cs=slide('Give_Up','down',640,tk);put(SAD+'Give_Up',G,P,root,cap0=cap0,cont=[(130,370,'handL','glass'),(140,380,'handR','glass'),(450,640,'seat','floor')])
def Glass_Up():
    """4.6 s. Up again pushing with the legs and the palms against the glass: same path, other timing"""
    tk=(130,175,455,560);G,P,root,cap0,cs=slide('Glass_Up','up',640,tk);n0=len(G);x=curve([(0,n0-1),(70,545),(150,452),(330,250),(430,140),(552,0)],553)
    G=sample(G,x);P=sample(P,x);root=sample(root,x);G=overlay(G,[('head','x',[(0,0),(60,-6),(150,6),(330,-8),(552,0)]),('torso','x',[(0,0),(80,4),(150,0),(552,0)])]);G=helpers2(G);sh=root[0].copy();put(SAD+'Glass_Up',G,P-sh,root-sh,cap0=cs)
# ---------- long loops ----------
def chain(nm,clips,cap0=(0,0,0)):
    """clips one after the other (they share their end poses); place and heading add up"""
    Y=0.;T=np.zeros(3);GG=[];PP=[];RR_=[];seq=[];t=0
    for c in clips:
        d=np.load(OUT+c+'.npz');G,P=d['G'].astype(float),d['H'][:,1].astype(float);r=d['H'][:,0].astype(float);a=Y-(float(d['giro_inicio']) if 'giro_inicio' in d else 0.);R_=Rz(np.array([np.radians(a)]))[0];g=R_@G;g[:,0]=np.eye(3);s_=0 if not GG else 1
        if GG: e=np.degrees(Ro.from_matrix(tr(GG[-1][-1][1:])@g[0][1:]).magnitude()).max();q=np.linalg.norm(PP[-1][-1]-(P[0]@R_.T+T))*1000;print('   union',c,round(float(e),3),'grados',round(float(q),2),'mm')
        GG.append(g[s_:]);PP.append((P@R_.T+T)[s_:]);RR_.append((r@R_.T+T)[s_:]);seq.append((round(t/120,3),c));t+=len(G)-1;T=T+R_@r[-1];Y=a+(float(d['giro_fin']) if 'giro_fin' in d else 0.)
    G=np.concatenate(GG);P=np.concatenate(PP);r=np.concatenate(RR_);print('  cierre: lugar mm',(T*1000).round(2),'giro',round(Y,3),'mod 360',round((Y+180)%360-180,4));G[-1]=G[0];P[-1]=P[0];r[-1]=r[0];put(nm,G,P,r,cap0=cap0,secuencia=json.dumps(seq))
def Loop_A():
    S=SAD;chain(S+'Loop_A',[S+x for x in('Sit_Hold_Head','Stand_Up_Sad','Pace_L_Start','Pace_L','Pace_L_Stop','Stand_Look_Out','Sit_Down_Sad')],cap0=(0,SITBACK,0))
if __name__=='__main__':
    cr_lib.LIFT=.013        # drags the feet
    for k in sys.argv[1:]: print('##',k,flush=True);globals()[k]()
