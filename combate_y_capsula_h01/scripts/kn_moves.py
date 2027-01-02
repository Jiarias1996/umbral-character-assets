"""every knife attack: capture, time map, footprints, blade, hand-made accents. Same method as pk_moves.py"""
from kn_build import *
DBG={}
def swarp(t,keys,ts):
    n=keys[-1][0]+1;x=curve(keys,n);y=gf(x,ts,mode='nearest');u=np.arange(n);x=np.clip(y+(x[0]-y[0])*np.exp(-u/ts/2)+(x[-1]-y[-1])*np.exp(-u[::-1]/ts/2),0,len(t['G'])-1.001);return dict(G=sample(t['G'],x),P=sample(t['P'],x),J={k:sample(v,x) for k,v in t['J'].items()},n=n)
def rotz(m,a): R_=Rz(np.array([np.radians(a)]))[0];return dict(m,G=np.einsum('ab,nibc->niac',R_,m['G']),P=m['P']@R_.T,J={k:v@R_.T for k,v in m['J'].items()})
def reference(nm,t,m,keys,a0,yaw,q):
    x=curve([(c,k-a0) for c,k in keys],m['n']);Z=Rz(np.array([np.radians(yaw)]))[0];sh=(q['P']-m['P']@Z.T)*[1,1,0];J={k:sample(v,x)@Z.T+sh for k,v in t['J'].items()};z=min(np.percentile(J['Ltoe'][:,2],4),np.percentile(J['Rtoe'][:,2],4));R={k:Z@sample(v,x) for k,v in t['R'].items()}
    os.makedirs(REF,exist_ok=True);np.savez(REF+f'{nm}.npz',**{'ref_'+k:(v-[0,0,z-.03]).astype(np.float32) for k,v in J.items()},**{'refR_'+k:R[k].astype(np.float32) for k in('hips','sp3','head')})
def hitpoint(G,P,h):
    s,part,f=h;H=FK(G[f:f+1],P[f:f+1],np.zeros((1,3)))[0];F=full[s];return (H[I[F+'IndexProximal']]+H[I[F+'MiddleProximal']])/2
