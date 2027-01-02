"""every blow: capture, time map, footprints, hand-made accents"""
from pk_build import *
DBG={}
def rotz(m,a): R_=Rz(np.array([np.radians(a)]))[0];return dict(m,G=np.einsum('ab,nibc->niac',R_,m['G']),P=m['P']@R_.T,J={k:v@R_.T for k,v in m['J'].items()})
def reference(nm,t,m,keys,a0,yaw,q):
    """the capture itself, same timing and same spot, for the comparison video"""
    x=curve([(c,k-a0) for c,k in keys],m['n']);Z=Rz(np.array([np.radians(yaw)]))[0];sh=(q['P']-m['P']@Z.T)*[1,1,0];J={k:sample(v,x)@Z.T+sh for k,v in t['J'].items()};z=min(np.percentile(J['Ltoe'][:,2],4),np.percentile(J['Rtoe'][:,2],4));R={k:Z@sample(v,x) for k,v in t['R'].items()}
    os.makedirs(PK+'ref',exist_ok=True);np.savez(PK+f'ref/{nm}.npz',**{'ref_'+k:(v-[0,0,z-.03]).astype(np.float32) for k,v in J.items()},**{'refR_'+k:R[k].astype(np.float32) for k in('hips','sp3','head')})
def hitpoint(G,P,h):
    s,part,f=h;H=FK(G[f:f+1],P[f:f+1],np.zeros((1,3)))[0];F=full[s]
    return (H[I[F+'IndexProximal']]+H[I[F+'MiddleProximal']])/2 if part=='puño' else H[I[F+'LowerLeg']] if part=='rodilla' else H[I[F+'Toes']]
