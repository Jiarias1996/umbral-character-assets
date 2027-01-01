"""builds the clips of hits, falls, lying and getting up. gp_build.py clip [clip...]     output GP/cmp"""
from gp_solve import *
from gp_clip import unclip,hinge
OUT=W+'GP/cmp/';HP=lambda G,P:P
REG={}                                    # key overlays: how much every bone follows
for b in N: REG[b]=dict(shL=0.,shR=0.,ftL=0.,ftR=0.,torso=0.,head=0.,armL=0.,armR=0.,foreL=0.,foreR=0.,all=1.,thL=0.,thR=0.)
for b,w in(('Spine',.3),('Chest',.65)): REG[b]['torso']=w
for i,b in enumerate(N):
    a=i;ch=[]
    while a>=0: ch.append(N[a]);a=par[a]
    if 'UpperChest' in ch: REG[b]['torso']=1.
    if 'Neck' in ch: REG[b]['head']=.5 if b=='Neck' else 1.
    for s,F in full.items():
        if F+'UpperArm' in ch: REG[b]['arm'+s]=1.
        if F+'LowerArm' in ch: REG[b]['fore'+s]=1.
        if F+'UpperLeg' in ch: REG[b]['th'+s]=1.
        if F+'LowerLeg' in ch: REG[b]['sh'+s]=1.
        if F+'Foot' in ch: REG[b]['ft'+s]=1.
def curve(keys,n):
    t,v=zip(*keys);return PchipInterpolator(t,v,extrapolate=False)(np.clip(np.arange(n),t[0],t[-1]))
def overlay(G,ov):
    """hand keys: extra rotation (degrees) about the character's axes: x + = lean back, y + = lean to its left... see the tables"""
    n=len(G)
    for reg,ax,keys in ov:
        a=curve(keys,n)
        for i,b in enumerate(N):
            w=REG[b][reg]
            if w: G[:,i]=eu(ax,a*w)@G[:,i]
    return G
def sample(A,x):
    i=np.clip(np.floor(x).astype(int),0,len(A)-2);w=x-i
    return sl(A[i],A[i+1],w.reshape(-1,1) if A.ndim==4 else w) if A.ndim>=3 else A[i]*(1-w)[:,None]+A[i+1]*w[:,None]
def warp(t,keys):
    """capture t played with the time map keys [(clip frame, capture frame)]"""
    n=keys[-1][0]+1;x=curve(keys,n);rate=np.gradient(x);J={k:sample(v,x) for k,v in t['J'].items()};return dict(G=sample(t['G'],x),P=sample(t['P'],x),J=J,rate=rate,n=n)
def mixpose(G,P,Gt,Pt,w):   # towards a fixed pose (61,3,3), local rotations
    L=LOC(G);Lt=LOC(Gt[None])[0];w=w[:,None];return GLO(sl(L,np.broadcast_to(Lt,L.shape).copy(),w)),P*(1-w)+Pt*w
IDLE=(IG[0],IH[0,1]);OFFI=IH[0,1]*[1,1,0]
def rootpath(P,o0,o1,sig=15):
    """horizontal path of the Root: the pelvis without its sway, exact at both ends"""
    n=len(P);q=(P*[1,1,0]);e0,e1=q[0]-o0,q[-1]-o1;r=gf(q,sig,axis=0,mode='nearest');t=np.linspace(0,1,n)[:,None];w=smooth5(t);r=r+(e0-r[0])*(1-w)+(e1-r[-1])*w;return r-e0
def finish(nm,G,H,pinA=None,pinB=None,root=None,k=14,**x):
    """exact first / last pose (fingers and helper bones included), then save with the Root path"""
    L=LOC(G);n=len(G);P=H[:,1].copy()
    for pin,w in((pinA,smooth5(1-np.arange(n)/k)),(pinB,smooth5(1-(n-1-np.arange(n))/k))):
        if pin is None: continue
        Gt,Pt=pin;f=0 if w[0]==1 else n-1;Lt=LOC(Gt[None])[0];d=Ro.from_matrix(tr(L[f])@Lt).as_rotvec();L=L@Ro.from_rotvec((w[:,None,None]*d[None]).reshape(-1,3)).as_matrix().reshape(L.shape);P+=w[:,None]*(Pt-P[f])
    G=GLO(L);o=P[0]*[1,1,0];H=save(OUT+nm+'.npz',G,P,root,**x);return G,H