def move(nm,src,keys,hits,bl,wa=(0,14),wb=None,A='g',B_='g',lift=None,sup='LR',mirror=False,hz=16,stand=None,face=None,yaw=None,aim=0.,at=(0,0),dz=0.,ov=(),rot=None,gz=(0,-6),gw=None,o1=None,marks=None,rounds=6,root=None,roll=(),k0=8,k1=14,tk={},base=None,slow=14,hold={},zt={},shiftB=None,guide=None,ps=1.,cross='Right',fr=None,fl=None,wpos={},lpos={},sit=None,turns=(),kn=None,pole=None,ts=2.):
    """bl: blade keys. hold: side -> weight of the guard arm. wpos/lpos: [(frame, wrist xyz from the Root, weight)] places the right / left wrist, elbow plane captured. turns: [(bone, axis, keys in degrees)]"""
    gg=kguard();ga=(gg[0],gg[1]) if A=='g' else IDLE;gb=(gg[0],gg[1]) if B_=='g' else IDLE;ha,hb=[gg[2] if x=='g' else IDLEH for x in(A,B_)]
    if shiftB is not None: gb=(gb[0],gb[1]+np.r_[shiftB,0.])
    a0=src[1];t=take(src[0],src[1],src[2],stand or(src[1],src[2]),face=face or src[1],mirror=mirror,hz=hz,**tk);m=swarp(t,[(c,k-a0) for c,k in keys],ts);n=m['n'];f=np.arange(n);wb=wb or(n-34,n-5)
    G=m['G'];G=rollsmooth(overlay(G,ov) if ov else G);m['G']=G;w=1-smoothw(f,*wa);v=smoothw(f,*wb)
    if yaw is None:
        yaw=0
        for _ in range(3):
            q=settle(rotz(m,yaw),sup,at,dz,o1=o1,slow=slow);p=[hitpoint(q['G'],q['P'],h)-OFFI for h in hits];b=np.mean([np.degrees(np.arctan2(x[0],-x[1])) for x in p]);yaw-=b-aim
        print('  giro de la toma',round(float(yaw),1))
    q=settle(rotz(m,yaw),sup,at,dz,o1=o1,slow=slow);G,P=q['G'],q['P']
    if ps!=1: P=P.copy();P[:,:2]=OFFI[:2]+(P[:,:2]-OFFI[:2])*ps
    if guide: P=guide(f,P)
    G,P=mixpose(G,P,ga[0],ga[1],w);G,P=mixpose(G,P,gb[0],gb[1],v)
    for b,ax,ks in turns: G=turn(G,b,eu(ax,curve(ks,n)))
    if hold:
        L=LOC(G);Lg=LOC(gg[0][None])[0]
        for s,ks in hold.items():
            u=curve(ks,n)
            for b in(full[s]+'Shoulder',full[s]+'UpperArm',full[s]+'LowerArm',full[s]+'Hand'): i=I[b];L[:,i]=sl(L[:,i],np.broadcast_to(Lg[i],L[:,i].shape).copy(),u)
        G=GLO(L)
    for k_,(z,a_,b_) in zt.items():
        h=hits[k_];s=h[0];rb=full[s]+'UpperArm';c=h[2];env=smoothw(f,c-a_,c-1)*(1-smoothw(f,c+2,c+b_));d=hitpoint(G,P,h)-FK(G[c:c+1],P[c:c+1],np.zeros((1,3)))[0,I[rb]];lat=unit(np.array([-d[1],d[0],0]));tot=0
        for _ in range(4): z1=hitpoint(turn(G.copy(),rb,Ro.from_rotvec(np.outer(env,lat)*tot).as_matrix()),P,h)[2];tot-=(z-z1)/np.linalg.norm(d[:2])
        print('  altura',h,'giro',round(float(np.degrees(tot)),1));G=turn(G,rb,Ro.from_rotvec(np.outer(env,lat)*tot).as_matrix())
    for s,K in(('R',wpos),('L',lpos)):
        if K: kk=sorted(K);ff=[x[0] for x in kk];wr=np.stack([PchipInterpolator(ff,[x[1][j] for x in kk])(np.clip(f,ff[0],ff[-1])) for j in range(3)],1);ww=curve([(0,0)]*(ff[0]>0)+[(x[0],x[2]) for x in kk]+[(n-1,0)]*(ff[-1]<n-1),n);wr=gf(wr,2.2,axis=0,mode='nearest');ww=gf(ww,2.2,mode='nearest')*(ww.max()>0);G=armik(G,P,s,wr,pole if s=='R' else None,ww)
    if gz is not None: G=gaze(G,gz[0],gz[1],(1-w)*(1-v) if gw is None else curve(gw,n),keep=.5)
    fg=fingk(n,fr or[(0,'grip'),(n-1,'grip')],fl or[(0,'cover'),(n-1,'cover')])
    G=soft(G);G=blade(G,P,bl,ha,hb);G=helpersf(G,fg);hw=lambda G,P,t:print('  ',t,[tuple(np.round(FK(G[h[2]:h[2]+1],P[h[2]:h[2]+1],np.zeros((1,3)))[0,I['RightHand']],2).tolist()) for h in hits]);hw(G,P,'muñeca antes')
    G,_=PC.unclip(G,FK(G,P,P*0),rounds=rounds,lock=1,verb=True)
    hw(G,P,'sin cuerpo')
    if marks is None:
        marks={}
        for s in'LR': marks[s]=[(0,n,GM[s],GY[s])] if s not in (lift or {}) else [(0,lift[s][0],GM[s],GY[s]),(lift[s][1],n,GM[s],GY[s])]
    reference(nm,t,m,keys,a0,yaw,q)
    G,tg,pw=feet(G,P,marks,rot);G,P,_=floorfix(G,P,tg,pw);G=helpersf(G,fg);H=FK(G,P,P*0)
    for c_ in([cross] if isinstance(cross,str) else cross or []): G,H=PC.apart(G,H,c_)
    hw(G,P,'sin cruces');G,_=PC.unclip(G,H,rounds=4,lock=1,verb=False);G=helpersf(G,fg);G,P=pin(G,P,ga,gb,k0,k1);G=helpersf(G,fg)
    r=np.zeros((n,3)) if root is None else root(P,n);H=save(OUT+nm+'.npz',G,P,r,hits=json.dumps([h for h in hits]),knife=(np.ones(n,bool) if kn is None else (np.arange(n)>=kn[0])&(np.arange(n)<=kn[1])));T=tip(G,H);vt=np.linalg.norm(np.gradient(T,axis=0),axis=1)*120;c0=gg[1]*[1,1,0]
    o=dict(s=round((n-1)/120,3),golpes=[dict(f=h[2],s=round(h[2]/120,3),punta=[round(float(x),2) for x in((T[h[2]]-c0)*[1,-1,1])],vel_punta=round(float(vt[max(0,h[2]-10):h[2]+6].max()),1)) for h in hits],rodilla_min={s:round(float(kneeflex(G,F).min())) for s,F in full.items()},baja=round(float(P[:,2].min()),3));print(nm,json.dumps(o,ensure_ascii=False))
