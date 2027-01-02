"""every blow: capture, time map, footprints, hand-made accents"""
from p2_build import *
DBG={};WEXT=13.       # the back of the glove is 22 degrees off the line wrist-knuckle joints
def rotz(m,a): R_=Rz(np.array([np.radians(a)]))[0];return dict(m,G=np.einsum('ab,nibc->niac',R_,m['G']),P=m['P']@R_.T,J={k:v@R_.T for k,v in m['J'].items()})
def reference(nm,t,m,keys,a0,yaw,q):
    """the capture itself, same timing and same spot, for the comparison video"""
    x=curve([(c,k-a0) for c,k in keys],m['n']);Z=Rz(np.array([np.radians(yaw)]))[0];sh=(q['P']-m['P']@Z.T)*[1,1,0];J={k:sample(v,x)@Z.T+sh for k,v in t['J'].items()};z=min(np.percentile(J['Ltoe'][:,2],4),np.percentile(J['Rtoe'][:,2],4));R={k:Z@sample(v,x) for k,v in t['R'].items()}
    os.makedirs(PK+'ref',exist_ok=True);np.savez(PK+f'ref/{nm}.npz',**{'ref_'+k:(v-[0,0,z-.03]).astype(np.float32) for k,v in J.items()},**{'refR_'+k:R[k].astype(np.float32) for k in('hips','sp3','head')})
def hitpoint(G,P,h):
    s,part,f=h;H=FK(G[f:f+1],P[f:f+1],np.zeros((1,3)))[0];F=full[s]
    return (H[I[F+'IndexProximal']]+H[I[F+'MiddleProximal']])/2 if part=='puño' else H[I[F+'LowerLeg']] if part=='rodilla' else H[I[F+'Toes']]