FLAT=np.tile(IL,(1,1,1)).copy()
for i in FING:
    b=N[i];rr=RR[par[i]].T@RR[i];FLAT[i]=rr@eu('x',-6. if 'Thumb' not in b else 0.)        # open hand, palm on the floor
def fingers(c,base=None):
    """relaxed hand that opens where the palm bears weight"""
    n=len(c);f=np.tile((IL if base is None else base)[None],(n,1,1,1))
    for s,F in full.items():
        w=gf(c[:,K[F+'Hand']],4);q=[i for i in FING if N[i].startswith(F)];f[:,q]=sl(f[:,q],np.broadcast_to(FLAT[q],f[:,q].shape).copy(),w[:,None])
    return f
FEET=[K[F+b] for F in('Left','Right') for b in('Foot','Toes')]
def cts(m,a,b,extra=None,feet_gate=True):
    """contacts of a warped capture, with the feet of the Idle planted during the blends (a: weight of Idle at the start, b: at the end)"""
    c=contacts(m['J'],extra);q=speeds(m['J'],None);cs=c*q
    c[:,FEET]*=q[:,FEET] if feet_gate else 1
    w=np.maximum(a,b)[:,None];e=np.zeros((1,ND));e[0,FEET]=1;return c*(1-w)+e*w,cs*(1-w)+e*w
ST=W+'GP/src/'
def pose_save(nm,G,P): np.savez(ST+nm+'.npz',G=G,P=P)
def pose_load(nm): d=np.load(ST+nm+'.npz');return d['G'],d['P']
def env(n,a,b,up=1,rev=False):
    w=smooth5((np.arange(n)-a)/max(b-a,1));return w
def post_arms(G,H,c,fg,cs,p0,p1):
    """last pass: arms out of the body again after the floor solver, and the floor once more"""
    G0=G.copy();G,H=unclip(G.copy(),H,rounds=3,lock=p1>0)
    return solve(G,H[:,1],c,it=4,fing=fg,cs=cs,pin0=p0,pin1=p1) if np.abs(G-G0).max()>1e-3 else (G,H)
def knockdown(nm='Knockdown_Back',mirror=False,keys=((0,20),(12,36),(56,80),(96,120),(150,180),(178,196),(196,198)),push=1.5,t0=4,t1=54,t2=92,pre=None,jolt=1.,turn=28,plant=16):
    """90_18 (rug pulled from under the feet): the fall of the body is the captured one; the whole scene is moved backwards so that it reads as a blow:
    the heels stay near their place and the body is thrown over them"""
    t=take('90_18',40,380,(5,60),face=20,mirror=mirror,hz=14);m=warp(t,list(keys));n=m['n'];G,P=m['G'],m['P'].copy();f=np.arange(n)
    v=push*smooth5(f/t0)*(1-smooth5((f-t1)/(t2-t1)));sh=np.cumsum(v)/120;P[:,1]+=sh
    for k in m['J']: m['J'][k][:,1]+=sh
    s=-1 if mirror else 1
    G=overlay(G,[('torso','x',[(0,0),(5,-13*jolt),(14,-9*jolt),(34,0),(n,0)]),('head','x',[(0,0),(4,13*jolt),(13,-16*jolt),(30,8),(52,24),(60,6),(70,0),(n,0)]),('head','z',[(0,0),(40,0),(80,turn*s),(n,turn*s)]),
        ('armL','x',[(0,0),(10,-24*jolt),(26,-16*jolt),(46,0),(n,0)]),('armL','y',[(0,0),(14,10*s),(40,0),(n,0)]),('armR','x',[(0,0),(6,-9*jolt),(20,-20*jolt),(44,0),(n,0)]),('foreL','x',[(0,0),(15,-12*jolt),(40,0),(n,0)]),('foreR','x',[(0,0),(8,6*jolt),(22,-10*jolt),(44,0),(n,0)]),
        ('foreL' if mirror else 'foreR','y',[(0,0),(96,0),(126,-62*s),(146,-70*s),(n,-70*s)])])
    G=helpers(G)
    if pre is None:
        w=1-smooth5(f/12);off=IDLE[1]+[0,0,0];P[:,:2]+=off[:2]-P[0,:2];G,P=mixpose(G,P,*IDLE,w)
        c,cs=cts(m,1-smooth5((f-plant)/8),0*f)
    else: raise NotImplementedError
    lay=smooth5((f-60)/14);g=smooth5((f-t2)/10);cs=cs*(g[:,None]);e=1-smooth5((f-plant+4)/8);cs[:,FEET]=np.maximum(cs[:,FEET],e[:,None]);c[:,FEET]=np.maximum(c[:,FEET]*lay[:,None],(1-smooth5((f-plant)/8))[:,None])
    hold=smooth5((f-150)/20)[:,None]
    for b in('Hips','Chest','UpperChest','Head'): c[:,K[b]]=np.maximum(c[:,K[b]],smooth5((f-(64 if b!='Head' else 78))/10)*.9)
    for F in full.values(): c[:,K[F+'Foot']]=np.maximum(c[:,K[F+'Foot']],smooth5((f-92)/14));
    for F in full.values():
        w=smooth5((f-112)/24)
        for b in('Hand','LowerArm'): c[:,K[F+b]]=np.maximum(c[:,K[F+b]],w*.9)
    fg=fingers(c*0);G=hinge(G);P=startlift(G,P);G,_=unclip(G,FK(G,P,P*0),lock=0);G,H=full_solve(G,P,c,fing=fg,pin0=1,pin1=0,cs=cs);G,H=post_arms(G,H,c,fg,cs,1,0);report(nm,G,H,c,cs);return G,H,c,cs