IDLEH=handang(tr(IG[0,I['RightLowerArm']])@IG[0,I['RightHand']])
def H_(n,v,a,b): return [(0,0),(a,v),(b,v),(n,v*.6)]
def rootto(end,a,b):
    def r(P,n): w=smooth5((np.arange(n)-a)/(b-a))[:,None];return np.r_[end,0.]*w
    return r
D=lambda *v:tuple(v)
# wrists in metres from the Root (guard: shoulder R about (-.17,-.05,1.30)). blade keys with one tuple: roll (+ palm up), flexion (+ back), deviation (- blade in line with the forearm)
# 56_08: the actor swings his right fist down and across, brings it back and swings again
def Knife_Slash(): move('Knife_Slash',('56_08',500,700),[(0,550),(20,568),(28,576),(40,589),(52,602),(88,628)],[('R','puño',39)],[(22,(15,25,5)),(32,(60,30,-15)),(39,(76,5,-26)),(50,(70,-26,-20))],
    wa=(0,18),wb=(52,86),face=560,yaw=YC,ps=.7,hold=dict(L=H_(88,.75,10,60),R=[(0,0),(48,0),(66,.9),(88,1)]),wpos=[(31,(-.36,-.30,1.38),0),(39,(-.10,-.55,1.24),.85),(49,(.20,-.47,1.07),.9),(62,(.10,-.45,1.02),.9),(76,(-.14,-.385,1.0),.9)])
def Knife_Slash_Back(): move('Knife_Slash_Back',('56_08',500,700),[(0,598),(22,611),(34,624),(50,642),(62,655),(94,672)],[('R','puño',44)],[(9,(30,6,4)),(24,(12,-12,0)),(37,(-35,-20,-16)),(44,(-62,2,-26)),(56,(-50,26,-15))],
    wa=(0,24),wb=(58,92),face=560,yaw=YC,ps=.7,hold=dict(L=[(0,0),(16,.35),(40,.75),(64,.8),(94,.5)]),wpos=[(3,(-.19,-.375,.975),0),(10,(-.07,-.44,1.14),.8),(20,(.13,-.36,1.29),.8),(34,(.12,-.42,1.30),.85),(44,(-.13,-.56,1.24),.9),(54,(-.42,-.40,1.12),.8),(70,(-.3,-.36,1.0),0)])