def move(nm,src,keys,hits,wa=(0,12),wb=None,A='g',B='g',lift={},sup='LR',mirror=False,hz=16,stand=None,face=None,yaw=None,aim=0.,at=(0,0),dz=0.,ov=(),fk=None,rot=None,gz=(0,-4),gw=None,o1=None,marks=None,rounds=4,root=None,roll=(),k0=8,k1=12,tk={},base=None,slow=14,hold={},zt={},shiftB=None,guide=None,ps=1.,cross=None):
    """src (take,first,last) around the blow; keys (clip frame, capture frame). lift: side -> (leaves, lands): that foot is in the air between them. marks: side -> full list of marks, for the clips that travel"""
    ga=guard() if A=='g' else IDLE if A=='i' else A;gb=guard() if B=='g' else IDLE if B=='i' else B
    if shiftB is not None: gb=(gb[0],gb[1]+np.r_[shiftB,0.])
    a0=src[1];t=take(src[0],src[1],src[2],stand or(src[1],src[2]),face=face or src[1],mirror=mirror,hz=hz,**tk);m=warp(t,[(c,k-a0) for c,k in keys]);n=m['n'];f=np.arange(n);wb=wb or(n-30,n-4)
    G=m['G'];G=rollsmooth(overlay(G,ov) if ov else G);m['G']=G
    w=1-smoothw(f,*wa);v=smoothw(f,*wb)
    base=OFFI if base is None else base
    if yaw is None:
        yaw=0
        for _ in range(3):
            q=settle(rotz(m,yaw),sup,at,dz,o1=o1,slow=slow);p=[hitpoint(q['G'],q['P'],h)-OFFI for h in hits if h[1]!='guardia'];b=np.mean([np.degrees(np.arctan2(x[0],-x[1])) for x in p]);yaw-=b-aim      # the blow lands straight ahead
        print('  giro de la toma',round(float(yaw),1))
    q=settle(rotz(m,yaw),sup,at,dz,o1=o1,slow=slow);G,P=q['G'],q['P']
    for s,ks in roll: y=G[:,I[full[s]+'LowerArm'],:,1];R_=eqrot(y,np.radians(curve(ks,n)));G=G.copy();[G.__setitem__((slice(None),i),R_@G[:,i]) for i in SUB[full[s]+'Hand']]
    if ps!=1: P=P.copy();P[:,:2]=OFFI[:2]+(P[:,:2]-OFFI[:2])*ps
    if guide: P=guide(f,P)
    G,P=mixpose(G,P,ga[0],ga[1],w);G,P=mixpose(G,P,gb[0],gb[1],v)
    # the hand that does not hit goes back to cover: part of the way to its place in the guard
    if hold:
        L=LOC(G);Lg=LOC(ga[0][None])[0]
        for s,ks in hold.items():
            u=curve(ks,n)
            for b in(full[s]+'Shoulder',full[s]+'UpperArm',full[s]+'LowerArm',full[s]+'Hand'): i=I[b];L[:,i]=sl(L[:,i],np.broadcast_to(Lg[i],L[:,i].shape).copy(),u)
        G=GLO(L)
    # height of the blow: the whole arm (or leg) turns at the shoulder (hip) around the contact, and only there
    for k_,(z,a_,b_) in zt.items():
        h=hits[k_];s=h[0];rb=full[s]+('UpperArm' if h[1]=='puño' else 'UpperLeg');c=h[2];env=smoothw(f,c-a_,c-1)*(1-smoothw(f,c+2,c+b_));d=hitpoint(G,P,h)-FK(G[c:c+1],P[c:c+1],np.zeros((1,3)))[0,I[rb]];lat=unit(np.array([-d[1],d[0],0]));tot=0
        for _ in range(4): z1=hitpoint(turn(G.copy(),rb,Ro.from_rotvec(np.outer(env,lat)*tot).as_matrix()),P,h)[2];tot-=(z-z1)/np.linalg.norm(d[:2])
        print('  altura',h,'giro',round(float(np.degrees(tot)),1));G=turn(G,rb,Ro.from_rotvec(np.outer(env,lat)*tot).as_matrix())
    if gz: G=gaze(G,gz[0],gz[1],(1-w)*(1-v) if gw is None else curve(gw,n),keep=.5)
    fg=fingers(n,fk or[(0,1),(n-1,1)]);G=helpersf(G,fg)
    G,_=PC.unclip(G,FK(G,P,P*0),rounds=rounds,lock=1,verb=True)
    if marks is None:
        marks={}
        for s in'LR': marks[s]=[(0,n,GM[s],GY[s])] if s not in (lift or {}) else [(0,lift[s][0],GM[s],GY[s]),(lift[s][1],n,GM[s],GY[s])]
    b_=balls(G,P)
    for s in lift or {}: z=b_[s][:,2]-np.minimum(b_['L'][:,2],b_['R'][:,2]);u=np.where(z>.03)[0];print('  pie en el aire segun la toma',s,int(u[0]),int(u[-1]))
    DBG.update(G=G,P=P);reference(nm,t,m,keys,a0,yaw,q)
    G,tg,pw=feet(G,P,marks,rot);G,P,_=floorfix(G,P,tg,pw);G=helpersf(G,fg);H=FK(G,P,P*0)
    if cross: G,H=PC.apart(G,H,full[cross])
    G,_=PC.unclip(G,H,rounds=4,lock=1,verb=False);G=helpersf(G,fg);G,P=pin(G,P,ga,gb,k0,k1)
    r=np.zeros((n,3)) if root is None else root(P,n);H=save(OUT+nm+'.npz',G,P,r,hits=json.dumps([h for h in hits]))
    o=measure(nm,G,H,r,[h for h in hits if h[1]!='guardia']);o['rodilla_min']={s:round(float(kneeflex(G,F).min()),1) for s,F in full.items()};o['baja_pelvis']=round(float(P[:,2].min()),3);print(nm,json.dumps(o,ensure_ascii=False));DBG.update(G1=G,H1=H)