def Knockdown_Back():
    G,H,c,cs=knockdown();o=H[-1,1]*[1,1,0];root=rootpath(H[:,1],OFFI,OFFI);finish('Knockdown_Back',G,H,IDLE,None,root);pose_save('DB',G[-1],H[-1,1]-H[-1,1]*[1,1,0]+OFFI)

def startlift(G,P,k=56):
    """the knees give way faster than the pelvis drops: no foot is pushed into the floor in the first frames after Idle"""
    z=skin(G[:k],FK(G[:k],P[:k],np.zeros((k,3))),PV)[...,2].min(1);l=np.maximum(-z,0);l[1:]=gf(l,1.)[1:];l*=1-smooth5((np.arange(k)-22)/32);P=P.copy();P[:k,2]+=l;return P
def clipit(nm,src,keys,wa,wb,stand,face,A=None,B=None,o1=None,ov=(),extra=None,mirror=False,hz=10,shift=None,csf=None,cf=None,align='feet',tk={},rootsig=15,amp=0.,m=None,post=None,hg=False,**kw):
    """generic clip: capture src=(take,a,b) with the time map keys, blended from pose A during wa=(f0,f1) and to pose B during wb. o1: where B stands (default: over the feet of the capture)"""
    m=m or warp(take(src[0],src[1],src[2],stand,face=face,mirror=mirror,hz=hz,**tk),list(keys));n=m['n'];f=np.arange(n);G,P,J=m['G'],m['P'].copy(),m['J']
    ga,pa=A or IDLE;gb,pb=B or(None,None)
    w=1-smooth5((f-wa[0])/(wa[1]-wa[0]))
    def feet(Gp,Pp): h=FK(Gp[None],Pp[None],np.zeros((1,3)))[0];return (h[I['LeftFoot']]+h[I['RightFoot']])/2*[1,1,0]
    H0=FK(G[:1],P[:1],np.zeros((1,3)))[0];d=(feet(ga,pa)-(H0[I['LeftFoot']]+H0[I['RightFoot']])/2*[1,1,0]) if align=='feet' else (pa-P[0])*[1,1,0]
    P+=d
    for k in J: J[k]=J[k]+d
    if shift is not None: sh=shift(f);P+=sh;J.update({k:v+sh for k,v in J.items()})
    G=helpers(overlay(G,ov));G=hinge(G) if hg else G;G,P=mixpose(G,P,ga,pa,w);v=0*f
    if post: G,P=post(f,G,P)
    if gb is not None:
        v=smooth5((f-wb[0])/(wb[1]-wb[0]))
        if o1 is None: Hn=(J['Lft'][-1]+J['Rft'][-1])/2*[1,1,0];o1=Hn-feet(gb,pb)
        elif isinstance(o1,tuple): s_,k_=o1;o1=(J[s_+'ft'][k_]-FK(gb[None],pb[None],np.zeros((1,3)))[0][I[full[s_]+'Foot']])*[1,1,0]   # stands on the foot that caught the body
        v=np.maximum(v,amp*smooth5(f/8))
        pb=pb+o1;G,P=mixpose(G,P,gb,pb,v)
    lay_a=A is not None;c,cs=cts(m,w if not lay_a else 0*w,0*v if gb is None else smooth5((f-wb[0])/(wb[1]-wb[0])),extra)
    if lay_a: c0=np.minimum(1,pose_contacts(ga,pa))[None];c=c*(1-w)[:,None]+c0*w[:,None];cs=cs*(1-w)[:,None]+c0*w[:,None]
    if cf: cf(f,c,cs)
    if A is None: P=startlift(G,P)
    G,_=unclip(G,FK(G,P,P*0),lock=gb is not None)
    fg=fingers(c);q=[i for i in FING];fa=LOC(ga[None])[0];fb=None if gb is None else LOC(gb[None])[0]
    fg[:,q]=sl(fg[:,q],np.broadcast_to(fa[q],fg[:,q].shape).copy(),w[:,None])
    if fb is not None: fg[:,q]=sl(fg[:,q],np.broadcast_to(fb[q],fg[:,q].shape).copy(),v[:,None])
    G,H=full_solve(G,P,c,fing=fg,pin0=1 if A is None else 2,pin1=2 if gb is not None else 0,cs=cs,**kw);G,H=post_arms(G,H,c,fg,cs,1 if A is None else 2,2 if gb is not None else 0);report(nm,G,H,c,cs)
    return dict(G=G,H=H,c=c,cs=cs,A=(ga,pa),B=(gb,pb) if gb is not None else None,o1=o1,f=f,J=J)