YC=-10.
def Knife_Stab(): move('Knife_Stab',('86_06',4380,4530),[(0,4424),(16,4434),(30,4449),(36,4455),(74,4484),(88,4494)],[('R','puño',34)],[(16,(24,-6,-18)),(34,(.04,-1,.05),(0,-.15,-1),1.3,.1),(48,(24,0,-22))],
    wa=(0,16),wb=(42,84),face=4420,ps=.8,dz=.02,hold=dict(L=H_(88,.8,12,60)),zt={0:(1.17,14,20)})
def Knife_Stab_Up(): move('Knife_Stab_Up',('14_02',2140,2320),[(0,2182),(20,2204),(36,2222),(42,2228),(56,2242),(98,2290)],[('R','puño',37)],[(20,(20,-16,6)),(32,(30,-8,2)),(37,(28,8,-10)),(50,(28,6,-8))],
    wa=(0,20),wb=(46,94),face=2200,yaw=4.,dz=.05,ps=.7,pole=(-.55,.45,-.75),hold=dict(L=H_(98,.85,12,76),R=[(0,0),(36,0),(50,.9),(98,1)]),wpos=[(25,(-.29,-.10,.84),.3),(37,(-.13,-.50,1.03),.95),(46,(-.12,-.47,1.20),.95),(60,(-.17,-.41,1.12),.85),(80,(-.18,-.38,.98),.4)])
def Knife_Overhead(): move('Knife_Overhead',('86_05',6590,6770),[(0,6618),(26,6650),(42,6671),(52,6684),(60,6694),(100,6740)],[('R','puño',52)],[(26,(10,18,10)),(42,(8,16,6)),(52,(6,0,-20)),(62,(10,-8,-30))],
    wa=(0,22),wb=(62,96),face=6640,yaw=-20.,ps=.6,dz=.03,hold=dict(L=H_(100,.8,14,72)),wpos=[(20,(-.24,-.20,1.42),.5),(36,(-.30,-.06,1.60),.9),(44,(-.26,-.24,1.56),.7),(52,(-.11,-.55,1.20),.9),(61,(.0,-.43,.90),.9),(78,(-.12,-.38,.95),.8)])
def adv(ks):
    """path of the pelvis ahead (metres) by frame; the captured sway on the side stays at 40 per cent"""
    def g(f,P): y=PchipInterpolator([k for k,_ in ks],[v for _,v in ks])(f);x=P[:,0]-gf(P[:,0],25,mode='nearest');return np.stack([OFFI[0]+.4*x,OFFI[1]-gf(y,3,mode='nearest'),P[:,2]],1)
    return g
def Knife_Lunge():
    A=.80;n=146;e=np.array([0,-A]);off=lambda s,d:GM[s]+np.array([0,-d])
    move('Knife_Lunge',('135_09',215,372),[(0,236),(16,252),(36,274),(54,300),(64,314),(84,340),(n,370)],[('R','puño',53)],[(18,(24,-8,-10)),(40,(22,-4,-22)),(53,(.02,-1,.04),(0,-.15,-1),1.3,.1),(63,(.02,-1,.06),(0,-.15,-1),1.3,.1),(90,(28,0,-12))],wa=(0,18),wb=(66,130),face=330,yaw=12.,dz=.06,shiftB=e,root=rootto(e,10,118),
        marks=dict(R=[(0,19,GM['R'],GY['R']),(53,n,off('R',A),GY['R'])],L=[(0,70,GM['L'],GY['L']),(106,n,off('L',A),GY['L'])]),rot=dict(R=[(0,0),(30,0),(53,22),(74,22),(108,0),(n,0)],L=[(0,0),(44,0),(58,-20),(78,-20),(106,0),(n,0)]),
        guide=adv([(0,0),(12,-.02),(30,.16),(53,.50),(64,.535),(74,.55),(106,A-.015),(122,A),(n,A)]),hold=dict(L=[(0,0),(12,.5),(60,.6),(90,.7),(n,.7)],R=[(0,0),(66,0),(92,.8),(n,.9)]),
        wpos=[(30,(-.24,-.20,1.02),.35),(44,(-.16,-.72,1.14),.8),(53,(-.06,-1.08,1.19),.95),(62,(-.07,-1.10,1.18),.95),(76,(-.13,-1.02,1.10),.7),(96,(-.18,-1.1,1.0),0)],turns=[('Spine','x',[(0,0),(30,2),(53,7),(64,8),(90,2),(n,0)])],slow=20,k1=18)