def move(nm,src,keys,hits,wa=(0,12),wb=None,A='g',B='g',lift={},sup='LR',mirror=False,hz=16,stand=None,face=None,yaw=None,aim=0.,at=(0,0),dz=0.,ov=(),fk=None,rot=None,gz=(0,-4),gw=None,o1=None,marks=None,rounds=4,root=None,roll=(),k0=8,k1=12,tk={},base=None,slow=14,hold={},zt={},shiftB=None,guide=None,ps=1.,cross=None,elb=None,swiv=None,step=None,piv=None,drive=None,squeeze=None,late=None,wrist=True,zmix=(.36,.64),ctk=.62,ct=None,impact=True,face_hit=None):
    """src (take,first,last) around the blow; keys (clip frame, capture frame). lift: side -> (leaves, lands): that foot is in the air between them. marks: side -> full list of marks, for the clips that travel"""
    ga=guard() if A=='g' else IDLE if A=='i' else A;gb=guard() if B=='g' else IDLE if B=='i' else B
    if shiftB is not None: gb=(gb[0],gb[1]+np.r_[shiftB,0.])
    a0=src[1];t=take(src[0],src[1],src[2],stand or(src[1],src[2]),face=face or src[1],mirror=mirror,hz=hz,**tk);m=warp(t,[(c,k-a0) for c,k in keys]);n=m['n'];f=np.arange(n);wb=wb or(n-30,n-4)
    if drive:        # hips: more coil and more thrust than the capture, [(frame, degrees about the vertical)]; the trunk gets 40% of it
        ov=tuple(ov)+(('all','z',drive),('torso','z',[(a,-.6*b) for a,b in drive]))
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
    bl=[h for h in hits if h[1]!='guardia']
    # elbow: a hook closes to 95-110 degrees, a straight that came out short opens
    for k_,(an,a_,b_) in (elb or {}).items():
        s_,_,c=bl[k_];F=full[s_];iu,il=I[F+'UpperArm'],I[F+'LowerArm'];env=smoothw(f,c-a_,c-(1 if (180-an)<40 else 8))*(1-smoothw(f,c+2,c+b_));y1,y2=G[:,iu,:,1],G[:,il,:,1];ax=np.cross(y1,y2);ax=unit(gf(unit(ax),2,axis=0,mode='nearest'));cf_=np.degrees(np.arccos(np.clip((y1*y2).sum(1),-1,1)));cur=cf_[c];dl=np.full(n,(180-an)-cur) if (180-an)<cur else gf(np.maximum((180-an)-cf_,0),2,mode='nearest');R_=eqrot(ax,np.radians(dl*env));print('  codo de',round(180-cur),'a',an)
        for i in SUB[F+'LowerArm']: G[:,i]=R_@G[:,i]
    for k_,(an,a_,b_) in (swiv or {}).items():      # the elbow comes up behind the fist, the fist stays where it is
        s_,_,c=bl[k_];F=full[s_];env=smoothw(f,c-a_,c-2)*(1-smoothw(f,c+2,c+b_));H_0=FK(G,P,P*0);ax=unit(H_0[:,I[F+'Hand']]-H_0[:,I[F+'UpperArm']]);hg=G[:,SUB[F+'Hand']].copy();R_=eqrot(ax,np.radians(an*(1 if s_=='L' else -1)*env))
        for i in SUB[F+'UpperArm']: G[:,i]=R_@G[:,i]
        G[:,SUB[F+'Hand']]=sl(G[:,SUB[F+'Hand']],hg,np.full((n,len(SUB[F+'Hand'])),.6))
    if step:          # a small step of the front foot before the blow lands, and back: side -> (leaves, lands, metres forward, leaves, lands)
        for s_,(a_,b_,d_,c_,e_) in step.items(): P=P+np.outer(.5*(smoothw(f,a_,b_+2)-smoothw(f,c_-4,e_+2)),[d_[0],-d_[1],0])
    # height of the blow: clavicle and arm share it. The whole arm (or leg) turns at the shoulder (hip) around the contact, and only there
    for k_,(z,a_,b_) in zt.items():
        h=hits[k_];s=h[0];rb=full[s]+('UpperArm' if h[1]=='puño' else 'UpperLeg');c=h[2];env=smoothw(f,c-a_,c-1)*(1-smoothw(f,c+2,c+b_));d=hitpoint(G,P,h)-FK(G[c:c+1],P[c:c+1],np.zeros((1,3)))[0,I[rb]];lat=unit(np.array([-d[1],d[0],0]));tot=0;sg=1 if s=='L' else -1
        def lift_(G,tot):
            if h[1]!='puño': return turn(G,rb,Ro.from_rotvec(np.outer(env,lat)*tot).as_matrix())
            cl=np.radians(15)*np.tanh(tot*zmix[0]/np.radians(15));pr=np.radians(-sg*9)          # the shoulder blade goes forward and up with the arm: no wrinkle at the joint
            G=turn(G,'UpperChest',Ro.from_rotvec(np.outer(env,lat)*tot*.12).as_matrix());G=turn(G,full[s]+'Shoulder',Ro.from_rotvec(np.outer(env,[0,0,pr])+np.outer(env,lat)*cl).as_matrix());return turn(G,rb,Ro.from_rotvec(np.outer(env,lat)*(tot*.88-cl)+np.outer(env,[0,0,-pr*.8])).as_matrix())
        for _ in range(7): z1=hitpoint(lift_(G.copy(),tot),P,h)[2];tot-=(z-z1)/np.linalg.norm(d[:2])
        print('  altura',h,'giro',round(float(np.degrees(tot)),1));G=lift_(G,tot)
    if gz: G=gaze(G,gz[0],gz[1],(1-w)*(1-v) if gw is None else curve(gw,n),keep=.5)
    ga0=G0 if A=='g' else 0;gb0=G0 if B=='g' else 0
    if fk is None:
        fk=[(0,ga0)]
        for h in bl:
            c=h[2]
            for a_,v_ in((c-13,ga0*.96),(c-5,1.03),(c+4,1.04),(c+18,.68)): 
                if a_>fk[-1][0]+1 and a_<n-10: fk.append((a_,v_))
        fk.append((n-1,gb0))
    # knuckles in line with the forearm when the fist lands
    if wrist:
        for s_,pa,c in bl:
            if pa!='puño': continue
            F=full[s_];env=smoothw(f,c-15,c-4)*(1-smoothw(f,c+5,c+24));ih=I[F+'Hand'];kn=np.einsum('nij,j->ni',G[:,ih]@RR[ih].T,(RH[I[F+'IndexProximal']]+RH[I[F+'MiddleProximal']])/2-RH[ih]);hx=(G[:,ih]@IL[I[F+'MiddleProximal']])[:,:,0];rv=Ro.from_matrix(eqrot(hx,np.radians(np.full(n,WEXT)))@arc(kn,G[:,I[F+'LowerArm'],:,1])).as_rotvec();print('  muñeca fuera de linea',round(float(np.degrees(np.linalg.norm(rv[c]))),1),'grados');R_=Ro.from_rotvec(rv*env[:,None]*.95).as_matrix()
            for i in SUB[F+'Hand']: G[:,i]=R_@G[:,i]
    fg=fingers(n,fk);G=helpersf(G,fg)
    G,_=PC.unclip(G,FK(G,P,P*0),rounds=rounds,lock=1,verb=True)
    if marks is None:
        marks={}
        for s in'LR': marks[s]=[(0,n,GM[s],GY[s])] if s not in (lift or {}) else [(0,lift[s][0],GM[s],GY[s]),(lift[s][1],n,GM[s],GY[s])]
    for s_,(a_,b__,d_,c_,e_) in (step or {}).items(): marks[s_]=[(0,a_,GM[s_],GY[s_]),(b__,c_,GM[s_]+[d_[0],-d_[1]],GY[s_]),(e_,n,GM[s_],GY[s_])]
    b_=balls(G,P)
    for s in lift or {}: z=b_[s][:,2]-np.minimum(b_['L'][:,2],b_['R'][:,2]);u=np.where(z>.03)[0];print('  pie en el aire segun la toma',s,int(u[0]),int(u[-1]))
    DBG.update(G=G,P=P);reference(nm,t,m,keys,a0,yaw,q)
    G,tg,pw=feet(G,P,marks,rot,piv);G,P,_=floorfix(G,P,tg,pw);G=helpersf(G,fg);H=FK(G,P,P*0)
    if cross: G,H=PC.apart(G,H,full[cross],rounds=18,gap=.012)
    G,_=PC.unclip(G,H,rounds=7,lock=1,verb=False);G=helpersf(G,fg);G,P=pin(G,P,ga,gb,k0,k1)
    r=np.zeros((n,3)) if root is None else root(P,n);H=FK(G,P,r);hc=[(h[0],h[1],contact(H,h,ctk) if ct is None else ct) for h in bl];x=dict(hits=json.dumps(hc),ext=json.dumps([h[2] for h in bl]))
    H=save(OUT+nm+'.npz',G,P,r,**x)
    o=measure(nm,G,H,r,hc);o['rodilla_min']={s:round(float(kneeflex(G,F).min()),1) for s,F in full.items()};o['baja_pelvis']=round(float(P[:,2].min()),3);print(nm,json.dumps(o,ensure_ascii=False));DBG.update(G1=G,H1=H)
    if face_hit: z=dict(np.load(OUT+nm+'.npz'));z['recibe']=face_hit;np.savez(OUT+nm+'.npz',**z)
    if impact and hc:
        import p2_impacto as IM;IM.make(nm)