def pose_contacts(G,P):
    """parts of a lying pose that rest on the floor"""
    H=FK(G[None],P[None],np.zeros((1,3)));z=skin(G[None],H,PV)[0][:,2];return np.array([smooth5((.02-z[PL==j].min())/.014) for j in range(ND)])
def out(nm,r,oA=None,oB=None,sig=15):
    """Root: starts under the pelvis of pose A and ends under pose B"""
    H=r['H'];oA=OFFI if oA is None else oA;oB=(H[-1,1]*[1,1,0] if r['B'] is None else 0) if oB is None else oB
    root=rootpath(H[:,1],oA,oB,sig);finish(nm,r['G'],H,r['A'],r['B'],root);return root
def Down_Front_pose():
    t=take('140_01',40,110,(640,780),face=640);n=61;G=np.repeat(t['G'][30:31],n,0);P=np.repeat(t['P'][30:31],n,0);J={k:np.repeat(v[30:31],n,0) for k,v in t['J'].items()}
    P=P-P[0]*[1,1,0]+OFFI;c=contacts(J);G=helpers(overlay(G,[('shR','x',[(0,-12),(n,-12)]),('ftR','x',[(0,62),(n,62)]),('ftR','y',[(0,-14),(n,-14)]),('ftL','x',[(0,10),(n,10)])]))    # hand: the right foot was resting on its toes, now the leg is limp
    for b in('Hips','UpperChest','Chest','Head','LeftHand','RightHand','LeftLowerArm','RightLowerArm','LeftUpperLeg','RightUpperLeg','LeftLowerLeg','RightLowerLeg','LeftToes','RightToes'): c[:,K[b]]=1
    G,H=full_solve(G,P,c,fing=fingers(c*.6),pin0=0,pin1=0,rounds=(16,8,8));report('DF',G,H,c);pose_save('DF',G[30],H[30,1]);save(ST+'DF_ver.npz',G,H[:,1])
DBP=lambda:pose_load('DB');DFP=lambda:pose_load('DF')
def GetUp_Back():
    A=DBP()
    def cf(f,c,cs): w=(1-smooth5((f-62)/12))[:,None];cs[:,FEET]*=1-w;cs[:,[K['LeftHand'],K['RightHand'],K['LeftLowerArm'],K['RightLowerArm']]]*=1-w
    r=clipit('GetUp_Back',('140_08',2,720),((0,118),(70,205),(190,360),(330,545),(396,622),(440,655)),(0,78),(366,438),(660,800),660,A=A,B=IDLE,align='hips',cf=cf,ov=[('armR','y',[(0,0),(54,0),(78,16),(100,16),(130,0),(440,0)])]);out('GetUp_Back',r,A[1]*[1,1,0],IDLE[1]*[1,1,0])
