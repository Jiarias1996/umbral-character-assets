"""restless: idle that wrings the hands, its variants, pacing, turns"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from cr_lib import *
from cr_sad import capd,addrot,target,breath,breaths,blendf,turnlean,mixpose
REST='Capsule_Rest_'
def R0(): return pose(REST+'Idle')
def anchor(G,P,pl,g=.5,first=True,last=True,at=None,per=None):
    """footprints around those of Idle: what the capture walks is kept g times; the first and the last print are exactly the home ones. the pelvis goes with them"""
    n=len(P);f=np.arange(n);o={};S=[]
    base={s:(pl[s][0][2].copy(),pl[s][0][3]) for s in'LR'}
    if at is not None:
        first=last=False
        for s in'LR': q=[x for x in pl[s] if x[0]<=at<=x[1]] or [min(pl[s],key=lambda x:min(abs(x[0]-at),abs(x[1]-at)))];print('   apoyo en el cuadro 0',s,q[0][0]-at,q[0][1]-at);base[s]=(np.array(q[0][2]),q[0][3])
    for s in'LR':
        o[s]=[];k=[]
        for j,(a,b,xy,yw) in enumerate(pl[s]):
            z=HOME[s]+g*(xy-base[s][0]);y=HYAW[s]+min(1,g*1.6)*((yw-base[s][1]+np.pi)%(2*np.pi)-np.pi)
            if (j==0 and first) or (j==len(pl[s])-1 and last): z,y=HOME[s],HYAW[s]
            if j==0 and per is None: a=0
            if j==len(pl[s])-1 and per is None: b=n
            o[s].append((a,b,np.array(z),y));k+=[(a,z-xy),(min(b,n-1),z-xy)]
        t=np.array([x[0] for x in k],float);t=t+np.arange(len(t))*1e-3;S.append(np.stack([np.interp(f,t,[x[1][i] for x in k]) for i in(0,1)],1))
    P=P.copy();P[:,:2]+=gf((S[0]+S[1])/2,14,axis=0,mode='nearest');return P,o
def rub(n,f=((200,385),(640,905)),amp=.02,seed=0,cyc=False):
    """captured rubbing of the hands (80_41): main direction of one wrist against the other, in bursts"""
    m=cap('80_41',150,960,hz=14);H=fk(m['G'],m['P']);d=H[:,I['RightHand']]-H[:,I['LeftHand']];x=[]
    for a,b in f: q=d[a-150:b-150];q=q-gf(q,14,axis=0);u=np.linalg.svd(q-q.mean(0),full_matrices=False)[2][0];y=q@u;x.append(y/np.percentile(np.abs(y),92))
    x=np.concatenate([gf(v,1.5)*np.minimum(1,np.minimum(np.arange(len(v)),len(v)-1-np.arange(len(v)))/24.) for v in x]);x=np.r_[x,x[::-1]];y=x[np.arange(n)%len(x)];return np.clip(y,-1.3,1.3)*amp
def wring(G,P,osc):
    """both hands in front of the belly, the right one over the left, rubbing"""
    n=len(G);L_=target(G,P,'Left','Chest',(.030,-.296,1.045),(-.62,-.72,-.12),(-.35,-.05,.93),(1,.5,-.6));R_=target(G,P,'Right','Chest',(-.006,-.303,1.092),(.66,-.66,-.2),(.25,.12,-.93),(-1,.5,-.6))
    a=wdir(G,'Chest',(-.3,-.95,0));return dict(Left=(L_[0]-a*osc[:,None]*.5,L_[1],L_[2]),Right=(R_[0]+a*osc[:,None]*.9,eqrot(wdir(G,'Chest',(0,0,1)),osc*6)@R_[1],R_[2]))
def handcap(G,P,m,F,at='UpperChest'):
    from cr_sad import capt
    return capt(G,P,F,m,at)
def mixarm(G,P,F,base,tg,bump=None):
    """the arm is solved for the base place and for every target; the passages are made in the joints, like an arm moves"""
    T,Rh,el=base;G0=armik(G,P,F,T,1.,Rh,el);L=LOC(G0);ids=[I[F+b] for b in('UpperArm','LowerArm','Hand')]
    for w,(t,r_,e) in tg:
        if np.max(w)<=0: continue
        Lt=LOC(armik(G0,P,F,t,1.,r_,e))
        for i in ids: L[:,i]=slc(L[:,i],Lt[:,i],w)
    G=helpers2(GLO(L))
    if bump is not None: H=fk(G,P);G=armik(G,P,F,H[:,I[F+'Hand']]+bump,1.)
    return G
LF=((0,.16),);RF=((0,.24),)
def still(m,g=.5,A=None,B=None,wa=(0,34),wb=40,ov=(),sl_=.0,v=.22,ft=None,pelvis=1.,lv=60):
    """a captured stay in place between the poses A and B"""
    G,P=m['G'],m['P'];n=len(G);f=np.arange(n);P=level(G,P,lv);P=overfeet(P,G,0,6);pl=ft or withyaw(G,plants(G,P,v=v));P,pl=anchor(G,P,pl,g);pl=widen(G,P,pl,.11,keep={(s,j) for s in'LR' for j in(0,len(pl[s])-1)})
    if pelvis!=1: c=gf(P[:,:2],200,axis=0,mode='nearest');P[:,:2]=c+(P[:,:2]-c)*pelvis
    if sl_: G=slump(G,sl_)
    G=overlay(G,list(ov)) if ov else G
    if A is not None: G,P=mixpose(G,P,A[0],A[1],1-smooth5((f-wa[0])/(wa[1]-wa[0])))
    if B is not None: G,P=mixpose(G,P,B[0],B[1],smooth5((f-(n-1-wb))/wb))
    return helpers(G),P,pl
def done(nm,G,P,pl,A=None,B=None,cyc=False,cont=(),press_=(),rounds=4,root=None,cap0=(0,0,0),rot=None,feetdone=False,k=24,again=(),elbow=(),**x):
    if not feetdone: G,P=standfeet(G,P,pl,rot)
    for q in press_:
        if q[0]=='stack': G=stack(G,P,q[1],q[2],q[3],d=q[4],cyc=cyc,gap=-.002)
        else: F,w,su,part,*r=q;G=press(G,P,F,w,su,part,cyc=cyc,caps=cap0,**(r[0] if r else {}))
    G=unclip(G,P,lock=-1 if cyc else 1,rounds=rounds)
    for q in again:
        if q[0]=='stack': G=stack(G,P,q[1],q[2],q[3],d=q[4],cyc=cyc,gap=-.002,it=7)
        else: F,w,su,part,*r=q;G=press(G,P,F,w,su,part,cyc=cyc,caps=cap0,**(r[0] if r else {}))
    for F in elbow: G=elbowclear(G,P,F,cap0)
    if cyc: G[-1]=G[0];P=P.copy();P[-1]=P[0]
    if A is not None: G,P=pin(G,P,A,B,k,k)
    put(nm,G,P,root,cap0=cap0,cont=cont,cyc=cyc,**x);return G,P
UPN=(0,-.05,1.)
def Idle(n=1040,K=54):
    """8.7 s. 137_28 (waiting, tired of it): steps from foot to foot, looks around; the hands rub each other with the rhythm of 80_41"""
    m=cap('137_28',1690,2880,hz=8);m['P']=level(m['G'],m['P'],90);G,P,off=cycle(dict(G=m['G'][68:],P=m['P'][68:]),n,K);n1=n+1;P=P-np.linspace(0,1,n1)[:,None]*off*[1,1,1]
    # wrapped: the loop is built with what comes before and after
    M=160;e=(np.arange(-M,n+M+1)+520)%n;       # frame 0 where both feet are planted and the hands still
    G,P=G[e],P[e];P=overfeet(P,G,M-5,M+5);N1=len(G);pl=periodic(withyaw(G,plants(G,P,v=.2)),M,n);print('  plantas',{s:[(a-M,b-M) for a,b,_,_ in pl[s]] for s in pl});P,pl=anchor(G,P,pl,.55,at=M,per=(M,n));pl=widen(G,P,pl,.11,keep={(s,j) for s in pl for j,x in enumerate(pl[s]) if any(x[0]<=M+c*n<=x[1] for c in(0,1))})
    G=slump(G,.25);G=overlay(G,[('torso','x',[(0,3),(N1,3)])]);b=breaths(N1,[((M/120)+s,.55,.75,.8+.3*(i%2)) for i,s in enumerate(np.arange(-.5,n/120+.6,1.445))]);G=breath(G,b,2.2);G=helpers(G)
    env=ramp(n1,40,90,330,390)+.8*ramp(n1,520,570,700,760)+.9*ramp(n1,860,900,985,1035);osc=(rub(n1)*env)[e];fg=curls(N1,L=((0,.16),(N1,.16)),R=((0,.24),(N1,.24)),amp=0);c=curls(n1,L=((0,.16),(300,.05),(450,.3),(800,.1),(n,.16)),R=((0,.24),(260,.1),(460,.35),(820,.15),(n,.24)),seed=41,cyc=True);fg=c[e];G=setf(G,fg)
    G,P=standfeet(G,P,pl);w=wring(G,P,osc);G=mixarm(G,P,'Left',w['Left'],[]);G=mixarm(G,P,'Right',w['Right'],[]);G=stack(G,P,'Right','Left',np.ones(N1),d=(0,-.1,1),gap=-.003);G=unclip(G,P,lock=-1,rounds=4);q=slice(M,M+n1);G,P=G[q],P[q];G,P=seal(G,P);P[-1]=P[0];put(REST+'Idle',G,P,cyc=True,cont=[(0,n,'handR','armL')])
def Neck():
    """4.6 s. The right hand goes to the nape and rubs it, the head gives way, looks at the floor. Body 137_28"""
    keys=[(0,232),(60,290),(330,500),(492,697),(550,707)];n=551;A=R0();m=cap('137_28',160,760,keys,hz=9);G,P,pl=still(m,.5,A,A,ov=[('head','x',[(0,0),(70,8),(150,12),(330,10),(430,-4),(n,0)]),('head','z',[(0,0),(140,10),(230,-8),(330,9),(430,0),(n,0)]),('torso','x',[(0,0),(140,4),(360,4),(n,0)])]);G=breath(G,breaths(n,[(.3,.6,.8,.9),(1.9,.5,.8,.8),(3.3,.8,1.1,1.2)]),2.6)
    fg=curls(n,L=((0,.16),(120,.3),(300,.12),(n,.16)),R=((0,.24),(80,-.1),(130,.35),(240,.25),(330,.4),(400,.1),(n,.24)),seed=42);G=setf(G,fg);G,P=standfeet(G,P,pl);f=np.arange(n);w=wring(G,P,0*f);wr=ramp(n,26,116,352,452);wl=ramp(n,40,150,330,455)
    s=np.sin(2*np.pi*np.cumsum(key(n,(0,1.5),(200,1.9),(330,1.5),(n,1.4)))/120)*ramp(n,110,140,320,350);t=target(G,P,'Right','Neck',(-.030,.135,1.455),(.88,.30,.25),(.15,-1,.05),(-1,-.35,.45));t=(t[0]+wdir(G,'Neck',(.5,0,1))*(s*.016)[:,None],)+t[1:]
    hang=target(G,P,'Left','Hips',(.235,-.03,.80),(.02,-.2,-1),(-1,.15,0),(.6,1,0));G=mixarm(G,P,'Right',w['Right'],[(wr,t)],bump=np.outer(ramp(n,26,60,86,120),[-.25,-.03,.0])+np.outer(ramp(n,346,374,392,436),[-.15,.05,.0])+np.outer(ramp(n,372,408,414,450),[-.08,-.10,0]));G=mixarm(G,P,'Left',w['Left'],[(wl,hang)],bump=np.outer(ramp(n,44,90,96,140)+ramp(n,335,385,390,450),[.05,-.04,0]))
    done(REST+'Neck',G,P,pl,A,A,feetdone=True,press_=[('Right',wr**3,'trunk','hand'),('stack','Right','Left',(1-wl)*(1-wr),(0,-.1,1))],cont=[(122,346,'handR','trunk')])
def Mouth():
    """5.8 s. Looks to one side and to the other with the knuckles against the mouth and the other arm across the belly. 40_10 (waiting for the bus)"""
    n=701;A=R0();m=cap('40_10',10,760,[(0,70),(700,700)],hz=9);G,P,pl=still(m,.5,A,A,ov=[('head','z',[(0,0),(380,0),(430,24),(480,24),(540,0),(n,0)]),('head','x',[(0,0),(110,8),(520,6),(n,0)]),('torso','x',[(0,0),(120,3),(560,3),(n,0)])]);f=np.arange(n);G=breath(G,breaths(n,[(.4,.5,.7,.9),(1.9,.45,.6,.8),(3.2,.45,.6,.9),(4.6,.6,.9,1.)]),2.5)
    fg=curls(n,L=((0,.16),(130,.1),(500,.2),(n,.16)),R=((0,.24),(110,.72),(300,.62),(430,.78),(560,.5),(n,.24)),seed=43);G=setf(G,fg);G,P=standfeet(G,P,pl);w=wring(G,P,0*f);wr=ramp(n,24,112,530,640);wl=ramp(n,40,140,540,660)
    nib=np.sin(2*np.pi*f/120*2.3)*ramp(n,170,200,260,290)+np.sin(2*np.pi*f/120*2.7)*ramp(n,390,410,470,500);t=target(G,P,'Right','Head',(-.014,-.145,1.535),(.62,.40,.68),(-.15,.9,-.4),(-.7,-.35,-1));t=(t[0]+wdir(G,'Head',(0,0,1))*(nib*.006)[:,None],)+t[1:];u=target(G,P,'Left','Chest',(-.085,-.215,1.075),(-1,.05,.08),(0,1,.1),(1,.4,-.5))
    G=mixarm(G,P,'Right',w['Right'],[(wr,t)],bump=np.outer(ramp(n,28,66,72,110)+ramp(n,540,585,590,636),[0,-.05,0]));G=mixarm(G,P,'Left',w['Left'],[(wl,u)],bump=np.outer(ramp(n,44,84,92,136),[.0,-.03,-.03]))
    done(REST+'Mouth',G,P,pl,A,A,feetdone=True,press_=[('Right',wr**3,'head','hand'),('Left',wl**3,'trunk','hand')],cont=[(125,522,'handR','head'),(155,530,'handL','trunk')])
def Leg():
    """5.2 s. The right heel drums on the floor in two bursts, the weight on the other leg. 40_10; the drumming is by hand"""
    n=621;A=R0();m=cap('40_10',4540,5240,[(0,4580),(620,5200)],hz=8);G,P,pl=still(m,.35,A,A,ov=[('head','x',[(0,0),(120,-4),(400,4),(n,0)])]);f=np.arange(n);pl['R']=[(0,n,HOME['R'],HYAW['R'])];pl['L']=[(0,n,HOME['L'],HYAW['L'])]
    fr=key(n,(0,5.1),(150,5.7),(300,4.9),(420,6.),(n,5.3));ph=np.cumsum(fr)/120;e=ramp(n,66,120,280,310)+.85*ramp(n,350,385,520,560);e*=1+.18*np.sin(f/23.);h=np.maximum(0,(1-np.cos(2*np.pi*ph))/2)*e;G=turn(G,'RightFoot',eqrot(lateral(G),np.radians(4+17*h)*np.minimum(1,ramp(n,50,90,540,580))));P[:,2]+=.002*h;P[:,0]+=.022*ramp(n,20,90,530,600);G=breath(G,breaths(n,[(.3,.5,.6,.8),(1.5,.4,.6,.8),(2.7,.4,.6,.9),(4.,.5,.8,1.)]),2.3);G=overlay(G,[('torso','x',[(0,0),(1,0),(n,0)])]);G=turn(G,'Spine',eqrot(lateral(G),np.radians(.35*h)))
    fg=curls(n,L=((0,.16),(200,.4),(400,.2),(n,.16)),R=((0,.24),(200,.5),(420,.3),(n,.24)),seed=44);G=setf(G,fg);G,P=standfeet(G,P,pl);w=wring(G,P,rub(n)*ramp(n,300,340,360,420));G=mixarm(G,P,'Left',w['Left'],[]);G=mixarm(G,P,'Right',w['Right'],[])
    done(REST+'Leg',G,P,pl,A,A,feetdone=True,press_=[('stack','Right','Left',np.ones(n),(0,-.1,1))],cont=[(20,n-20,'handR','armL')])
def Tap_Glass():
    """6.3 s, from the GLASS point. Left palm on the glass, the right knuckles knock three times, waits, knock again; looks out to both sides. Body 40_11; the arms by hand"""
    n=760;A=R0();cap0=(0,GLASS_Y,0);m=cap('40_11',0,700,[(0,10),(n-1,640)],hz=8);f=np.arange(n);pl={s:[(0,n,HOME[s],HYAW[s])] for s in'LR'};G,P,pl=still(m,0,A,A,ft=pl,ov=[('torso','x',[(0,0),(130,5),(560,5),(n,0)]),('head','x',[(0,0),(120,-3),(560,-4),(n,0)])]);o=ramp(n,20,120,590,700);P[:,1]-=.035*o
    G=breath(G,breaths(n,[(.3,.6,.8,.9),(2.6,.5,.7,.8),(4.9,.8,1.,1.1)]),2.4)
    fg=curls(n,L=((0,.16),(100,-.25),(140,-.3),(560,-.25),(640,.1),(n,.16)),R=((0,.24),(110,.72),(520,.66),(600,.4),(n,.24)),seed=45);G=setf(G,fg);G,P=standfeet(G,P,pl);w=wring(G,P,0*f);wl=ramp(n,24,118,560,668);wr=ramp(n,44,132,520,640);gy=lambda x:-np.sqrt(CAPR**2-x*x)-GLASS_Y
    one=np.ones((n,1));nL=unit(np.array([-.19,-gy(.19)+0,0.]));L_=(None,);Rl=handrot('Left',one*unit(np.array([-.12,-.06,1.])),one*unit(np.array([.19,gy(.19)+GLASS_Y,0])));TL=wristfor('Left',one*np.array([.19,gy(.19)+.003,1.27]),Rl);el=one*unit(np.array([.8,.3,-1.]))
    hits=[172,203,235,372,396,419,446,471];d=np.full(n,.055);      # distance of the knuckles to the glass
    for i,h in enumerate(hits): d=np.minimum(d,np.where(f<=h,.055*smooth5((h-f)/11.),.055*smooth5((f-h-2)/15.)))
    d=d+.05*ramp(n,246,290,330,358);Rr=handrot('Right',one*unit(np.array([.28,-.86,.10])),one*unit(np.array([.55,.15,-.8])));tip=np.array([-.13,gy(.13),1.40])
    def TR(G,P,x):   # wrist so that the foremost skin of the fist is at distance d
        return one*tip+np.c_[0*f,d,0*f]+x
    G=mixarm(G,P,'Left',w['Left'],[(wl,(TL,Rl,el))],bump=np.outer(ramp(n,28,66,72,112)+ramp(n,566,606,612,660),[.02,.03,0]));x=np.array([-.02,.16,.0]);base=G
    for _ in range(4):
        G=mixarm(base,P,'Right',w['Right'],[(wr,(TR(G,P,x),Rr,one*unit(np.array([-1,.2,-.7]))))]);q=[sdepth(G,P,'Right',h,'glass','hand',cap0)[0] for h in hits];x=x+np.array([0,np.mean(q)-.0,0])
    print('  golpes, mm al vidrio',(np.array(q)*1000).round(1))
    # every knock exactly on the glass
    fix=np.zeros(n)
    for h,v in zip(hits,q): fix+=v*np.exp(-.5*((f-h)/6.)**2)
    H=fk(G,P);G=armik(G,P,'Right',H[:,I['RightHand']]+np.c_[0*f,fix,0*f],1.,G[:,I['RightHand']])
    done(REST+'Tap_Glass',G,P,pl,A,A,feetdone=True,cap0=cap0,press_=[('Left',wl**3,'glass','hand',dict(gap=-.001))],cont=[(125,552,'handL','glass')]+[(h,h+1,'handR','glass') for h in hits],golpes=np.array(hits))
def Startle():
    """4.3 s. 79_73 (scared): a jolt, turns to look behind over the right shoulder, freezes, looks the other way, comes back slowly"""
    keys=[(0,48),(16,66),(30,84),(95,134),(165,200),(260,290),(360,372),(519,470)];n=520;A=R0();m=cap('79_73',20,600,keys,hz=14);G,P,pl=still(m,.7,A,A,wa=(0,20),wb=110,ov=[('torso','x',[(0,0),(9,-6),(24,5),(80,3),(260,2),(n,0)]),('head','x',[(0,0),(8,-9),(26,7),(70,2),(n,0)])]);f=np.arange(n);P[:,2]-=.022*ramp(n,2,16,40,120)
    for F,sg in(('Left',1),('Right',-1)): G=turn(G,F+'Shoulder',eu('y',-sg*9*ramp(n,2,13,60,200)))
    G=breath(G,breaths(n,[(.05,.13,.9,1.5),(1.5,.35,.45,1.),(2.3,.4,.5,1.),(3.2,.6,.9,1.1)]),2.6);fg=curls(n,L=((0,.16),(14,-.3),(60,.3),(200,.45),(n,.16)),R=((0,.24),(12,-.2),(56,.45),(220,.5),(n,.24)),seed=46);G=setf(G,fg);G,P=standfeet(G,P,pl)
    w=wring(G,P,0*f);c=ramp(n,3,24,250,400)
    for F in('Left','Right'): t=handcap(G,P,m,F,'UpperChest');t=(t[0]+wdir(G,'UpperChest',(0,-1,0))*.17+wdir(G,'UpperChest',(0,0,1))*.06,)+t[1:];G=mixarm(G,P,F,w[F],[(c,t)])
    done(REST+'Startle',G,P,pl,A,A,feetdone=True,press_=[('stack','Right','Left',(1-c)**2,(0,-.1,1))])
def Look_Up():
    """5.5 s. Looks up along the glass for a way out, from one side to the other, one hand half raised; gives up. Body 40_11, the gaze by hand"""
    n=661;A=R0();m=cap('40_11',0,760,[(0,20),(200,190),(430,420),(660,650)],hz=8);G,P,pl=still(m,.5,A,A);f=np.arange(n);y=key(n,(0,0),(90,-34),(190,-46),(300,10),(400,48),(470,40),(560,6),(n,0));p=key(n,(0,-18),(95,28),(200,38),(300,44),(410,34),(480,26),(570,-26),(n,-18));g=ramp(n,18,80,520,630)
    G=turn(G,'Chest',eqrot(lateral(G),np.radians(-7*g)));G=turn(G,'UpperChest',Rz(np.radians(y*.22)*g));G=gaze(G,y,p,g,keep=.3);G=breath(G,breaths(n,[(.5,.8,.9,1.),(2.4,.6,.7,.8),(4.2,.6,1.2,1.6)]),2.5)
    fg=curls(n,L=((0,.16),(150,.35),(n,.16)),R=((0,.24),(140,-.15),(420,.0),(560,.3),(n,.24)),seed=47);G=setf(G,fg);G,P=standfeet(G,P,pl);w=wring(G,P,0*f);wr=ramp(n,40,150,420,560);wl=ramp(n,60,180,460,590);yy=np.radians(y*.6)
    t=target(G,P,'Right','UpperChest',(-.21,-.33,1.30),(.05,-.55,.85),(-.1,-.75,-.5),(-.8,.3,-1));u=target(G,P,'Left','Hips',(.225,-.07,.82),(0,-.3,-1),(-1,.15,0),(.5,1,0));G=mixarm(G,P,'Right',w['Right'],[(wr,t)]);G=mixarm(G,P,'Left',w['Left'],[(wl,u)],bump=np.outer(ramp(n,64,120,126,176)+ramp(n,466,525,530,585),[.06,-.04,0]))
    done(REST+'Look_Up',G,P,pl,A,A,feetdone=True,press_=[('stack','Right','Left',(1-wl)*(1-wr),(0,-.1,1))])
def Hug():
    """6.8 s. 79_68 (cold): closes the arms over herself, rocks and rubs them"""
    keys=[(0,92),(110,200),(600,690),(700,800),(819,905)];n=820;A=R0();m=cap('79_68',60,1120,keys,hz=9);pl={s:[(0,n,HOME[s],HYAW[s])] for s in'LR'};G,P,pl=still(m,0,A,A,ft=pl,wb=90,ov=[('torso','x',[(0,0),(120,-5),(640,-5),(n,0)]),('head','x',[(0,0),(120,-8),(300,-12),(620,-6),(n,0)])]);f=np.arange(n);G=breath(G,breaths(n,[(.3,.6,.8,.9),(1.8,.5,.7,.8),(3.1,.5,.7,1.),(4.6,.8,1.2,1.4)]),2.4)
    fg=curls(n,L=((0,.16),(120,.1),(620,.15),(n,.16)),R=((0,.24),(130,.08),(620,.12),(n,.24)),seed=48);G=setf(G,fg);G,P=standfeet(G,P,pl);w=wring(G,P,0*f);wl=ramp(n,20,118,640,780);wr=ramp(n,34,138,620,760);r=rub(n,amp=.03)*(ramp(n,190,220,330,360)+ramp(n,430,455,560,590))
    L_=target(G,P,'Left','UpperChest',(-.185,-.145,1.19),(-.93,.30,.22),(.25,.95,0),(.9,-.35,-.9));R_=target(G,P,'Right','UpperChest',(.190,-.175,1.215),(.93,.28,.25),(-.25,.95,0),(-.9,-.45,-.85));z=wdir(G,'UpperChest',(0,-.1,1));L_=(L_[0]+z*r[:,None]*.8,)+L_[1:];R_=(R_[0]+z*np.roll(r,4)[:,None],)+R_[1:]
    G=mixarm(G,P,'Left',w['Left'],[(wl,L_)],bump=np.outer(ramp(n,24,62,70,112)+ramp(n,650,700,706,770),[0,-.06,0]));G=mixarm(G,P,'Right',w['Right'],[(wr,R_)],bump=np.outer(ramp(n,40,80,88,132)+ramp(n,628,680,686,750),[0,-.09,0]))
    done(REST+'Hug',G,P,pl,A,A,feetdone=True,again=[('stack','Right','Left',wr**3,(0,-1,.1)),('Left',wl**3,'armR','hand')],press_=[('stack','Right','Left',wr**3,(0,-1,.1)),('Left',wl**3,'armR','hand'),('stack','Right','Left',wr**3,(0,-1,.1)),('stack','Right','Left',(1-wl)*(1-wr),(0,-.1,1))],cont=[(140,620,'handL','armR')])
def Crouch():
    """4.9 s. 139_06 (poking on the ground): goes down on her haunches, looks at the joint of the glass and the floor, touches the floor, stands up"""
    keys=[(0,54),(130,170),(330,345),(440,440),(589,560)];n=590;A=R0();m=cap('139_06',40,700,keys,stand=(2,60),hz=9);G,P,pl=still(m,.45,A,A,wa=(0,70),wb=150,lv=300);f=np.arange(n);G=breath(G,breaths(n,[(.3,.6,.8,.8),(2.,.5,.7,.9),(4.,.6,.9,1.2)]),2.3)
    P[:,2]-=.255*ramp(n,60,160,290,400);G=turn(G,'Spine',eqrot(lateral(G),np.radians(11*ramp(n,70,170,280,380))));G=helpers(G);fg=curls(n,L=((0,.16),(150,.3),(n,.16)),R=((0,.24),(140,-.2),(190,-.3),(300,-.1),(n,.24)),seed=49);G=setf(G,fg);G,P=standfeet(G,P,pl);w=wring(G,P,0*f);c=ramp(n,16,90,390,530)
    for F in('Left','Right'): t=handcap(G,P,m,F,'UpperChest');G=mixarm(G,P,F,w[F],[(c,t)])
    wf=ramp(n,128,186,276,330);H=fk(G,P);a=H[180:280,I['RightUpperArm']];c0=(a.max(0)+a.min(0))/2;dl=.507;r=np.sqrt(max(dl**2-max(a[:,2].max()-.09,0)**2,.0009))*.8;print('  hombro z',a[:,2].max().round(2),'radio',round(r,2));one=np.ones((n,1));fl=np.array([c0[0]-.06,c0[1]-r*.9,.004]);Rh=handrot('Right',one*unit(np.array([.25,-1,0])),one*np.array([0,0,-1.]));T=wristfor('Right',one*fl,Rh);G=jointo(G,P,'Right',wf,(T,Rh,one*unit(np.array([-1,.2,.5]))))
    done(REST+'Crouch',G,P,pl,A,A,feetdone=True,again=[('Right',wf**3,'floor','hand',dict(gap=0))],press_=[('Right',wf**3,'floor','hand',dict(gap=0)),('stack','Right','Left',(1-c)**2,(0,-.1,1))],cont=[(190,272,'handR','floor')])
def sdz(G,P): return None
# ---------- travelling ----------
def journey(src,a,b,sc=1.,T=1.,hz=9,mirror=False,f0=None):
    """capture from a to b, scaled on the floor about (0,0) of its own frame a"""
    m=cap(src,a,b,T=T,hz=hz,mirror=mirror);G,P=m['G'],level(m['G'],m['P'],60);return G,P
def paceloop(nm,src,a,b,sc,T,K,M=170,lim=.60,lean=0.,pre=130,post=200,ov=0.,ph=0):
    """closed walk of the capture a..b (same place and same phase): the drift goes out evenly, the plan is scaled and centred on the capsule"""
    L_=int(round((b-a)*T/20))*20;T=L_/(b-a);lo,hi=max(2,a-int(pre/T)-K),b+int(post/T);G,P=journey(src,lo,hi,T=T);ia=int(round((a-lo)*T));L=L_;n1=L+1
    y=hipyaw(G);dy=(y[ia+L]-y[ia]+np.pi)%(2*np.pi)-np.pi;dp=P[ia+L]-P[ia];print('  deriva m',dp.round(2),'giro',round(np.degrees(dy),1))
    t=(np.arange(len(G))-ia)/L
    ia+=int(round(ph*T));t=(np.arange(len(G))-ia)/L;dp=P[min(ia+L,len(P)-1)]-P[ia];dy=near(y[min(ia+L,len(y)-1)]-y[ia])
    # even correction of place and heading over the whole journey
    Gc=Rz(-dy*t)[:,None]@G;dP=np.einsum('nij,nj->ni',Rz(-dy*t),np.gradient(P,axis=0));Pc=np.cumsum(dP,0);Pc[:,2]=P[:,2];e_=min(ia+L,len(P)-1);Pc=Pc-Pc[ia];Pc=Pc-np.outer(t,(Pc[e_]-Pc[ia])*[1,1,1]);Pc[:,2]+=P[ia,2];g,p,off=cycle(dict(G=Gc[ia-K:],P=Pc[ia-K:]),L,K);p=p-np.linspace(0,1,n1)[:,None]*(p[-1]-p[0]);c=(p[:,:2].max(0)+p[:,:2].min(0))/2
    r=np.linalg.norm(p[:,:2]-c,axis=1).max();sc=min(sc,lim/r);print('  radio',round(float(r),2),'escala',round(float(sc),2))
    def finish(G,P,pl=None,A=None):
        pl=withyaw(G,plants(G,P,v=.34,mn=12,zt=1.));P0=P;P=levelby(G,P,pl);P[:,:2]=(P[:,:2]-c)*sc;pl=carry(pl,P0,P);G=slump(G,ov) if ov else G;yy=gf(np.gradient(hipyaw(G)),12)*120;G=leadturn(G,np.clip(yy/1.6,-1,1),3,8);G=helpers(G);G=setf(G,np.repeat(IL[None],len(G),0));G=armsout(kneesout(G,3.),6.);return G,P,pl
    L0=L;return dict(g=g,p=p,Gc=Gc,Pc=Pc,ia=ia,L=L,finish=finish,c=c,sc=sc,K=K,M=M)
def rot0(G,P,a): return rigid(G,P,a)
def armswing(G,F,k): return G
def saveloop(nm,J,fingL=.3,fingR=.35,clear=4):
    g,p,L,M=J['g'],J['p'],J['L'],J['M'];e=np.arange(-M,L+M+1)%L;G,P,pl=J['finish'](g[e],p[e]);pl=widen(G,P,periodic(pl,M,L),.085);print('  plantas',{s:[(a-M,b-M) for a,b,_,_ in pl[s] if a<M+L and b>M] for s in pl});c=curls(L+1,L=((0,fingL),(L//3,fingL+.15),(L,fingL)),R=((0,fingR),(L//2,fingR-.12),(L,fingR)),seed=7,cyc=True);G=setf(G,c[e]);G,P=standfeet(G,P,pl);G=unclip(G,P,lock=-1,rounds=6,step=4);q=slice(M,M+L+1);G,P=G[q],P[q];G,P=seal(G,P);P[-1]=P[0]
    a=-np.degrees(hipyaw(G[:1])[0]);G,P=rigid(G,P,a);J['a']=a;R=gfw(P[:-1,:2],26);R=np.r_[R,R[:1]];c0=R[0].copy();root=np.c_[R-c0,np.zeros(L+1)];P=P-np.r_[c0,0];put(nm,G,P,root,cap0=(c0[0],c0[1],0));J['c0']=c0;np.savez(CR+'src/'+nm+'_path.npz',c0=c0,a=a);return G,P
def gfw(x,s): return gf(x,s,axis=0,mode='wrap')
PH=67         # the loop begins here: just past the centre, walking away from it
def PaceJ(): return paceloop('Pace','143_29',150,894,.74,1.06,40,lim=.60,ph=PH)
def Pace():
    """6.6 s. 143_29 (pacing): to and fro and round, as the person did it, on a plan that fits the capsule"""
    saveloop(REST+'Pace',PaceJ())
def TightJ(): return paceloop('Pace_Tight','17_02',3026,3710,1.,1.05,36,lim=.52,ph=-67)
def Pace_Tight():
    """6 s. 17_02 (walking with anger and frustration): sharp turns and changes of mind within less than a metre"""
    saveloop(REST+'Pace_Tight',TightJ(),.45,.4)
def Pace_Tight_Enter():
    J=TightJ();start_from(REST+'Pace_Tight_Enter',J,REST+'Pace_Tight',-100)
def Pace_Tight_Exit():
    stop_at(REST+'Pace_Tight_Exit',TightJ(),REST+'Pace_Tight',180,yaw=-75.,tail=[(0,0),(70,66),(179,100)])
def steer(G,P,w,dy,dp,pl=None):
    """even change of heading (rad) and place (m) spread over a journey with weights w (1 at the end to be moved)"""
    G=Rz(dy*w)[:,None]@G;P0=P;i0=0 if w[0]<w[-1] else len(P)-1;q=np.cumsum(np.einsum('nij,nj->ni',Rz(dy*w),np.gradient(P,axis=0)),0);q=q-q[i0]+P[i0];j0=len(P)-1-i0;tgt=P[j0,:2]+np.asarray(dp);P=P.copy();P[:,:2]=q[:,:2]+w[:,None]*(tgt-q[j0,:2])[None];return G,P,carry(pl,P0,P,dy*w)
def rigidp(pl,a): R_=Rz(np.array([np.radians(a)]))[0][:2,:2];return {s:[(x,y,R_@q,yw+np.radians(a)) for x,y,q,yw in pl[s]] for s in pl}
def near(a): return (a+np.pi)%(2*np.pi)-np.pi
def start_from(nm,J,loop,i0,n_hold=0,A=None,at=(0,0),yaw=0.,cap_yaw=None):
    """captured frames i0..ia of the journey of the loop: begins standing at the point `at` of the capsule with heading yaw, ends on frame 0 of the loop"""
    A=A or R0();z=np.load(CR+'src/'+loop+'_path.npz');q=np.arange(i0,J['ia']+1);G,P,pl=J['finish'](*((J['Gc'][q],J['Pc'][q]) if i0>=0 else (J['g'][J['L']+i0:J['L']+1],J['p'][J['L']+i0:J['L']+1])));G,P=rigid(G,P,float(z['a']));pl=rigidp(pl,float(z['a']));n=len(G);ya=hipyaw(A[0][None])[0]+np.radians(yaw);R_=Rz(np.array([np.radians(yaw)]))[0];b=balls(G,P);ba=balls(A[0][None],A[1][None]);cf=np.mean([b[s][:10,:2].mean(0) for s in'LR'],0);ca=R_[:2,:2]@np.mean([ba[s][0,:2] for s in'LR'],0)+np.array(at)
    y=hipyaw(G);w=1-smooth5(np.linspace(0,1,n));dy=near(ya-y[:10].mean());print('  corrige giro',round(np.degrees(dy)),'lugar',(ca-cf).round(2));G,P,pl=steer(G,P,w,dy,ca-cf,pl);ends_to(nm,G,P,A,(loop,z['c0']),'in',R_,np.array(at),yaw,pl=pl)
def stop_at(nm,J,loop,n,B=None,at=(0,0),yaw=0.,tail=None):
    """frames after the loop (captured stop), brought to stand at `at` with heading yaw"""
    B=B or R0();z=np.load(CR+'src/'+loop+'_path.npz');i1=J['ia']+J['L'];x=curve(tail,n);G_=sample(J['g'],x);P_=sample(J['p'],x);G,P,pl=J['finish'](G_,P_);G,P=rigid(G,P,float(z['a']));pl=rigidp(pl,float(z['a']));yb=hipyaw(B[0][None])[0]+np.radians(yaw);R_=Rz(np.array([np.radians(yaw)]))[0]
    b=balls(G,P);ba=balls(B[0][None],B[1][None]);cf=np.mean([b[s][-10:,:2].mean(0) for s in'LR'],0);ca=R_[:2,:2]@np.mean([ba[s][0,:2] for s in'LR'],0)+np.array(at);y=hipyaw(G);w=smooth5(np.linspace(0,1,n));dy=near(yb-y[-10:].mean());print('  corrige giro',round(np.degrees(dy)),'lugar',(ca-cf).round(2));G,P,pl=steer(G,P,w,dy,ca-cf,pl);ends_to(nm,G,P,B,(loop,z['c0']),'out',R_,np.array(at),yaw,pl=pl)
def ends_to(nm,G,P,S,loop,way,R_,at,yaw,wa=50,pl=None):
    """exact ends: standing pose S at `at` (turned R_) and frame 0 of the loop"""
    n=len(G);f=np.arange(n);lg,lp=pose(loop[0]);c0=np.r_[loop[1],0.];lp=lp+c0;ge=R_@S[0];ge[0]=np.eye(3);pe=R_@S[1]+np.r_[at,0];pl=widen(G,P,pl or withyaw(G,plants(G,P,v=.28,mn=10)),.085);bs=balls(ge[None],pe[None]);lb=balls(lg[None],lp[None]);yS={s:float(yawof(ge[I[F+'Foot']],F)) for s,F in full.items()};yL={s:float(yawof(lg[I[F+'Foot']],F)) for s,F in full.items()}
    lifted={s:lb[s][0,2]>Z_B+.012 for s in'LR'}
    for s in'LR':
        L_=pl[s]
        if way=='in':
            if not L_ or L_[0][0]>30: L_.insert(0,(0,24,0,0))
            a,b,_,_=L_[0];L_[0]=(0,min(b,n-20) if len(L_)>1 or lifted[s] else b,bs[s][0,:2],yS[s])
            if not lifted[s]:
                if len(L_)>1 and L_[-1][1]>=n-8: L_[-1]=(L_[-1][0],n,lb[s][0,:2],yL[s])
                elif len(L_)>1 or np.linalg.norm(lb[s][0,:2]-bs[s][0,:2])>.02: L_.append((n-7,n,lb[s][0,:2],yL[s]))
        else:
            if not lifted[s]:
                if L_ and L_[0][0]<=8: L_[0]=(0,L_[0][1],lb[s][0,:2],yL[s])
                else: L_.insert(0,(0,6,lb[s][0,:2],yL[s]))
            last=n-62 if s=='L' else n-38
            if L_[-1][1]>=n-20 and len(L_)>(0 if lifted[s] else 1): L_[-1]=(min(L_[-1][0],n-12),n,bs[s][0,:2],yS[s])
            else:
                if L_[-1][1]>last-34: L_[-1]=(L_[-1][0],max(L_[-1][0]+4,last-34),*L_[-1][2:])
                L_.append((max(last,L_[-1][1]+26),n,bs[s][0,:2],yS[s]))
    print('  plantas',{s:[(a,b) for a,b,_,_ in pl[s]] for s in pl})
    w=1-smooth5(f/wa) if way=='in' else smooth5((f-(n-1-wa*1.6))/(wa*1.6));v=smooth5((f-(n-22))/21) if way=='in' else 1-smooth5(f/21)
    G,P=mixpose(G,P,ge,pe,w);G=helpers2(G);      # the loop side needs no static mix: the journey already arrives with its motion
    G,P=standfeet(G,P,pl);G=unclip(G,P,rounds=6,step=4);E0,E1=((ge,pe),(lg,lp)) if way=='in' else ((lg,lp),(ge,pe));G,P=pin(G,P,E0,E1,*((18,30) if way=='in' else (30,18)))
    ro=(np.r_[at,0.],c0) if way=='in' else (c0,np.r_[at,0.]);r=gf(P*[1,1,0],26,axis=0,mode='nearest');t=smooth5(np.linspace(0,1,n))[:,None];root=r+(ro[0]-r[0])*(1-t)+(ro[1]-r[-1])*t;c=root[0].copy();put(nm,G,P-c,root-c,cap0=(c[0],c[1],0),giro_inicio=yaw if way=='in' else 0.,giro_fin=0. if way=='in' else yaw)
def Pace_Enter():
    """from the centre, heading 0, into frame 0 of Pace: captured start of 143_29"""
    start_from(REST+'Pace_Enter',PaceJ(),REST+'Pace',6)
def Pace_Exit():
    """2.3 s. Out of frame 0 of Pace: turns, comes back to the centre and stops there facing the other way (heading 180)"""
    stop_at(REST+'Pace_Exit',PaceJ(),REST+'Pace',275,yaw=180.,tail=[(0,0),(140,140),(200,176),(274,186)])
def turnclip(nm,src,keys,sgn,mirror):
    """half turn on the spot with small nervous steps; 69_18 / 69_16"""
    A=R0();a,b=keys[0][1]-20,keys[-1][1]+20;n=keys[-1][0]+1;m=cap(src,a,b,keys,hz=10,mirror=mirror);G,P=m['G'],level(m['G'],m['P'],60);f=np.arange(n);y=hipyaw(G);tot=y[-1]-y[0];print('  giro captura',np.degrees(tot).round(),'->',sgn*180);k=sgn*np.pi/tot;G=Rz(y*(k-1)-k*y[0]+hipyaw(A[0][None])[0])[:,None]@G;P=overfeet(P,G,0,6);q=gf(P[:,:2],40,axis=0,mode='nearest');P[:,:2]=P[:,:2]-(q-q[:1])*.85
    R_=Rz(np.array([sgn*np.pi]))[0];B=(R_@A[0],R_@A[1]);B[0][0]=np.eye(3);pl=withyaw(G,plants(G,P,v=.2,mn=14));cen=np.zeros(2);tm={s:R_[:2,:2]@HOME[s] for s in'LR'};y2=hipyaw(G)
    for s in'LR':
        L_=pl[s];z=[]
        for j,(x0,x1,xy,yw) in enumerate(L_):
            mid=y2[(max(x0,0)+min(x1,n-1))//2]-y2[0];M_=Rz(np.array([mid]))[0][:2,:2];xy=M_@HOME[s]*.7+xy*.3;z.append((x0,x1,xy,yw))
        x0,x1,_,_=z[0];z[0]=(0,x1,HOME[s],HYAW[s]);x0,x1,_,_=z[-1];z[-1]=(x0,n,tm[s],HYAW[s]+sgn*np.pi);pl[s]=z
    pl=widen(G,P,pl,.11,keep={(s,j) for s in'LR' for j in(0,len(pl[s])-1)});pl=longonly(pl,n,26);G=kneesout(G,4.*ramp(n,10,50,n-50,n-10));print('  plantas',{s:[(x[0],x[1],round(np.degrees(x[3]))) for x in pl[s]] for s in pl});G=leadturn(G,sgn*ramp(n,4,50,n*.6,n-20),6,22);G,P=mixpose(G,P,*A,1-smooth5(f/36));G,P=mixpose(G,P,*B,smooth5((f-(n-46))/40));fg=curls(n,L=((0,.16),(n,.16)),R=((0,.24),(n,.24)),seed=50);G=setf(helpers(G),fg);G,P=standfeet(G,P,pl);w=wring(G,P,0*f)
    for F in('Left','Right'): G=mixarm(G,P,F,w[F],[],bump=wdir(G,'Chest',(.0,0,1))*(.02*ramp(n,10,60,n-60,n-10))[:,None])
    done(nm,G,P,pl,A,B,feetdone=True,press_=[('stack','Right','Left',np.ones(n),(0,-.1,1))],giro_fin=sgn*180.)
def Turn_L(): turnclip(REST+'Turn_L','69_16',[(0,120),(300,640)],1,False)
def Turn_R(): turnclip(REST+'Turn_R','69_18',[(0,296),(112,432),(132,484),(240,610),(262,630)],-1,False)
def Rest_Loop_A():
    from cr_sad import chain
    chain(REST+'Loop_A',[REST+x for x in('Mouth','Pace_Enter','Pace','Pace_Exit','Look_Up','Startle','Turn_L','Neck')])
if __name__=='__main__':
    for k in sys.argv[1:]: print('##',k,flush=True);globals()[k]()