def hpath(H,s,part):
    F=full[s];return (H[:,I[F+'IndexProximal']]+H[:,I[F+'MiddleProximal']])/2 if part=='puño' else H[:,I[F+'LowerLeg']] if part=='rodilla' else H[:,I[F+'Toes']]
def contact(H,h,k):
    """a body is hit before the limb is at full stretch: last frame, before the end of the blow, that still goes at k of its top speed"""
    p=hpath(H,h[0],h[1]);v=np.linalg.norm(np.gradient(p,axis=0),axis=1);e=h[2];a=max(0,e-10);q=a+int(v[a:e+2].argmax());c=q
    while c<e and v[c+1]>=k*v[q]: c+=1
    return int(min(c,e))
def H_(n,v,a,b): return [(0,0),(a,v),(b,v),(n,v*.6)]
def Punch_Jab(): move('Punch_Jab',('14_03',4300,4460),[(0,4326),(10,4332),(20,4346),(29,4357),(66,4393)],[('L','puño',20)],wa=(0,11),wb=(26,60),face=4330,dz=.05,ps=.75,hold=dict(R=H_(66,.85,10,42),L=[(0,1),(5,.85),(14,0),(66,0)]),zt={0:(1.39,14,18)},swiv={0:(28,12,18)},piv=dict(R=(.45,16),L=(.25,7)),step=dict(L=(3,17,(.0,.075),34,52)),drive=[(0,0),(8,3),(20,-5),(34,-2),(56,0),(66,0)])
def Punch_Cross(): move('Punch_Cross',('14_03',4300,4460),[(0,4349),(9,4357),(22,4371),(64,4416),(90,4442)],[('R','puño',22)],wa=(0,14),wb=(42,86),face=4330,dz=.045,ps=.95,hold=dict(L=H_(90,.7,12,60),R=[(0,1),(6,.8),(16,0),(90,0)]),zt={0:(1.39,14,22)},elb={0:(160,12,16)},swiv={0:(32,12,20)},piv=dict(R=(.8,32),L=(.25,8)),step=dict(L=(4,19,(.01,.09),48,68)),drive=[(0,0),(9,-4),(22,9),(38,5),(70,0),(90,0)])
def Punch_Combo(): move('Punch_Combo',('14_01',5270,5420),[(0,5292),(20,5313),(42,5336),(65,5360),(114,5408)],[('R','puño',20),('L','puño',42),('R','puño',66)],wa=(0,11),wb=(80,110),face=5290,dz=.045,ps=.95,zt={0:(1.37,13,12),1:(1.37,12,12),2:(1.39,12,20)},elb={0:(150,13,10)},swiv={0:(26,12,12),1:(26,12,12),2:(28,12,18)},hold=dict(R=[(0,1),(5,.8),(13,0),(114,0)],L=[(0,1),(8,.7),(24,.5),(34,0),(114,0)]),piv=dict(R=(.75,28),L=(.25,8)),step=dict(L=(3,17,(.0,.09),80,100)),drive=[(0,0),(7,-5),(20,9),(40,-7),(66,9),(84,3),(104,0),(114,0)])
def Punch_Hook(): move('Punch_Hook',('14_01',2850,2990),[(0,2884),(9,2893),(26,2911),(75,2962),(94,2982)],[('L','puño',26)],cross='L',wa=(0,15),wb=(42,88),face=2912,dz=.02,ps=.95,hold=dict(R=H_(94,.92,10,62)),zt={0:(1.41,13,18)},elb={0:(100,26,20)},swiv={0:(48,18,20)},piv=dict(L=(.75,32),R=(.35,14)),drive=[(0,0),(13,11),(26,-13),(40,-9),(74,0),(94,0)],aim=3.)
def Punch_Uppercut(): move('Punch_Uppercut',('14_03',2970,3110),[(0,2994),(15,3010),(37,3031),(44,3038),(84,3080),(102,3100)],[('R','puño',39)],cross='R',wa=(0,17),wb=(50,96),face=2990,dz=.02,ps=.95,hold=dict(L=H_(102,.85,12,78)),zt={0:(1.30,12,18)},piv=dict(R=(.75,34),L=(.25,10)),step=dict(L=(8,26,(.0,.05),60,80)),drive=[(0,0),(21,-9),(39,11),(54,8),(84,0),(102,0)])
GA=lambda n,v: dict(L=[(0,0),(12,v),(n-20,v),(n,0)],R=[(0,0),(12,v*.8),(n-20,v*.8),(n,0)])
def Kick_Front(): move('Kick_Front',('86_06',3420,3640),[(0,3452),(22,3480),(43,3507),(54,3520),(94,3566),(114,3588)],[('R','pie',43)],wa=(0,14),wb=(78,110),sup='L',lift=dict(R=(10,91)),face=3580,at=(.04,-.05),hold=GA(114,.35),rot=dict(L=[(0,0),(14,2),(43,16),(60,16),(94,0),(114,0)]),drive=[(0,0),(24,0),(43,7),(60,4),(90,0),(114,0)])
def Kick_Round(): move('Kick_Round',('86_08',3960,4200),[(0,4005),(24,4034),(44,4061),(54,4073),(102,4128),(124,4150)],[('R','pie',44)],wa=(0,18),wb=(84,120),sup='L',lift=dict(R=(6,100)),face=3980,hold=dict(L=[(0,0),(12,.3),(104,.3),(124,0)]),rot=dict(L=[(0,0),(14,6),(38,42),(60,42),(98,0),(124,0)]),drive=[(0,0),(24,-3),(44,8),(62,5),(96,0),(124,0)])
def Kick_Low(): move('Kick_Low',('143_24',540,730),[(0,580),(20,602),(38,622),(46,631),(84,670),(104,690)],[('R','pie',38)],wa=(0,14),wb=(60,100),sup='L',lift=dict(R=(9,74)),face=560,at=(.04,.055),hold=GA(104,.6),zt={0:(.52,24,26)},ct=26,rot=dict(L=[(0,0),(12,2),(38,16),(50,16),(80,0),(104,0)]))
def Knee_Strike(): move('Knee_Strike',('86_06',6180,6380),[(0,6200),(12,6222),(23,6243),(34,6262),(46,6290),(84,6336),(100,6352)],[('R','rodilla',34)],wa=(0,13),wb=(66,96),sup='L',lift=dict(R=(11,86)),face=6190,at=(.04,-.01),fk=[(0,G0),(9,.25),(18,.95),(50,.95),(78,G0),(100,G0)],rot=dict(L=[(0,0),(12,2),(34,14),(48,14),(82,0),(100,0)]),ov=[('all','x',[(0,0),(18,0),(34,0),(100,0)]),('torso','x',[(0,0),(12,-3),(24,-5),(34,7),(46,4),(70,0),(100,0)])],guide=lambda f,P:P+np.outer(smoothw(f,16,33)*(1-smoothw(f,40,72)),[0,-.05,.012]))