def GetUp_Front():
    A=DFP()
    r=clipit('GetUp_Front',('140_01',2,700),((0,112),(90,215),(170,310),(330,505),(390,580),(440,625)),(0,60),(350,438),(640,780),640,A=A,B=IDLE,align='hips');out('GetUp_Front',r,A[1]*[1,1,0],IDLE[1]*[1,1,0])

def jolt(k=1.,tx=0.,ty=0.,n=300,arms=1.,head=1.):
    """hand keys of the blow: the trunk goes first, the head stays behind and then whips, the arms arrive last. tx + = pushed forward, ty + = pushed to its left"""
    o=[]
    for ax,a in(('x',tx),('y',ty)):
        if a: o+=[('torso',ax,[(0,0),(6,a*k),(12,a*k*.8),(26,a*k*.1),(40,0),(n,0)]),('head',ax,[(0,0),(5,-a*k*.7*head),(13,a*k*.55*head),(23,a*k*.3*head),(40,-a*k*.08*head),(58,0),(n,0)])]
    if tx: o+=[('armL','x',[(0,0),(8,tx*k*1.5*arms),(20,tx*k*.9*arms),(44,0),(n,0)]),('armR','x',[(0,0),(6,tx*k*.9*arms),(17,tx*k*1.2*arms),(40,0),(n,0)]),('foreL','x',[(0,0),(6,0),(14,tx*k*1.1*arms),(40,0),(n,0)]),('foreR','x',[(0,0),(5,0),(12,tx*k*.8*arms),(40,0),(n,0)])]
    return o
def Hit_Front():
    r=clipit('Hit_Front',('76_11',2,500),((0,58),(9,80),(34,112),(54,136),(88,182),(112,206),(126,216)),(0,10),(44,112),(440,495),30,B=IDLE,o1=('L',60),ov=jolt(1,tx=-13),amp=.1);out('Hit_Front',r,None,IDLE[1]*[1,1,0])
def Hit_Back():
    r=clipit('Hit_Back',('19_05',1,430),((0,168),(9,186),(34,212),(50,228),(84,262),(112,288),(124,296)),(0,7),(46,110),(20,120),60,B=IDLE,o1=('R',50),ov=jolt(.8,tx=12)+[('thL','y',[(0,0),(8,0),(25,-3.5),(44,0),(300,0)]),('thR','y',[(0,0),(8,0),(25,3.5),(44,0),(300,0)])],amp=.1);out('Hit_Back',r,None,IDLE[1]*[1,1,0])
def Hit_Left(nm='Hit_Left',mirror=False,keys=((0,70),(9,90),(38,128),(58,154),(88,188),(116,216),(128,226)),k=.8):
    r=clipit(nm,('19_06',60,460),keys,(0,7),(54,116),(10,60),60,B=IDLE,o1=('L' if mirror else 'R',54),mirror=mirror,ov=jolt(k,ty=(9 if mirror else -9)),amp=.2);out(nm,r,None,IDLE[1]*[1,1,0])
def Hit_Right(): Hit_Left('Hit_Right',True,((0,70),(8,89),(34,126),(54,152),(82,186),(110,215),(122,225)),.9)
def Stagger_Back():
    r=clipit('Stagger_Back',('76_11',2,500),((0,57),(8,78),(50,128),(104,194),(156,256),(200,306),(236,338),(246,345)),(0,10),(160,236),(440,495),30,B=IDLE,o1=('L',166),ov=jolt(1.35,tx=-16,ty=3)+[('torso','x',[(0,0),(60,0),(86,-5),(120,-3),(160,4),(200,0),(300,0)]),('armL','y',[(0,0),(18,16),(60,10),(100,18),(150,6),(190,0),(300,0)]),('armR','y',[(0,0),(22,-14),(56,-18),(96,-8),(150,-10),(190,0),(300,0)])]);out('Stagger_Back',r,None,IDLE[1]*[1,1,0])
def calm(m,sig):
    """a capture played several times faster also multiplies its small tremors: low-pass after the time map"""
    u,_,v=np.linalg.svd(gf(m['G'],sig,axis=0,mode='nearest'));G=u@v;return dict(m,G=G,P=gf(m['P'],sig,axis=0,mode='nearest'),J={k:gf(x,sig,axis=0,mode='nearest') for k,x in m['J'].items()})