def Knife_Combo():
    n=168;move('Knife_Combo',('56_08',500,790),[(0,550),(20,568),(28,576),(40,589),(52,602),(62,616),(77,638),(88,655),(103,684),(118,709),(126,718),(n,756)],[('R','puño',39),('R','puño',71),('R','puño',118)],
    [(22,(15,25,5)),(32,(60,30,-15)),(39,(76,5,-26)),(50,(60,-22,-20)),(61,(5,-16,-12)),(71,(-58,2,-26)),(82,(-45,24,-15)),(100,(14,-10,-10)),(118,(.0,-1,.08),(0,-.15,-1),1.3,.1),(132,(16,0,-22))],wa=(0,18),wb=(128,164),face=560,yaw=YC,ps=.7,hold=dict(L=[(0,0),(12,.75),(60,.6),(100,.9),(140,.7),(n,.5)]),
    wpos=[(31,(-.36,-.30,1.38),0),(39,(-.10,-.55,1.24),.85),(49,(.22,-.45,1.10),.9),(60,(.17,-.42,1.26),.9),(71,(-.12,-.56,1.24),.9),(81,(-.40,-.40,1.10),.8),(99,(-.28,-.14,1.08),.85),(118,(-.08,-.60,1.20),.95),(126,(-.08,-.57,1.19),.95),(148,(-.17,-.40,1.0),.7)],
    turns=[('Spine','z',[(0,0),(86,0),(100,-12),(118,16),(130,12),(154,0),(n,0)]),('Chest','x',[(0,0),(100,0),(118,7),(132,4),(154,0),(n,0)])])
def Knife_Desperate():
    n=232;move('Knife_Desperate',('79_08',80,420),[(0,140),(24,163),(38,180),(62,206),(74,219),(90,235),(106,251),(122,268),(144,292),(163,312),(178,328),(n,390)],[('R','puño',24),('R','puño',62),('R','puño',90),('R','puño',163)],
    [(12,(34,-10,-14)),(24,(.10,-1,.22),(0,-.15,-1),1.3,.1),(42,(40,-14,-10)),(62,(.0,-1,-.02),(-.3,-.1,-1),1.3,.1),(76,(30,8,-10)),(90,(-.02,-1,.42),(.3,-.1,-1),1.3,.1),(112,(10,-16,-4)),(144,(-14,16,-6)),(163,(.05,-1,.08),(.2,0,-1),1.3,.1),(184,(-10,-10,-16))],wa=(0,14),wb=(186,228),face=160,ps=1.1,hold=dict(L=[(0,0),(12,.5),(90,.35),(104,0),(150,0),(176,.5),(n,.5)]),gz=(0,-9),
    wpos=[(13,(-.26,-.20,1.14),.55),(24,(-.07,-.57,1.22),.9),(41,(-.28,-.20,1.08),.6),(62,(-.01,-.57,1.05),.92),(75,(-.27,-.22,1.22),.6),(90,(-.15,-.60,1.28),.92),(116,(-.26,-.22,1.02),.5),(143,(-.38,-.10,1.20),.6),(163,(-.03,-.63,1.09),.95),(171,(-.01,-.60,1.05),.9),(200,(-.16,-.38,1.0),.4)],
    turns=[('Spine','x',[(0,0),(13,-2),(24,9),(42,1),(62,14),(76,5),(90,12),(122,0),(142,-3),(163,19),(190,7),(n,0)]),('Chest','z',[(0,0),(13,-8),(24,8),(41,-9),(62,11),(75,-7),(90,9),(120,-4),(143,-12),(163,12),(200,0),(n,0)]),('Head','y',[(0,0),(24,-5),(62,4),(90,-7),(130,2),(163,6),(200,0),(n,0)])],fl=[(0,'cover'),(20,'claw'),(60,'open'),(100,'claw'),(118,'open'),(150,'open'),(190,'claw'),(n,'cover')])