def rootto(end,a,b):
    """the Root goes from its place to `end`, following the body between frames a and b"""
    def r(P,n): w=smooth5((np.arange(n)-a)/(b-a))[:,None];return np.r_[end,0.]*w
    return r
def Fight_Enter():
    e=-GO;move('Fight_Enter',('56_06',300,500),[(0,352),(26,384),(46,410),(84,417)],[('L','guardia',0)],A='i',wa=(0,14),wb=(34,78),face=330,yaw=0.,hz=12,shiftB=e,fk=[(0,0),(10,0),(28,.95),(84,G0)],root=rootto(e,8,56),o1=0,
        marks=dict(L=[(0,12,IB['L'],IY['L']),(38,84,GR['L'],GY['L'])],R=[(0,84,IB['R'],IY['R'])]),rot=dict(R=[(0,0),(16,0),(44,np.degrees(GY['R']-IY['R'])),(84,np.degrees(GY['R']-IY['R']))]),guide=lambda f,P:P+np.outer(smooth5((f-8)/40),[GPEL[0]-OFFI[0],GPEL[1]-OFFI[1],0])-(P*[1,1,0]-P[0]*[1,1,0])+(OFFI-P[0]*[1,1,0]),gz=(0,-4))
def Fight_Exit():
    e=GM['L']-IB['L'];k=np.degrees(IY['L']-GY['L']);move('Fight_Exit',('56_04',3100,3300),[(0,3172),(30,3204),(58,3236),(76,3250),(104,3262)],[('L','guardia',0)],B='i',wa=(0,20),wb=(44,98),face=3160,yaw=0.,hz=12,shiftB=e,fk=[(0,G0),(16,G0*.9),(46,0),(104,0)],root=rootto(e,16,72),
        marks=dict(R=[(0,24,GM['R'],GY['R']),(62,104,IB['R']+e,IY['R'])],L=[(0,104,GM['L'],GY['L'])]),rot=dict(L=[(0,0),(30,0),(66,k),(104,k)]),guide=lambda f,P:P*[0,0,1]+OFFI+np.outer(smooth5((f-14)/56),[e[0],e[1],0]),gz=(0,0))