def H_(n,v,a,b): return [(0,0),(a,v),(b,v),(n,v*.6)]
def Punch_Jab(): move('Punch_Jab',('14_03',4300,4460),[(0,4326),(10,4332),(20,4346),(29,4357),(64,4393)],[('L','puño',20)],wa=(0,12),wb=(24,58),face=4330,dz=.06,ps=.6,hold=dict(R=H_(64,.85,10,42)),zt={0:(1.40,13,18)})
def Punch_Cross(): move('Punch_Cross',('14_03',4300,4460),[(0,4349),(9,4357),(22,4371),(64,4416),(88,4442)],[('R','puño',22)],wa=(0,15),wb=(38,82),face=4330,dz=.055,ps=.75,hold=dict(L=H_(88,.7,12,60)),zt={0:(1.40,13,22)})
def Punch_Combo(): move('Punch_Combo',('14_01',5270,5420),[(0,5292),(20,5313),(42,5336),(65,5360),(112,5408)],[('R','puño',20),('L','puño',42),('R','puño',66)],wa=(0,12),wb=(76,108),face=5290,dz=.055,ps=.75,zt={0:(1.38,12,13),1:(1.37,12,12),2:(1.40,12,20)})
def Punch_Hook(): move('Punch_Hook',('14_01',2850,2990),[(0,2884),(9,2893),(26,2911),(75,2962),(92,2982)],[('L','puño',26)],cross='L',wa=(0,16),wb=(38,86),face=2912,dz=.03,ps=.8,hold=dict(R=H_(92,.92,10,62)),zt={0:(1.43,12,18)})
def Punch_Uppercut(): move('Punch_Uppercut',('14_03',2970,3110),[(0,2994),(15,3010),(35,3031),(41,3038),(83,3080),(100,3100)],[('R','puño',37)],cross='R',wa=(0,18),wb=(46,94),face=2990,dz=.03,ps=.8,hold=dict(L=H_(100,.85,12,78)),zt={0:(1.30,12,18)})
GA=lambda n,v: dict(L=[(0,0),(12,v),(n-20,v),(n,0)],R=[(0,0),(12,v*.8),(n-20,v*.8),(n,0)])
def Kick_Front(): move('Kick_Front',('86_06',3420,3640),[(0,3452),(22,3480),(44,3507),(56,3520),(96,3566),(116,3588)],[('R','pie',44)],wa=(0,14),wb=(78,112),sup='L',lift=dict(R=(10,92)),face=3580,at=(.04,-.05),hold=GA(116,.35),rot=dict(L=[(0,0),(44,12),(60,12),(96,0),(116,0)]))
def Kick_Round(): move('Kick_Round',('86_08',3960,4200),[(0,4005),(24,4034),(46,4061),(56,4073),(104,4128),(126,4150)],[('R','pie',46)],wa=(0,18),wb=(84,122),sup='L',lift=dict(R=(6,102)),face=3980,hold=dict(L=[(0,0),(12,.3),(106,.3),(126,0)]),rot=dict(L=[(0,0),(14,4),(40,34),(62,34),(100,0),(126,0)]))
def Kick_Low(): move('Kick_Low',('143_24',540,730),[(0,580),(20,602),(38,622),(46,631),(84,670),(104,690)],[('R','pie',38)],wa=(0,14),wb=(60,100),sup='L',lift=dict(R=(9,74)),face=560,at=(.04,.04),hold=GA(104,.6),zt={0:(.52,24,26)},rot=dict(L=[(0,0),(38,10),(50,10),(80,0),(104,0)]))
def Knee_Strike(): move('Knee_Strike',('86_06',6180,6380),[(0,6200),(14,6222),(28,6243),(42,6262),(56,6290),(96,6336),(112,6352)],[('R','rodilla',42)],wa=(0,14),wb=(76,108),sup='L',lift=dict(R=(12,98)),face=6190,at=(.04,-.01),fk=[(0,1),(12,.3),(24,.8),(60,.8),(88,1),(112,1)],rot=dict(L=[(0,0),(42,10),(56,10),(90,0),(112,0)]))