def Knife_Stab_Grab():
    n=152;move('Knife_Stab_Grab',('86_06',4370,4530),[(0,4396),(20,4416),(34,4427),(48,4444),(57,4455),(72,4443),(80,4443),(91,4455),(100,4461),(n,4500)],[('R','puño',57),('R','puño',90)],
    [(20,(24,-14,-4)),(40,(26,-16,-6)),(57,(.08,-1,.0),(0,-.1,-1),1.3,.12),(73,(28,-14,-10)),(90,(.05,-.95,.2),(0,-.1,-1),1.3,.12),(106,(24,-4,-16))],wa=(0,16),wb=(104,148),face=4420,yaw=-20.,ps=.8,dz=.02,
    lpos=[(7,(.07,-.40,1.17),0),(21,(.11,-.60,1.33),.95),(30,(.11,-.60,1.32),1),(46,(.12,-.49,1.30),1),(57,(.13,-.45,1.29),1),(73,(.12,-.48,1.31),1),(90,(.13,-.43,1.28),1),(102,(.12,-.46,1.28),1),(126,(.09,-.41,1.18),0)],
    wpos=[(30,(-.24,-.28,.96),.6),(45,(-.33,-.06,.95),.95),(57,(-.15,-.50,.95),.95),(64,(-.16,-.47,.95),.95),(78,(-.33,-.08,.97),.95),(90,(-.15,-.51,1.00),.95),(98,(-.15,-.49,.99),.9),(122,(-.19,-.38,.96),0)],cross=('Right',),pole=(-.6,.45,-.75),
    fl=[(0,'cover'),(12,'open'),(21,'open'),(29,'grab'),(100,'grab'),(112,'open'),(n,'cover')],turns=[('Spine','x',[(0,0),(21,4),(57,8),(73,4),(90,11),(110,4),(n,0)]),('Chest','z',[(0,0),(21,-10),(40,-6),(57,10),(73,-4),(90,12),(112,0),(n,0)])])
SF=.34
def Knife_Step_Fwd():
    n=92;e=np.array([0,-SF]);move('Knife_Step_Fwd',('17_10',1980,2120),[(0,2018),(n,2086)],[('R','puño',0)],[(40,(36,-3,-5))],wa=(0,18),wb=(56,88),face=2050,yaw=0.,shiftB=e,root=rootto(e,6,76),hold=dict(L=[(0,0),(14,.8),(74,.8),(n,1)],R=[(0,0),(14,.85),(74,.85),(n,1)]),
        marks=dict(L=[(0,8,GM['L'],GY['L']),(36,n,GM['L']+e,GY['L'])],R=[(0,34,GM['R'],GY['R']),(66,n,GM['R']+e,GY['R'])]),guide=adv([(0,0),(8,.015),(36,.19),(66,SF-.01),(76,SF+.004),(n,SF)]))
def Knife_Step_Back():
    n=96;e=np.array([0,SF]);move('Knife_Step_Back',('14_01',4640,4800),[(0,4700),(n,4768)],[('R','puño',0)],[(44,(28,4,-1))],wa=(0,18),wb=(58,92),face=4700,yaw=0.,shiftB=e,root=rootto(e,6,80),hold=dict(L=[(0,0),(14,.8),(74,.8),(n,1)],R=[(0,0),(14,.85),(74,.85),(n,1)]),
        marks=dict(R=[(0,7,GM['R'],GY['R']),(35,n,GM['R']+e,GY['R'])],L=[(0,37,GM['L'],GY['L']),(70,n,GM['L']+e,GY['L'])]),guide=adv([(0,0),(7,-.01),(36,-.17),(68,-SF+.015),(80,-SF-.003),(n,-SF)]))