def Punch_Desperate():
    st=np.array([.02,-.46]);e=st+0;n=124
    move('Punch_Desperate',('76_02',1000,1164),[(0,1052),(34,1097),(44,1108),(70,1134),(100,1156),(n,1163)],[('L','puño',37)],A='i',B='i',wa=(0,12),wb=(58,116),face=1040,hz=14,shiftB=e,fk=[(0,0),(10,.5),(24,.95),(33,1.03),(46,1.04),(70,.6),(104,0),(n,0)],root=rootto(e,8,84),sup='R',
        marks=dict(L=[(0,9,IB['L'],IY['L']),(33,n,IB['L']+e,IY['L'])],R=[(0,58,IB['R'],IY['R']),(92,n,IB['R']+e,IY['R'])]),rot=dict(R=[(0,0),(14,0),(34,-24),(58,-30),(92,0),(n,0)]),zt={0:(1.30,20,26)},zmix=(.5,.5),gz=(0,-4),
        ov=[('torso','x',[(0,0),(10,-2),(24,4),(38,13),(52,10),(84,0),(n,0)]),('head','x',[(0,0),(24,-2),(38,-7),(52,-5),(84,0),(n,0)])],drive=[(0,0),(16,7),(37,-9),(54,-5),(90,0),(n,0)])