def join(m1,m2,f0,L):
    """second capture after the first: crossfade of L frames from frame f0 of the first"""
    n=f0+m2['n'];x=np.arange(n);w=smooth5((x-f0)/L);i1=np.minimum(x,m1['n']-1);i2=np.clip(x-f0,0,None);d=(m1['P'][f0+L//2]-m2['P'][L//2])*[1,1,0];W_=w[:,None]
    G=sl(LOC(m1['G'][i1]),LOC(m2['G'][i2]),W_);return dict(G=GLO(G),P=m1['P'][i1]*(1-W_)+(m2['P'][i2]+d)*W_,J={k:m1['J'][k][i1]*(1-W_)+(m2['J'][k][i2]+d)*W_ for k in m1['J']},n=n)
def Death_Back():
    """thrown one step back (76_11), the knees give way and she sits and rolls onto her back: 140_08 (getting up) mirrored, backwards in time with the timing of a fall"""
    m1=warp(take('76_11',2,500,(440,495),face=30),[(0,57),(8,78),(46,126),(80,172),(100,196)]);f0=44
    m2=warp(take('140_08',2,720,(660,800),face=660,mirror=True,hz=5),[(0,628),(14,596),(30,556),(46,500),(60,410),(72,300),(90,214),(108,160),(128,128),(160,114),(196,104)])
    m2=calm(m2,3.);m=join(m1,m2,f0,26);n=m['n'];im=f0+62;tp=f0+112
    ov=jolt(1.3,tx=-15,ty=-3,n=n)+[('torso','x',[(0,0),(40,0),(f0+20,8),(f0+44,10),(im,-4),(im+14,0),(n,0)]),('head','x',[(0,0),(44,0),(f0+24,22),(f0+48,16),(im-2,28),(im+22,-14),(tp-10,-10),(tp+4,0),(n,0)]),('head','z',[(0,0),(im,0),(tp+16,-30),(n,-30)]),
        ('armR','x',[(0,0),(f0+8,0),(f0+34,10),(im,6),(im+26,0),(n,0)]),('armR','y',[(0,0),(f0+14,0),(f0+36,20),(im-4,24),(im+12,14),(im+32,0),(n,0)]),('armL','x',[(0,0),(f0+8,0),(f0+30,10),(im,0),(n,0)])]
    def cf(f,c,cs):
        late=smooth5((f-tp-4)/14)[:,None];oth=[j for j in range(ND) if j not in FEET];cs[:,oth]*=np.maximum(late,.0)
        for b in('Hips','Chest','UpperChest','Head'): c[:,K[b]]=np.maximum(c[:,K[b]],smooth5((f-(tp+4))/12)*.9)
        for F in full.values():
            for b in('Hand','LowerArm'): c[:,K[F+b]]=np.maximum(c[:,K[F+b]],smooth5((f-tp-14)/22)*.9)
        sl_=smooth5((f-tp+16)/6)*(1-smooth5((f-tp-26)/8))
        for b in('Foot','Toes','LowerLeg','UpperLeg'): cs[:,K['Right'+b]]*=1-sl_
        c[:,K['RightFoot']]=np.maximum(c[:,K['RightFoot']],smooth5((f-tp+16)/6));c[:,K['LeftFoot']]=np.maximum(c[:,K['LeftFoot']],smooth5((f-tp)/10))
    def post(f,G,P):     # the right knee, still up in the capture, has no strength left: the leg slides down until it lies
        L=LOC(G);Ld=LOC(DBP()[0][None])[0];w=smooth5((f-tp+14)/44)**1.3
        for b in('UpperLeg','LowerLeg','Foot','Toes'): i=I['Right'+b];L[:,i]=sl(L[:,i],np.broadcast_to(Ld[i],L[:,i].shape).copy(),w)
        return helpers(GLO(L)),P
    r=clipit('Death_Back',None,None,(0,10),None,None,None,m=m,ov=ov,cf=cf,post=post,hg=True);H=r['H'];root=out('Death_Back',r,None,OFFI);pose_save('DM',r['G'][-1],H[-1,1]-H[-1,1]*[1,1,0]+OFFI)
def Death_Front():
    B=DFP();n=220
    ov=jolt(.9,tx=14,n=n)+[('head','x',[(0,0),(30,0),(60,14),(100,10),(128,-6),(150,0),(n,0)]),('armL','x',[(0,0),(50,0),(74,14),(104,6),(124,0),(n,0)]),('armR','x',[(0,0),(50,0),(80,18),(108,8),(126,0),(n,0)])]
    t=take('140_01',2,700,(640,780),face=520,hz=5);m=warp(t,[(0,566),(14,536),(30,505),(54,468),(82,404),(110,322),(127,262),(141,205),(157,140),(184,112),(n,100)])
    H0=FK(m['G'][:1],m['P'][:1],np.zeros((1,3)))[0];HI=IH[0];d=((HI[I['LeftFoot']]+HI[I['RightFoot']])/2-(H0[I['LeftFoot']]+H0[I['RightFoot']])/2)*[1,1,0];e=(m['P'][-1]+d)*[1,1,0];h=np.arctan2(*(lambda u:(u[0],-u[1]))(-(m['J']['Lth'][-1]-m['J']['Rth'][-1])[[1,0]]*[1,-1])) 
    o1=e-B[1]*[1,1,0]
    def cf(f,c,cs): g=smooth5((f-142)/10)[:,None];oth=[j for j in range(ND) if j not in FEET and 'Hand' not in DRV[j]];cs[:,oth]*=g
    r=clipit('Death_Front',None,None,(0,17),(126,172),None,None,m=m,B=B,o1=o1,ov=ov,cf=cf);out('Death_Front',r,None,OFFI)
def down_idle(nm,A,src,stand,keys_breath,bx,gain=.45):
    """lying still: the small movements of a captured person at rest on the floor, plus a breath keyed by hand; loops"""
    n0,a,b=src;t=take(n0,a,b,stand,face=(stand[0]+stand[1])//2,hz=1.2);ga,pa=A;n=keys_breath[-1][0]+1;L=LOC(t['G']);L=np.concatenate([L,L[-2::-1]]);L=L[:n+150];mu=Ro.from_matrix(L.transpose(1,0,2,3).reshape(-1,3,3)).as_matrix().reshape(len(N),-1,3,3)
    mean=np.stack([Ro.from_matrix(x).mean().as_matrix() for x in mu]);dv=Ro.from_matrix((tr(mean)[None]@L).reshape(-1,3,3)).as_rotvec().reshape(len(L),len(N),3);u=smooth5(np.arange(150)/150)[:,None,None];dv[:150]=dv[:150]*u+dv[n-1:n+149]*(1-u);dv=dv[:n];dv=dv-dv[0];dv=np.clip(dv,-.05,.05)*gain;dv[:,[0]]=0;dv[-1]=0
    print('  micro movimiento grados max',round(float(np.degrees(np.abs(dv)).max()),2));L=LOC(ga[None])@Ro.from_rotvec(dv.reshape(-1,3)).as_matrix().reshape(n,len(N),3,3);G=GLO(L);G=overlay(G,[(r_,ax,[(k,v*g) for k,v in keys_breath]) for r_,ax,g in bx]);P=np.repeat(pa[None],n,0);c=np.repeat(pose_contacts(ga,pa)[None],n,0)
    fa=LOC(ga[None]);G,H=full_solve(G,P,c,fing=np.repeat(fa,n,0),pin0=1,pin1=1,rounds=(7,4),rot=3.,stick=10.);u,_,v_=np.linalg.svd(gf(G[:-1],7,axis=0,mode='wrap'));G[:-1]=u@v_;G[-1]=G[0];q=gf(H[:-1,1],7,axis=0,mode='wrap');H=FK(G,np.r_[q,q[:1]],np.zeros((n,3)));report(nm,G,H,c);finish(nm,G,H,(ga,pa),(ga,pa),np.zeros((n,3)));
BR=[(0,0),(54,.85),(70,.9),(150,.05),(168,0),(234,1.),(252,1.02),(338,.06),(360,0),(420,.78),(436,.8),(508,.04),(528,0)]
def Down_Back_Idle(): down_idle('Down_Back_Idle',DBP(),('113_08',860,1700),(5,40),BR,[('torso','x',-1.5),('head','x',1.3),('armL','z',.8),('armR','z',-.8)])
def Down_Front_Idle(): down_idle('Down_Front_Idle',DFP(),('114_02',2,620),(1350,1600),BR,[('torso','x',-1.3),('head','x',1.1),('armL','z',-.7),('armR','z',.7)])
def Dead_Back_Idle(): pass
if __name__=='__main__':
    for k in sys.argv[1:]: print('##',k);globals()[k]()