def Knife_Enter():
    e=-GO;n=112;ih=IH[0,I['RightHand']];move('Knife_Enter',('56_06',300,500),[(0,352),(34,388),(58,412),(n,424)],[('R','puño',0)],[(20,(10,6,4)),(34,(-10,16,0)),(52,(0,-4,-4)),(66,(14,-6,-10)),(84,(30,2,-8))],A='i',pole=(-.55,.8,-.1),wa=(0,18),wb=(44,98),face=330,yaw=0.,hz=12,shiftB=e,root=rootto(e,16,78),o1=0,kn=(36,10**6),
        fr=[(0,'idle'),(8,'idle'),(20,'open'),(30,'open'),(38,'grip'),(66,'grip'),(78,'loose'),(90,'grip'),(n,'grip')],fl=[(0,'idle'),(12,'idle'),(40,'open'),(70,'claw'),(n,'cover')],
        marks=dict(L=[(0,24,IB['L'],IY['L']),(56,n,GR['L'],GY['L'])],R=[(0,n,IB['R'],IY['R'])]),rot=dict(R=[(0,0),(26,0),(58,np.degrees(GY['R']-IY['R'])),(n,np.degrees(GY['R']-IY['R']))]),
        guide=lambda f,P:P+np.outer(smooth5((f-16)/46),[GPEL[0]-OFFI[0],GPEL[1]-OFFI[1],0])-(P*[1,1,0]-P[0]*[1,1,0])+(OFFI-P[0]*[1,1,0]),gz=(0,-4),
        wpos=[(6,tuple(ih),0),(20,(ih[0]-.03,.08,.90),.9),(31,(-.20,.13,.955),1),(37,(-.20,.125,.965),1),(50,(-.31,.03,.95),1),(63,(-.30,-.17,.97),1),(80,(-.215,-.31,.99),.7),(100,(-.19,-.37,.975),0)],lpos=[(16,tuple(IH[0,I['LeftHand']]),0),(44,(.13,-.26,1.16),.5),(70,(.08,-.3,1.16),0)],
        turns=[('Chest','z',[(0,0),(20,-9),(34,-13),(56,3),(80,0),(n,0)]),('Spine','x',[(0,0),(30,5),(60,2),(90,0),(n,0)])])
def Knife_Exit():
    e=GM['L']-IB['L'];k=np.degrees(IY['L']-GY['L']);n=132;ih=IH[0,I['RightHand']]+np.r_[e,0];move('Knife_Exit',('56_04',3100,3300),[(0,3172),(38,3206),(74,3238),(96,3252),(n,3266)],[('R','puño',0)],[(30,(26,4,-4)),(56,(0,-4,-4)),(74,(-10,16,0)),(96,(6,8,2))],B_='i',pole=(-.55,.8,-.1),wa=(0,26),wb=(70,126),face=3160,yaw=0.,hz=12,shiftB=e,root=rootto(e,24,88),kn=(-1,78),
        fr=[(0,'grip'),(16,'grip'),(30,'loose'),(44,'grip'),(74,'grip'),(86,'open'),(112,'idle'),(n,'idle')],fl=[(0,'cover'),(20,'cover'),(64,'idle'),(n,'idle')],
        marks=dict(R=[(0,32,GM['R'],GY['R']),(80,n,IB['R']+e,IY['R'])],L=[(0,n,GM['L'],GY['L'])]),rot=dict(L=[(0,0),(36,0),(78,k),(n,k)]),guide=lambda f,P:P*[0,0,1]+OFFI+np.outer(smooth5((f-20)/60),[e[0],e[1],0]),gz=(0,0),
        wpos=[(22,(-.2,-.36,.96),0),(44,(-.29+e[0],-.12+e[1]*.5,.93),.9),(62,(-.24+e[0],.09+e[1]*.85,.95),1),(74,(-.20+e[0],.13+e[1],.955),1),(82,(-.20+e[0],.125+e[1],.95),1),(98,(ih[0]-.03,ih[1]+.08,ih[2]+.04),.7),(116,tuple(ih),0)],
        turns=[('Chest','z',[(0,0),(40,0),(70,-12),(82,-11),(108,0),(n,0)]),('Head','z',[(0,0),(26,9),(44,12),(62,-6),(80,-16),(106,0),(n,0)]),('Head','x',[(0,0),(50,2),(74,9),(104,0),(n,0)])])