def Kick_Shove():
    n=128;move('Kick_Shove',('143_24',200,420),[(0,250),(12,261),(24,277),(40,297),(51,309),(88,345),(n,386)],[('L','pie',40)],A='i',B='i',wa=(0,14),wb=(70,122),face=210,at=(-.05,-.02),hz=14,sup='R',lift=None,fk=[(0,0),(14,.8),(70,.8),(112,0),(n,0)],
        marks=dict(L=[(0,12,IB['L'],IY['L']),(88,n,IB['L'],IY['L'])],R=[(0,n,IB['R'],IY['R'])]),rot=dict(R=[(0,0),(10,-6),(34,-44),(58,-44),(92,0),(n,0)]),gz=(0,-4))

# ---- steps with the guard up: the body is the captured one (weight, sway, timing); the distance and the footprints are set here
def along(e,a,b,k=.7):
    """the pelvis travels e between frames a and b, with the progress of the capture; the sway across stays"""
    def g(f,P):
        q=(P-P[0])*[1,1,0];d=q[min(b,len(P)-1)]-q[a];s=np.maximum.accumulate(np.clip(((q-q[a])@d)/(d@d),0,1));s=gf(s,3,mode='nearest');w=smoothw(f,a,b);u=s*(1-smoothw(f,b-12,b))+w*smoothw(f,b-12,b);u=.5*u+.5*w;r=(q-q[a])-np.outer(s,d);r=r-np.outer(np.linspace(0,1,len(P)),r[-1]-r[0])-r[0]
        return OFFI*[1,1,0]+np.outer(u,np.r_[e,0.])+k*r+P*[0,0,1]
    return g