def rootto(end,a,b):
    """the Root goes from its place to `end`, following the body between frames a and b"""
    def r(P,n): w=smooth5((np.arange(n)-a)/(b-a))[:,None];return np.r_[end,0.]*w
    return r
def Fight_Enter():
    e=-GO;move('Fight_Enter',('56_06',300,500),[(0,352),(26,384),(46,410),(84,417)],[('L','guardia',0)],A='i',wa=(0,14),wb=(34,78),face=330,yaw=0.,hz=12,shiftB=e,fk=[(0,0),(10,0),(28,1),(84,1)],root=rootto(e,8,56),o1=0,
        marks=dict(L=[(0,12,IB['L'],IY['L']),(38,84,GR['L'],GY['L'])],R=[(0,84,IB['R'],IY['R'])]),rot=dict(R=[(0,0),(16,0),(44,np.degrees(GY['R']-IY['R'])),(84,np.degrees(GY['R']-IY['R']))]),guide=lambda f,P:P+np.outer(smooth5((f-8)/40),[GPEL[0]-OFFI[0],GPEL[1]-OFFI[1],0])-(P*[1,1,0]-P[0]*[1,1,0])+(OFFI-P[0]*[1,1,0]),gz=(0,-4))
def Fight_Exit():
    e=GM['L']-IB['L'];k=np.degrees(IY['L']-GY['L']);move('Fight_Exit',('56_04',3100,3300),[(0,3172),(30,3204),(58,3236),(76,3250),(104,3262)],[('L','guardia',0)],B='i',wa=(0,20),wb=(44,98),face=3160,yaw=0.,hz=12,shiftB=e,fk=[(0,1),(16,1),(46,0),(104,0)],root=rootto(e,16,72),
        marks=dict(R=[(0,24,GM['R'],GY['R']),(62,104,IB['R']+e,IY['R'])],L=[(0,104,GM['L'],GY['L'])]),rot=dict(L=[(0,0),(30,0),(66,k),(104,k)]),guide=lambda f,P:P*[0,0,1]+OFFI+np.outer(smooth5((f-14)/56),[e[0],e[1],0]),gz=(0,0))
def Punch_Desperate():
    st=np.array([.02,-.46]);e=st+0;n=124
    move('Punch_Desperate',('76_02',1000,1164),[(0,1052),(34,1097),(44,1108),(70,1134),(100,1156),(n,1163)],[('L','puño',34)],A='i',B='i',wa=(0,12),wb=(58,116),face=1040,hz=14,shiftB=e,fk=[(0,0),(14,1),(70,1),(104,0),(n,0)],root=rootto(e,8,84),sup='R',
        marks=dict(L=[(0,9,IB['L'],IY['L']),(33,n,IB['L']+e,IY['L'])],R=[(0,58,IB['R'],IY['R']),(92,n,IB['R']+e,IY['R'])]),rot=dict(R=[(0,0),(14,0),(34,-24),(58,-30),(92,0),(n,0)]),zt={0:(1.27,18,24)},gz=(0,-4))
def Kick_Shove():
    n=128;move('Kick_Shove',('143_24',200,420),[(0,250),(12,261),(24,277),(40,297),(51,309),(88,345),(n,386)],[('L','pie',40)],A='i',B='i',wa=(0,14),wb=(70,122),face=210,at=(-.05,-.02),hz=14,sup='R',lift=None,fk=[(0,0),(14,.8),(70,.8),(112,0),(n,0)],
        marks=dict(L=[(0,12,IB['L'],IY['L']),(88,n,IB['L'],IY['L'])],R=[(0,n,IB['R'],IY['R'])]),rot=dict(R=[(0,0),(10,-6),(34,-44),(58,-44),(92,0),(n,0)]),gz=(0,-4))