def Knife_Down_Stab():
    n=184
    def g(f,P): u=smooth5((f-22)/44)*(1-smooth5((f-96)/62));P=P.copy();P[:,1]-=.17*u;P[:,0]+=.01*u;P[:,2]-=.20*u;return P
    move('Knife_Down_Stab',('86_06',5930,6180),[(0,5952),(26,5978),(50,5998),(66,6012),(74,6017),(98,6019),(n,6150)],[('R','puño',68)],[(28,(6,16,8)),(50,(8,14,2)),(68,(.0,-.35,-.94),(0,-1,0),1.2,.15),(82,(.0,-.35,-.94),(0,-1,0),1.2,.15),(110,(20,-4,-14))],wa=(0,24),wb=(98,166),face=5960,yaw=-12.,ps=.7,dz=.0,guide=g,gz=(0,-26),gw=[(0,0),(26,.5),(56,1),(96,1),(150,0),(n,0)],
        hold=dict(L=[(0,0),(14,.5),(80,.5),(n,.8)],R=[(0,0),(92,0),(118,.8),(n,1)]),wpos=[(28,(-.29,-.10,1.50),.5),(46,(-.33,-.20,1.40),.9),(50,(-.36,-.30,1.30),.95),(58,(-.33,-.52,1.00),.95),(68,(-.07,-.76,.52),.97),(80,(-.07,-.75,.49),.97),(94,(-.12,-.62,.66),.95),(116,(-.2,-.44,.90),.6),(146,(-.2,-.38,.97),0)],lpos=[(26,(.1,-.4,1.1),0),(46,(.22,-.52,1.02),.8),(64,(.24,-.62,.74),.9),(92,(.25,-.58,.76),.9),(122,(.1,-.42,1.0),0)],
        turns=[('Spine','x',[(0,0),(48,-4),(70,-10),(96,-10),(130,0),(n,0)]),('RightFoot','x',[(0,0),(26,0),(60,34),(100,34),(146,0),(n,0)])],fl=[(0,'cover'),(40,'open'),(90,'claw'),(n,'cover')],pole=(-.8,.3,.1))
def Knife_Threat():
    n=196;move('Knife_Threat',('56_08',560,800),[(0,604),(20,614),(34,618),(48,642),(61,630),(76,650),(104,668),(122,706),(136,722),(n,770)],[('R','puño',34),('R','puño',48),('R','puño',61),('R','puño',122)],
    [(20,(24,4,-12)),(34,(62,-16,-22)),(48,(-40,14,-22)),(61,(50,-18,-20)),(76,(-26,18,-18)),(100,(20,0,-14)),(122,(10,0,-30)),(136,(18,2,-20))],wa=(0,22),wb=(136,190),face=560,yaw=YC,ps=.6,hold=dict(L=[(0,0),(20,.9),(140,.9),(n,1)],R=[(0,0),(7,.95),(150,.95),(n,1)]),gz=(0,-5),ts=5.,
    wpos=[(4,(-.19,-.37,.97),0),(18,(-.20,-.44,1.06),.9),(34,(.12,-.50,1.17),.95),(48,(-.34,-.46,1.13),.95),(61,(.05,-.53,1.19),.95),(76,(-.27,-.49,1.10),.95),(100,(-.17,-.43,1.05),.95),(112,(-.18,-.38,1.07),.95),(122,(-.10,-.60,1.17),.95),(134,(-.15,-.43,1.06),.95),(164,(-.18,-.375,.98),0)],turns=[('Spine','x',[(0,0),(34,4),(100,0),(122,8),(140,-3),(n,0)])])