def paso(nm,src,keys,e,first,t1,t2,mirror=False,face=None,dz=.03,ov=(),hz=12,**kw):
    n=keys[-1][0];e=np.array(e);o='R' if first=='L' else 'L'
    marks={first:[(0,t1[0],GM[first],GY[first]),(t1[1],n,GM[first]+e,GY[first])],o:[(0,t2[0],GM[o],GY[o]),(t2[1],n,GM[o]+e,GY[o])]}
    move(nm,src,keys,[('L','guardia',0)],shiftB=e,wa=(0,12),wb=(n-20,n-3),face=face,yaw=0.,hz=hz,mirror=mirror,dz=dz,marks=marks,root=rootto(e,2,n-6),guide=along(e,2,n-4),o1=0,ov=ov,impact=False,hold=dict(L=[(0,1),(10,.78),(n-14,.78),(n,1)],R=[(0,1),(10,.78),(n-14,.78),(n,1)]),fk=[(0,G0),(n//2,G0+.12),(n,G0)],gz=(0,-6),k0=6,k1=10,**kw)
def Fight_Step_Fwd(): paso('Fight_Step_Fwd',('14_02',4560,4700),[(0,4608),(30,4638),(46,4650),(54,4652)],(0.,-.36),'L',(3,20),(19,38),mirror=True,face=4620)
def Fight_Step_Back(): paso('Fight_Step_Back',('14_01',4640,4800),[(0,4692),(26,4726),(48,4762),(56,4772)],(0.,.33),'R',(3,20),(20,39),face=4720)
def Fight_Step_Left(): paso('Fight_Step_Left',('14_03',720,880),[(0,757),(28,786),(48,808),(56,813)],(.32,-.02),'L',(3,20),(20,39),mirror=True,face=785)
def Fight_Step_Right(): paso('Fight_Step_Right',('14_03',5390,5510),[(0,5419),(28,5450),(48,5476),(56,5488)],(-.32,.02),'R',(3,20),(20,39),face=5450)
def Fight_Block():
    """14_03 from 2634: both forearms shut in front of the face, knees bent; at frame 26 the blow falls on them (by hand)"""
    c=26;n=92;h=lambda a,p=4,e=20,z=0:[(0,0),(c,0),(c+p,a),(c+e,-a*.18),(c+e+14,0),(n,0)]
    move('Fight_Block',('14_03',2590,2760),[(0,2634),(10,2646),(20,2662),(30,2672),(52,2688),(78,2712),(n,2722)],[('L','guardia',0)],wa=(0,12),wb=(54,88),face=2640,yaw=0.,dz=.0,ps=.6,
        ov=[('torso','x',h(7)),('head','x',h(-5,7,24)),('armL','x',h(-9,3,16)),('armR','x',h(-6,4,18)),('torso','z',h(-4,5,22)),('all','x',h(2.5,5,22))],guide=lambda f,P:P+np.outer(smoothw(f,c,c+6)*(1-smoothw(f,c+10,c+40)),[0.,.045,-.012]),
        fk=[(0,G0),(16,1.02),(44,1.02),(70,G0*.92),(n,G0)],gz=(0,-16),gw=[(0,0),(14,1),(60,1),(86,0),(n,0)],impact=False,piv=dict(R=(.5,14),L=(.3,8)),face_hit=c)
def Fight_Dodge_Back():
    """13_18 from 742: the head goes away from the blow, the knees give, the hands cover"""
    n=96;move('Fight_Dodge_Back',('13_18',700,880),[(0,744),(12,758),(28,779),(36,787),(54,806),(78,832),(n,845)],[('L','guardia',0)],wa=(0,12),wb=(58,92),face=750,yaw=0.,dz=.0,ps=.9,ov=[('head','x',[(0,0),(28,-9),(46,-7),(76,0),(n,0)])],
        fk=[(0,G0),(18,.5),(30,.28),(48,.45),(72,G0),(n,G0)],gz=(0,-10),gw=[(0,0),(14,1),(60,1),(86,0),(n,0)],impact=False,cross='L',piv=dict(R=(.5,16),L=(.4,12)))
