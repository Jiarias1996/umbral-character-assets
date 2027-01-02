"""arma una pieza o un bucle a partir de tramos de captura + contactos. Las piezas estan en cd_moves.py
cd_moves.py Clip [Clip ...]"""
from cd_lib import *
import json
import pk_check as PKC
OUT=CD+'cmp/'
ST={'R':np.array([-.125,-.115]),'L':np.array([.165,.135])};SY={'R':np.radians(-9.),'L':np.radians(27.)}      # huellas de la pose de base (bola del pie) y giro
ORI={'R':np.array([-.01,.03]),'L':np.array([.0,.0])}
P0={'L':dict(kind='palm',x=.185,z=1.43,tilt=12,pitch=83),'R':dict(kind='palm',x=-.175,z=1.52,tilt=7,pitch=86)}      # manos en el vidrio, cuadro 0
def cleanleg(G):
    """tomas de piernas casi rectas (sujeto 80): el eje de la rodilla sale dado vuelta; se pone el de la cadera, abierto como el pie"""
    G=G.copy();h=G[:,1]@RR[1].T
    for F in full.values():
        u,l,ft=I[F+'UpperLeg'],I[F+'LowerLeg'],I[F+'Foot'];sg=1. if RR[u][0,0]>0 else -1.;ex=h[:,:,0]*sg;y=G[:,u,:,1]
        if np.median(np.degrees(np.arccos(np.clip((ex*G[:,u,:,0]).sum(1),-1,1))))<55: continue
        d=np.einsum('nij,j->ni',G[:,ft]@RR[ft].T,[0,-1.,0]);q=np.einsum('nji,nj->ni',h,d);a=np.clip(np.arctan2(q[:,0],-q[:,1]),-.9,.9)*.6;a=gf(a,8,mode='nearest');x=np.einsum('nij,nj->ni',h,np.stack([np.cos(a),np.sin(a),0*a],-1))*sg
        G[:,u]=frame(y,x);G[:,l]=frame(G[:,l,:,1],x)
    return G
def cleanhand(G):
    """giro de la mano sobre el antebrazo dentro de +-82 grados: los marcadores de mu\u00f1eca se dan vuelta"""
    G=G.copy()
    for F in full.values():
        l,i=I[F+'LowerArm'],I[F+'Hand'];q0=RR[l].T@RR[i];rl=tr(G[:,l])@G[:,i]@q0.T;Q_=Ro.from_matrix(rl).as_quat();tw=np.degrees(2*np.arctan2(Q_[:,1],Q_[:,3]));tw=(tw+180)%360-180
        if np.abs(tw).max()<=68: continue
        tg=np.where(np.abs(tw)>68,np.sign(tw)*(68+14*np.tanh(np.maximum(np.abs(tw)-68,0)/14)),tw);ex=tw-gf(tg,4,mode='nearest');G[:,i]=G[:,l]@Ro.from_rotvec(np.outer(-np.radians(ex),[0,1,0])).as_matrix()@rl@q0
    return G
def slc(A,B,w):
    """interpolacion de giros que no salta de lado cuando la diferencia pasa por 180 grados"""
    v=Ro.from_matrix(tr(A)@B).as_rotvec();m=np.linalg.norm(v,axis=1);o=v.copy();i0=int(m.argmin())
    for rg in(range(i0+1,len(v)),range(i0-1,-1,-1)):
        pv=o[i0]
        for i in rg:
            if m[i]>1.9: a=v[i]*(1-2*np.pi/m[i]);o[i]=a if ((a-pv)**2).sum()<((v[i]-pv)**2).sum() else v[i]
            pv=o[i]
    return A@Ro.from_rotvec(o*np.broadcast_to(w,(len(v),))[:,None]).as_matrix()
def runs(k):
    d=np.diff(np.r_[0,k.astype(int),0]);return list(zip(np.where(d==1)[0],np.where(d==-1)[0]))
def slw(A,B,w):
    """slc por tramos: solo donde el peso esta entre 0 y 1"""
    o=np.where((w>=.5)[:,None,None],B,A)
    for a,b in runs((w>0)&(w<1)): o[a:b]=slc(A[a:b],B[a:b],w[a:b]) if b-a>1 else sl(A[a:b],B[a:b],w[a:b])
    return o
TK={};LASTJ=[];REFJ=[]
def cap(name,a,b,stand=None,mirror=False,face=None,hz=12,**k):
    q=(name,a,b,mirror,face,hz,str(k))
    if q not in TK: TK[q]=take(name,a,b,stand or(a,b),mirror=mirror,face=a if face is None else face,hz=hz,**k)
    return TK[q]
def rz(a,G,P): R_=Rz(np.array([np.radians(a)]))[0];return np.einsum('ab,nibc->niac',R_,G),P@R_.T
def seg(src,keys,n,yaw=0.,at=(0,0),ps=1.,dz=0.,ref=None,mirror=False,face=None,hz=12,stand=None,tk={},zs=1.):
    """src (toma,a,b); keys [(cuadro del clip, cuadro de la captura)]: fuera de las claves se queda en la punta. at: donde cae la pelvis (curvas [(f,x,y)] o fijo) respecto de OFFI"""
    t=cap(src[0],src[1],src[2],stand,mirror,face,hz,**tk);x=curve([(c,k-src[1]) for c,k in keys],n);x=np.clip(x,0,len(t['G'])-1.001);G=sample(t['G'],x);P=sample(t['P'],x);r=t['P'][[int(np.clip(k-src[1],0,len(t['P'])-1)) for k in (ref or [k for _,k in keys])]].mean(0)*[1,1,0];P=P-r;G,P=rz(yaw,G,P)
    LASTJ[:]=[{k:sample(v,x)@Rz(np.array([np.radians(yaw)]))[0].T for k,v in t['J'].items()},{k:np.einsum('ab,nbc->nac',Rz(np.array([np.radians(yaw)]))[0],sample(t['R'][k],x)) for k in('hips','sp3','head')}]
    if np.ndim(at)==2: at=np.stack([curve([(q[0],q[j]) for q in at],n) for j in(1,2)],1)
    o=P.copy();o[:,:2]=OFFI[:2]+np.asarray(at)+P[:,:2]*ps;o[:,2]=P[:,2].mean()+(P[:,2]-P[:,2].mean())*zs+dz;return cleanhand(cleanleg(G)),o,x+src[1]
def idle_track(n,off0=0,off1=0):
    z=np.load(OUT+'Capsule_Desp_Idle.npz');G,P=z['G'].astype(float),z['H'][:,1].astype(float);m=len(G)-1;f=np.arange(n);i=np.where(f<n/2,f+off0,(f-(n-1)+off1)%m)%m;return G[i],P[i]
def mix2(A,B,w):
    La,Lb=LOC(A[0]),LOC(B[0]);o=np.where((w>=.5)[:,None,None,None],Lb,La);k=np.where((w>0)&(w<1))[0]
    if len(k):
        k=np.arange(k[0],k[-1]+1);o[k]=sl(La[k],Lb[k],w[k][:,None]);an=Ro.from_matrix((tr(La[k])@Lb[k]).reshape(-1,3,3)).magnitude().reshape(len(k),-1).max(0)
        for i in np.where(an>2.2)[0]: o[k,i]=slc(La[k,i],Lb[k,i],w[k])
    Go=GLO(o)
    if len(k):        # piernas y pies: en ejes del mundo, para que el pie no de una vuelta entera entre dos tomas
        q=[I[F+b] for F in full.values() for b in('UpperLeg','LowerLeg','Foot','Toes')];Go[np.ix_(k,q)]=sl(A[0][np.ix_(k,q)],B[0][np.ix_(k,q)],w[k][:,None])
    return Go,A[1]*(1-w)[:,None]+B[1]*w[:,None]
def chain(tr_,wins,n):
    """tramos [(G,P)] con ventanas [(a,b)]: el tramo k+1 entra entre a y b"""
    f=np.arange(n);o=tr_[0]
    for T,(a,b) in zip(tr_[1:],wins): o=mix2(o,T,smoothw(f,a,b))
    return o
def bump(f,t,w): return np.exp(-((f-t)/w)**2)
def lifts(tg,marks,G,hmin=.045):
    """el pie que cambia de lugar se levanta aunque en la captura estuviera quieto"""
    n=len(G);f=np.arange(n)
    for s,mk in marks.items():
        for A_,B_ in zip(mk,mk[1:]):
            a,b=A_[1],B_[0];k=(f>a)&(f<b);u=(f[k]-a)/(b-a);d=np.linalg.norm(np.subtract(A_[2],B_[2]));h=hmin+.16*min(d,.4);z=tg[s][a,2]*(1-u)+tg[s][min(b,n-1),2]*u+h*np.sin(np.pi*u)**2*1.;tg[s][k,2]=np.maximum(tg[s][k,2],z)
    return tg
def soft(ks):
    """las curvas a mano arrancan y terminan con velocidad cero"""
    ks=sorted({a:v for a,v in ks}.items())
    if len(ks)>1 and ks[0][1]==0 and ks[1][1]!=0: a,b=ks[0][0],ks[1][0];ks.insert(1,(a+min(14,(b-a)*.35),0))
    if len(ks)>1 and ks[-1][1]==0 and ks[-2][1]!=0: a,b=ks[-2][0],ks[-1][0];ks.insert(-1,(b-min(14,(b-a)*.35),0))
    return ks
REP={}
PARTV=dict(sho=SHO,elb=ELB,kne=KNE,head={'L':HEAD,'R':HEAD})
def armset(G,arms,n):
    """direccion de brazo y antebrazo puesta a mano: arms [(lado,brazo,antebrazo,claves de peso)]"""
    G=G.copy()
    for s,ua,la,ks,*ch in arms:
        F=full[s];w=curve(ks,n);ua,la=unit(np.array(ua,float)),unit(np.array(la,float));h=np.cross(ua,la);h/=np.linalg.norm(h);A_=frame(ua[None],h[None]);B_=frame(la[None],h[None]);C0=A_[0].T@B_[0]
        if ch: A_=(G[:,I['UpperChest']]@RR[I['UpperChest']].T)@A_; B_=A_@C0      # en ejes del pecho
        T_={'UpperArm':A_,'LowerArm':B_,'Hand':B_@(RR[I[F+'LowerArm']].T@RR[I[F+'Hand']])};L=LOC(G);Lt={}
        pG=G[:,I[F+'Shoulder']];Lt['UpperArm']=tr(pG)@A_;Lt['LowerArm']=np.broadcast_to(C0,(n,3,3));Lt['Hand']=np.broadcast_to(RR[I[F+'LowerArm']].T@RR[I[F+'Hand']],(n,3,3))
        for b,v in Lt.items(): i=I[F+b];L[:,i]=sl(L[:,i],np.ascontiguousarray(v),w)
        G=GLO(L)
    return G
def gazeu(G,yaw,pitch,w=1.,keep=.35):
    """gaze() de pk_build con el rumbo sin saltos, para poder darse vuelta; el cuello no gira mas de 62 grados"""
    n=len(G);w=np.broadcast_to(np.asarray(w,float),(n,));hy,p=headyaw(G);y=np.unwrap(hy);ym,pm=gf(y,20,mode='nearest'),gf(p,20,mode='nearest')
    f=np.einsum('nij,j->ni',G[:,I['UpperChest']]@RR[I['UpperChest']].T,np.array([0,-1.,0]));cy=np.unwrap(np.arctan2(f[:,0],-f[:,1]));M_=np.radians(62);yaw=np.radians(np.broadcast_to(yaw,(n,)));yaw=cy+M_*np.tanh((yaw-cy)/M_*1.0)*1.0;dy=(yaw-ym-(1-keep)*(y-ym))*w;dp=(np.radians(pitch)-pm-(1-keep)*(p-pm))*w
    for b,k in(('Neck',.45),('Head',.55)): G=turn(G,b,Rz(dy*k))
    yy=headyaw(G)[0];lat=np.stack([np.cos(yy),np.sin(yy),0*yy],-1)
    for b,k in(('Neck',.4),('Head',.6)): G=turn(G,b,eqrot(-lat,dp*k))
    return G
def build(nm,G,P,hands,arms=(),marks=None,feetc=None,body=(),ov=(),look=None,jit=(),swiv=None,loop=False,eve=(),push=None,pinends=True,free=(),meta={},it=None,Pend=None,handfree=None,fingbase=None,kh=.045,breath=None,noglass=None,low=None):
    """hands: {'L':[contactos],'R':[..]}   feetc: {'R':[..]} patadas   body: [(parte,lado,t0,t1,na,nb)] hombro, codo, rodilla, frente que llegan al vidrio moviendo el cuerpo"""
    n=len(G);f=np.arange(n);G=G.copy();P=P.copy();mn=n-1;it=it or (10 if n>1500 else 9 if body else 8)
    marks=marks or {s:[(0,n,ST[s],SY[s])] for s in'LR'};hands={s:[dict(c) for c in sorted(hands.get(s,[]),key=lambda c:c['t0'])] for s in'LR'};feetc={s:[dict(dict(kind='foot'),**c) for c in v] for s,v in (feetc or {}).items()}
    if ov: G=overlay(G,[(r_,ax,soft([(a,-v) for a,v in ks] if ax=='x' else ks)) for r_,ax,ks in ov])      # aca x + = hacia atras
    if low is not None:
        P[:,2]-=low;q_=np.sin(2*np.pi*f*1.15/120+.5*np.sin(f/97.));G=turn(G,'Chest',eu('x',1.1*q_*np.minimum(1,np.minimum(f,mn-f)/60.)*(.5+low/.022)));G=turn(G,'Neck',eu('x',-.9*q_*np.minimum(1,np.minimum(f,mn-f)/60.)*(.5+low/.022)))
    if arms: G=armset(G,arms,n)
    # sacudon: el vidrio devuelve la fuerza
    br=np.zeros(n)
    for c,s,w in [(c,s,1.) for s in'LR' for c in hands[s] if c.get('F',0)>.2 and 0<c['t0']<mn]+[(c,s,1.25) for s in feetc for c in feetc[s]]+[(dict(t0=b[2],F=b[6] if len(b)>6 else .6),b[1],1.2) for b in body]:
        a=c['F']*w;sg=1 if s=='L' else -1;t0=c['t0'];bk=-1 if c.get('back') else 1;ft=s in feetc and c in feetc[s]
        R1=eu('z',sg*jolt(n,t0,3.4*a))@eu('x',-bk*jolt(n,t0,2.2*a,8,.38));G=turn(G,'UpperChest',R1);G=turn(G,'Chest',eu('x',-bk*jolt(n,t0+1,1.5*a,9,.36)))
        G=turn(G,'Head',eu('x',bk*jolt(n,t0+2,4.6*a,8,.40))@eu('z',-sg*jolt(n,t0+1,2.*a,8,.4)));br+=bk*jolt(n,t0,(.016 if ft else .006)*a,9,.33)
    P[:,1]+=br
    if look is not None: G=gazeu(G,curve([(a,b) for a,b,c in look['k']],n),curve([(a,c) for a,b,c in look['k']],n),curve(look['w'],n) if 'w' in look else 1.,keep=look.get('keep',.5))
    G=helpersf(G,np.tile(IL,(n,1,1,1)))
    G,_=PC.unclip(G,FK(G,P,P*0),rounds=4,lock=-1,verb=False)
    fg=np.tile(IL,(n,1,1,1)) if fingbase is None else fingbase
    for s in'LR': fg=fingercurve(s,hands[s],n,fg)
    off=np.zeros((n,2));off[:,1]=0 if push is None else sum(curve(soft(q),n) for q in push) if np.ndim(push[0][0]) else curve(soft(push),n);Gc=G;sw={s:np.zeros(n) for s in'LR'};ex={s:np.zeros(n) for s in'LR'}
    if swiv:
        for s,k in swiv.items(): sw[s]=curve(k,n)
    mir=lambda a:np.r_[a[1:n][::-1],a,a[:-1][::-1]] if not loop else np.r_[a[:-1],a,a[1:]]
    sm=lambda a,sg,d=0:(lambda q:gf(maximum_filter1d(q,d) if d else q,sg)[n-1:2*n-1])(mir(a))
    hitb=np.zeros(n);[hitb.__setitem__(slice(b[2],b[3]+1),1) for b in body]
    swx={s:np.zeros(n) for s in'LR'};hwt={s:gf(np.clip(sum([np.where((f>=c['t0']-8)&(f<=c['t1']+8),.72,0) for c in hands[s] if c['kind'] in('palm','slide') and c['t1']-c['t0']>6]+[np.zeros(n)]),0,.72),7,mode='nearest') for s in'LR'};rvx={s:np.zeros((n,3)) for s in'LR'};dst={}
    for s in'LR':
        dst[s]=np.ones(n)*99
        for c in hands[s]:
            if c['kind']!='free': dst[s]=np.minimum(dst[s],np.maximum(np.maximum(c['t0']-f,f-c['t1']),0));swt={s:np.zeros(n) for s in'LR'};fex={s:np.zeros(n) for s in'LR'};lgx=np.zeros(n);bo=np.zeros(n);ln=np.zeros(n)
    for s in'LR':            # codo abajo tambien entre dos palmas seguidas
        q_=[c for c in hands[s] if c['kind']!='free']
        for A_,B_ in zip(q_,q_[1:]):
            if A_['kind'] in('palm','slide') and B_['kind'] in('palm','slide') and B_['t0']-A_['t1']<70: k_=(f>=A_['t1']-8)&(f<=B_['t0']+8);hwt[s][k_]=np.maximum(hwt[s][k_],.66)
        hwt[s]=gf(hwt[s],3,mode='nearest')
    re_=np.ones(n) if loop else smooth5(np.minimum(f,mn-f)/22.);faa=np.zeros(n)
    for s in'LR': hwt[s]=hwt[s]*(re_ if os.path.exists(OUT+'Capsule_Desp_Idle.npz') and nm!='Capsule_Desp_Idle' else 1)
    for k in range(it):
        mv=k<it-2;faa[:]=0
        Pk=P+np.c_[off+np.outer(bo,[0,1]),np.zeros(n)];Gk=Gc if not ln.any() else helpersf(turn(turn(Gc.copy(),'Spine',eqrot(np.tile([1.,0,0],(n,1)),ln*.55)),'Chest',eqrot(np.tile([1.,0,0],(n,1)),ln*.45)),fg);G1,tg,pw=feet(Gk,Pk,marks)
        for s in tg:
            q=np.ones(n,bool)
        tg=lifts(tg,marks,G1,kh);foh={}
        for s in tg:
            if s not in feetc and fex[s].any(): tg[s]=tg[s]-np.einsum('n,nj->nj',fex[s],np.c_[unit(tg[s][:,:2]-Cen.c),np.zeros(n)])
        for s,cs in feetc.items():
            i,j=I[full[s]+'Foot'],I[full[s]+'Toes'];tg[s],R_,foh[s]=path(tg[s],G1[:,i],cs,lambda c:footgoal(s,c));tg[s]=tg[s]-np.einsum('n,nj->nj',fex[s],np.c_[unit(tg[s][:,:2]-Cen.c),np.zeros(n)]);d=np.array([abs(f-c['t0']) for c in cs]).min(0);w=smooth5(1-np.maximum(d-14,0)/26);T_=R_@(RR[i].T@RR[j]);G1[:,i]=R_;G1[:,j]=sl(G1[:,j],T_,w)
        G1,P1,tg2=floorfix(G1,Pk,tg,pw);H1=FK(G1,P1,P1*0)
        for s,F in full.items():            # rodillas que se cruzan: la pierna gira sobre el eje cadera-tobillo
            if not lgx.any(): break
            u_,l_,a_=I[F+'UpperLeg'],I[F+'LowerLeg'],I[F+'Foot'];ot=I[full['R' if s=='L' else 'L']+'UpperLeg'];ax_=unit(H1[:,a_]-H1[:,u_]);mvk=np.cross(ax_,H1[:,l_]-H1[:,u_]);sg_=np.sign((mvk*(H1[:,u_]-H1[:,ot])).sum(1));sg_=np.sign(gf(sg_,8,mode='nearest'));lev=np.maximum(np.linalg.norm(mvk,axis=1),.06);R_=eqrot(ax_,sg_*np.minimum(lgx*.5/lev,.5))
            for i_ in(u_,l_): G1[:,i_]=R_@G1[:,i_]
        if lgx.any(): H1=FK(G1,P1,P1*0)
        if k in(1,2,3) and mv and nm!='Capsule_Desp_Idle':
            fr=np.arange(0,n,8);dl=np.array([PKC.depth(sk(G1[q:q+1],H1[q:q+1],np.arange(len(V)))[0],PKC.TP['legL'],PKC.TP['legR']) for q in fr])/1000
            if dl.max()>.004: lgx+=sm(np.interp(f,fr,dl)*1.2,7,15)
        need_=np.zeros(n);msg={}
        for s,cs in feetc.items():
            e=np.linalg.norm(H1[:,I[full[s]+'Foot']]-tg2[s],axis=1)*foh[s];msg['pie '+s]=round(float(e.max()*1000),1);need_=np.maximum(need_,e*1.3)
        # manos
        G2=G1.copy();fal=0
        for s in'LR':
            i=I[full[s]+'Hand'];Wt,Rh,hi=path(H1[:,i],G1[:,i],hands[s],lambda c:handgoal(s,c));
            if rvx[s].any(): R_=Ro.from_rotvec(rvx[s]).as_matrix();S_=H1[:,I[full[s]+'UpperArm']];Wt=S_+np.einsum('nij,nj->ni',R_,Wt-S_);Rh=R_@Rh
            if ex[s].any(): S_=H1[:,I[full[s]+'UpperArm']];d_=Wt-S_;l_=np.linalg.norm(d_,axis=1);Wt=S_+d_*np.where(hi<.5,np.minimum(1,.985*(LA_+LB_)/np.maximum(l_,1e-6)),1)[:,None]      # desde donde la mano de verdad llega
            Wt=Wt-np.einsum('n,nj->nj',ex[s],np.c_[unit(Wt[:,:2]-Cen.c),np.zeros(n)]);G0_=G2;G2,e=armik(G2,P1,s,Wt,Rh,swiv=sw[s]+swx[s]+swt[s],hw=hwt[s])
            if k<it-1 and hi.any():       # mano apoyada: el codo se acomoda para que el antebrazo no gire de mas
                la0=I[full[s]+'LowerArm'];q00=RR[la0].T@RR[i];rc_=Rh.copy();
                def twist(A): Q_=Ro.from_matrix(tr(A[:,la0])@rc_@q00.T).as_quat();return np.degrees(2*np.arctan2(Q_[:,1],Q_[:,3]))
                wr=lambda a:(a+180)%360-180;t0_=wr(twist(G2));ec=np.where(np.abs(t0_)>82,t0_-82*np.sign(t0_),0)*hi
                if np.abs(ec).max()>3: dt=wr(twist(armik(G0_,P1,s,Wt,Rh,swiv=sw[s]+swx[s]+swt[s]+10,hw=hwt[s])[0])-t0_)/10;dt=np.where(np.abs(dt)<.25,.25*np.sign(dt+1e-9),dt);swt[s]=swt[s]+gf(np.clip(-ec/dt,-22,22),6,mode='nearest')*re_
            # mano: orientacion en ejes del antebrazo, con limites humanos cuando esta libre
            la_=I[full[s]+'LowerArm'];hl=tr(G1[:,la_])@G1[:,i]
            if rvx[s].any(): hl=tr(G1[:,la_])@G1[:,i]
            for c in hands[s]:
                if '_q' in c: RT_,w_=c['_q'];hl=slw(hl,tr(G2[:,la_])@RT_,w_)
            q0=RR[la_].T@RR[i];rl=hl@q0.T;Q_=Ro.from_matrix(rl).as_quat();tw_=np.degrees(2*np.arctan2(Q_[:,1],Q_[:,3]));lim=np.sign(tw_)*(68+14*np.tanh(np.maximum(np.abs(tw_)-68,0)/14));tg_=np.where(np.abs(tw_)>68,lim,tw_);ex_=(tw_-gf(tg_,4.5,mode='nearest')) if np.abs(tw_).max()>68 else 0*tw_;ex_=np.degrees(np.unwrap(np.radians(ex_)));kq=(dst[s]<9)&(dst[s]>0);ex_=ex_-360*np.round(np.median(ex_[kq] if kq.any() else ex_)/360);ex_=np.where(np.abs(ex_)<.3,0,ex_);fr_=smooth5(dst[s]/9);rl=Ro.from_rotvec(np.outer(-np.radians(ex_)*fr_,[0,1,0])).as_matrix()@rl
            yv=rl[:,:,1];b_=np.arccos(np.clip(yv[:,1],-1,1));bm=np.radians(62);e_=np.where(b_>bm,b_-bm-.15*np.tanh((b_-bm)/.15),0)*fr_;ax_=np.cross(yv,[0,1.,0]);ax_/=np.maximum(np.linalg.norm(ax_,axis=1,keepdims=True),1e-6);rl=Ro.from_rotvec(ax_*e_[:,None]).as_matrix()@rl;G2[:,i]=G2[:,la_]@rl@q0
            if hands[s]:       # antes del primer apoyo y despues del ultimo el brazo es el de la captura
                a_,b_=hands[s][0],hands[s][-1];wk_=np.ones(n)
                if a_['t0']>0: q_=a_['t0']-a_.get('na',16);wk_*=smooth5((f-(q_-26))/26)
                if b_['t1']<n: q_=max(b_['t1']+2*b_.get('nb',20),n-64);wk_*=1-smooth5((f-q_)/30)
                if wk_.min()<1:
                    La,Lb=LOC(G0_),LOC(G2)
                    for i_ in [I[full[s]+b] for b in('Shoulder','UpperArm','LowerArm','Hand')]: La[:,i_]=sl(La[:,i_],Lb[:,i_],wk_)
                    Lb[:,[I[full[s]+b] for b in('Shoulder','UpperArm','LowerArm','Hand')]]=La[:,[I[full[s]+b] for b in('Shoulder','UpperArm','LowerArm','Hand')]];G2=GLO(Lb)
            fal=max(fal,float((e*hi).max()));need_=np.maximum(need_,e*1.1*np.maximum(hi,.0));hands[s+'h']=hi
        G2=helpersf(G2,fg);H2=FK(G2,P1,P1*0);msg['falta mano']=round(fal*1000,1)
        # la mano libre no pasa el vidrio
        for s in'LR':
            r=rad(sk(G2,H2,HANDV[s])).max(1)-(RAD-.003);hi=hands[s+'h'];e=np.maximum(r+ex[s]*0,0)*(hi<.5);ds=np.ones(n)*99
            for c in [q for q in hands[s] if q['kind']!='free']: ds=np.minimum(ds,np.maximum(np.maximum(c['t0']-f,f-c['t1']),0))
            if e.max()>5e-4: ex[s]+=np.maximum(e,sm(e,3,9)*smooth5(ds/10))*(hi<.5);msg['mano pasa '+s]=round(float(e.max()*1000),1)
            fa=np.maximum(rad(sk(G2,H2,FORE[s])).max(1)-(RAD-.004),0);own_=np.zeros(n)
            for b in body:
                if b[0]=='elb' and b[1]==s: own_[b[2]-b[4]:b[3]+b[5]]=1
            fa*=1-own_
            if fa.max()>1e-3: hwt[s]=np.maximum(hwt[s],np.clip(hwt[s]+sm(np.clip(fa/.03,0,.6),6,13),0,.97)*re_);faa=np.maximum(faa,fa);msg['antebrazo pasa '+s]=round(float(fa.max()*1000),1)
        for s in'LR':
            foh.setdefault(s,np.clip(pw[s],0,1));e=np.maximum(rad(sk(G2,H2,FOOV[s])).max(1)-(RAD-.001),0)*(1-foh[s]);fex[s]+=np.maximum(e,sm(e,2,5)*(1-foh[s]))
            if e.max()>1e-3: msg['pie pasa '+s]=round(float(e.max()*1000),1)
        # cuerpo contra el vidrio
        YB=sk(G2,H2,BODYV);rb_=rad(YB);own=np.zeros(n)
        for b in body:
            k_=np.zeros(n,bool);k_[max(0,b[2]-max(12,b[4]//2)):b[3]+1+max(12,b[5]//2)]=1
            q_=LEGB[b[1]] if b[0]=='kne' else HEADB if b[0]=='head' else ~HEADB;rb_[np.ix_(k_,q_)]=0
        bod=rb_.max(1)-(RAD-.006);pmx=YB[f,rb_.argmax(1)][:,:2]
        e=np.maximum(bod,0)*(1-own);msg['cuerpo pasa']=round(float(e.max()*1000),1)
        for b in body: faa[max(0,b[2]-b[4]):b[3]+b[5]]=0
        if mv and k>=1 and faa.max()>1.5e-3: off+=sm(faa*1.6,9,19)[:,None]*unit(gf(unit(Cen.c-H2[:,1,:2]-1e-6),7,axis=0,mode='nearest')+1e-9)
        if mv and e.max()>5e-4: off+=sm(e*1.1,7,15)[:,None]*unit(gf(unit(Cen.c-pmx),7,axis=0,mode='nearest')+1e-9)
        tb=np.zeros(n)
        for b in body:
            part,s,t0,t1,na,nb=b[:6];q=PARTV[part][s];g=(RAD-SKIN)-rad(sk(G2,H2,q)).max(1);d=np.zeros(n);d[t0:t1+1]=-g[t0:t1+1];lo,hi_=f<t0,f>t1;d[lo]=-g[t0]*smooth5((f[lo]-(t0-na))/na);d[hi_]=-g[t1]*(1-smooth5((f[hi_]-t1)/nb));tb+=d;msg[part+' '+s]=round(float(np.abs(g[t0:t1+1]).max()*1000),1)
            # fuera del contacto tampoco pasa
            z_=np.maximum(-g,0)*((f<t0)|(f>t1))
            if z_.max()>1e-3: tb+=np.maximum(z_,sm(z_,3,7))*smooth5(np.minimum(np.abs(f-t0),np.abs(f-t1))/6)
        cap_=np.full(n,.30)
        for b in body:
            if b[0]=='head': cap_[max(0,b[2]-b[4]):b[3]+b[5]]=.13
        cap_=gf(cap_,6,mode='nearest');nb_=bo+(tb if mv or k<it-1 else 0);cl=np.clip(nb_,-cap_,.2);ln-=(nb_-cl)/.62*.8;bo=cl
        if mv and need_.max()>8e-4: fd_=unit(gf(np.einsum('nij,j->ni',G2[:,1]@RR[1].T,np.array([0,-1.,0]))[:,:2],12,axis=0,mode='nearest'));nd_=sm(need_*1.5,9,13);off+=nd_[:,None]*.4*fd_;ln=np.clip(ln+nd_*.6/.52*-fd_[:,1],-.42,.42)
        # codo hacia afuera si el brazo entra en el cuerpo
        if 1<=k<(it-4 if body else it-1):
            fr=np.arange(0,n,6);o=[PC.need(G2,H2,q) for q in fr]
            for s,F in full.items():
                d=np.interp(f,fr,[x[F][0] for x in o]);msg['brazo cuerpo '+s]=round(float(d.max()*1000));
                if d.max()>.006:
                    near=1-smooth5((dst[s]-2)/12);swx[s]+=sm(np.clip(d*near/.0016,0,16),9,15);r_=np.stack([np.interp(f,fr,[x[F][1][a] for x in o]) for a in range(3)],1);m_=np.linalg.norm(r_,axis=1)
                    if m_.max()>1e-4:
                        okk=np.where(m_>.2*m_.max())[0];u_=gf(r_[okk[np.abs(f[:,None]-okk[None]).argmin(1)]],6,axis=0,mode='nearest');u_/=np.maximum(np.linalg.norm(u_,axis=1,keepdims=True),1e-9);rvx[s]+=u_*(np.minimum(sm(m_,5,13)*1.3,.5)*smooth5(dst[s]/14))[:,None]
        print('  ',k,msg)
    G,P=G2,P1
    if pinends and not loop: e=np.load(OUT+'Capsule_Desp_Idle.npz');z=(e['G'][0].astype(float),e['H'][0,1].astype(float))
    if pinends and not loop:
        for e_,q_ in((0,pinends[0] if isinstance(pinends,tuple) else z),(-1,pinends[1] if isinstance(pinends,tuple) else z)): print('   punta',e_,'grados',(lambda d:(round(float(d.max()),2),N[int(d.argmax())]))(np.degrees(Ro.from_matrix(tr(G[e_])@q_[0]).magnitude())),'mm',round(float(np.linalg.norm(P[e_]-q_[1])*1000),2))
        G,P=pin(G,P,pinends[0] if isinstance(pinends,tuple) else z,pinends[1] if isinstance(pinends,tuple) else z,6,6)
    if loop: G[-1]=G[0];P[-1]=P[0]
    cs=[]
    for s in'LR':
        for c in hands[s]:
            if 0<c['t0']<mn and c['kind']!='free': cs.append([int(c['t0']),{'palm':'palma','claw':'palma','ham':'canto del puño','knu':'nudillos','slide':'palma (arrastra)'}[c['kind']]+(' izquierda' if s=='L' else ' derecha'),c])
    for s in feetc:
        for c in feetc[s]: cs.append([int(c['t0']),('planta' if c.get('heel',8)<=20 else 'talón')+(' izquierda' if s=='L' else ' derecha'),c])
    H=save(OUT+nm+'.npz',G,P,np.zeros((n,3)),cen=Cen.c,cap0=np.array([Cen.c[0],-Cen.c[1],0.]))
    con=[]
    for t,pa,c in cs: g=outn(c['x'],c.get('back',False))[1];con.append(dict(s=round(t/120,3),hasta=round(min(c['t1'],mn)/120,3),parte=pa,punto=[round(float(g[0]),3),round(float(g[1]),3),round(float(c['z']),3)],fuerza=c.get('F',.1)))
    for b in body:
        q=PARTV[b[0]][b[1]];Y=sk(G[b[2]:b[2]+1],H[b[2]:b[2]+1],q)[0];p=Y[rad(Y).argmax()];con.append(dict(s=round(b[2]/120,3),hasta=round(b[3]/120,3),parte={'sho':'hombro','elb':'codo / antebrazo','kne':'rodilla','head':'frente'}[b[0]]+('' if b[0]=='head' else ' izquierdo' if b[1]=='L' else ' derecho'),punto=[round(float(x),3) for x in p],fuerza=b[6] if len(b)>6 else .6))
    con.sort(key=lambda c:c['s']);os.makedirs(CD+'ev',exist_ok=True);json.dump(dict(segundos=round(mn/120,3),contactos=con,**meta),open(CD+f'ev/{nm}.json','w'),ensure_ascii=False,indent=1);print(nm,'s',round(mn/120,2),'contactos',len(con));return G,P,H
def ends(n,rel=(20,20),ret=(30,30),mid={}):
    """palmas en el vidrio al empezar y al terminar + golpes del medio"""
    o={}
    for j,s in enumerate('LR'): o[s]=[dict(P0[s],t0=-99,t1=rel[j],F=0,nb=26)]+[dict(c) for c in mid.get(s,[])]+[dict(P0[s],t0=n-1-ret[j],t1=n+99,F=.12,na=30)]
    return o

# ---- piezas: un item es un tramo con sus contactos, puesto en el cuadro que se quiera
def fwd(G): return float(np.degrees(np.arctan2(*(lambda y:(y[0],-y[1]))((G[:,1]@RR[1].T@np.array([0,-1.,0])).mean(0)))))
def hit(t,src,c,hs,turned=0.,base=(0,0),W=44,rate=1.,mirror=False,after=(2,16,4,54,9),yaw=None,at=None,dz=0.,clipat=(.06,.12),blend=None,ps=.8,hz=14,pre=(),**k):
    """golpe: la captura src pasa por su cuadro c en el cuadro t del clip, a velocidad completa; despues se frena. hs: [(lado,x,z,tipo,F,demora,aguante)]"""
    def mk(n):
        a=int(c-W*rate);ks=[(t-W,a),*[(t-p,c-q) for p,q in pre],(t-10,c-10),(t,c),(t+after[0],c+after[0]),(t+after[1],c+after[2]),(t+after[3],c+after[4])]
        s=(src,a-60,c+120);g=cap(s[0],max(s[1],0),s[2],mirror=mirror,face=c,hz=hz);y=-fwd(g['G'][a-max(s[1],0):c+6-max(s[1],0)]) if yaw is None else yaw
        y+=turned
        G,P,_=seg((src,max(s[1],0),s[2]),ks,n,yaw=y,ps=ps,dz=dz,mirror=mirror,face=c,hz=hz,ref=[a,int((a+c)/2),c],at=base);m=int(t);H=FK(G[m:m+1],P[m:m+1],np.zeros((1,3)))[0];d=[]
        for q in hs: d.append(handgoal(q[0],dict(dict(x=q[1],z=q[2],kind=q[3]),**(q[7] if len(q)>7 else {})))[0]-H[I[full[q[0]]+'Hand']])
        d=np.mean(d,0) if d and at is None else np.r_[at or (0,0),0]
        print('   golpe',src,c,'t',t,'falta a la mano cm',(d*100).round(0),'giro',round(y));o=d*.75 if at is None else d
        P=P+np.r_[np.clip(o[0],-clipat[0],clipat[0]),np.clip(o[1],-clipat[1],clipat[1]),0];return G,P
    hd_={'L':[],'R':[]}
    for q in hs: d=q[5] if len(q)>5 else 0;hd_[q[0]].append(dict(t0=t+d,t1=t+d+(q[6] if len(q)>6 else 3),x=q[1],z=q[2],kind=q[3],F=q[4],**(q[7] if len(q)>7 else {})))
    return dict(mk=mk,a=t-W,blend=blend or min(W-8,30),hands=hd_,t=t,**k)
LEGB={s:np.isin(BODYV,np.where(grp(lambda b:b.startswith(F) and any(k in b for k in('UpperLeg','LowerLeg','Knee')))>.5)[0]) for s,F in full.items()};HEADB=np.isin(BODYV,HEAD)
REC=None
def compose(nm,items,n,hands=None,lw=None,first=None,last=None,m0=None,m1=None,rel=(20,20),ret=(30,30),out=None,loop=False,look=None,meta={},**k):
    """items en orden. El tramo i entra en la ventana (a, a+blend). Al final vuelve a Idle en la ventana out"""
    if REC is not None: REC.append(dict(nm=nm,items=items,n=n,hands=hands or ends(n,rel,ret,{s:sum([it['hands'].get(s,[]) for it in items],[]) for s in'LR'}),out=out or(items[-1]['t']+4,items[-1]['t']+50),push=k.get('push'),meta=meta));return
    T=[first(n) if first else idle_track(n)];w=[]
    REFJ[:]=[]
    for it in items:
        LASTJ[:]=[];T.append(it['mk'](n));w.append((it['a'],it['a']+it['blend']));REFJ.append(list(LASTJ))
    out=out or(items[-1]['t']+4,items[-1]['t']+50);T.append(last(n) if last else idle_track(n));w.append(out);G,P=chain(T,w,n);mid={'L':[],'R':[]}
    for it in items:
        for s in'LR': mid[s]+=it['hands'].get(s,[])
    hd_=hands or ends(n,rel,ret,mid);L=[(0,4.,-2.)]
    for it in items: L+=it.get('look',[])
    L=(look or L)+[(n-1,4.,-2.)];L=sorted({q[0]:q for q in L}.values());ov=[o for it in items for o in it.get('ov',[])];bd=[b for it in items for b in it.get('body',[])];fc={};ar=[a for it in items for a in it.get('arms',[])]
    for it in items:
        for s,v in it.get('feetc',{}).items(): fc.setdefault(s,[]).extend(v)
    mk={}
    for s in'LR':
        m=[[0,n,*(m0[s] if m0 else(ST[s],SY[s]))]]
        for it in items:
            for a,b,xy,yw in it.get('steps',{}).get(s,[]): m[-1][1]=a;m.append([b,n,ST[s] if xy is None else np.array(xy),SY[s] if yw is None else np.radians(yw)])
        mk[s]=[tuple(q) for q in m]
    sw={}
    for it in items:
        for s,v in it.get('swiv',{}).items(): sw[s]=v
    if n<1500 and all(REFJ):       # la captura misma, al mismo tiempo y en el mismo lugar
        act=np.zeros(n,int);[act.__setitem__(slice(int(a+(b-a)/2),None),j) for j,(a,b) in enumerate(w[:-1])];o={};sh=None
        for q in REFJ[0][0]: o['ref_'+q]=np.stack([REFJ[act[i]][0][q][i] for i in range(n)])
        for q in('hips','sp3','head'): o['refR_'+q]=np.stack([REFJ[act[i]][1][q][i] for i in range(n)]).astype(np.float32)
        sh=(P-o['ref_hips'])*[1,1,0];z_=min(np.percentile(o['ref_Ltoe'][:,2],4),np.percentile(o['ref_Rtoe'][:,2],4))
        for q in list(o):
            if q.startswith('ref_'): o[q]=(o[q]+sh-[0,0,z_-.03]).astype(np.float32)
        os.makedirs(CD+'ref',exist_ok=True);np.savez(CD+f'ref/{nm}.npz',**o)
    return build(nm,G,P,hd_,arms=ar,marks=mk,feetc=fc,body=bd,ov=k.pop('ov',[])+ov,look=dict(k=L,w=lw or [(0,0),(6,0),(30,1),(n-34,1),(n-7,0),(n-1,0)],keep=.5),swiv=sw or None,loop=loop,meta=meta,**k)
def gen(src,keys,a,blend,t=None,hands=None,**k):
    """tramo comun de captura (sin golpe): keys en cuadros del clip"""
    sk_={q:k.pop(q) for q in('yaw','at','ps','dz','ref','mirror','face','hz','tk','zs','stand') if q in k}
    def mk(n):
        y=sk_.get('yaw');s=dict(sk_)
        if y is None: g=cap(src[0],src[1],src[2],mirror=s.get('mirror',False),face=s.get('face'),hz=s.get('hz',12),stand=s.get('stand'));s['yaw']=-fwd(g['G'][keys[0][1]-src[1]:keys[-1][1]-src[1]+1])
        return seg(src,keys,n,**s)[:2]
    return dict(mk=mk,a=a,blend=blend,hands=hands or {},t=t or keys[-1][0],**k)
def clipseg(nm,keys,a,blend,yaw=0.,at=None,t=None,hands=None,fold="/home/claude/work/M/cmp/",**k):
    """tramo de un clip ya hecho del personaje (sus mismos huesos)"""
    def mk(n):
        z=np.load(fold+nm+'.npz');G,P=z['G'].astype(float),z['H'][:,1].astype(float);x=np.clip(curve(keys,n),0,len(G)-1.001);G,P=sample(G,x),sample(P,x);G,P=rz(yaw,G,P-P[0]*[1,1,0])
        if at is not None: p=np.stack([curve([(q[0],q[j]) for q in at],n) for j in(1,2)],1);P[:,:2]=OFFI[:2]+p
        return G,P
    return dict(mk=mk,a=a,blend=blend,hands=hands or {},t=t or keys[-1][0],**k)
def pose(G0,P0_):
    return lambda n:(np.repeat(G0[None],n,0),np.repeat(P0_[None],n,0))
def shift_root(nm,r0,r1,a,b,cen):
    """pasa el clip a ejes de su propio Root de arranque y mueve el Root de r0 a r1 entre los cuadros a y b"""
    z=dict(np.load(OUT+nm+'.npz'));n=len(z['G']);r0,r1=np.array([*r0,0.]),np.array([*r1,0.]);H=z['H']-r0;w=smooth5((np.arange(n)-a)/(b-a))[:,None];H[:,0]=(r1-r0)*w;z.update(H=H,travel=float(-(r1-r0)[1]),TV=r1-r0,cen=np.array(cen),cap0=np.array([r0[0]-Cen.c[0],r0[1]-Cen.c[1],0.]));np.savez(OUT+nm+'.npz',**z)
    e=json.load(open(CD+f'ev/{nm}.json'))
    for c in e['contactos']: c['punto']=[round(c['punto'][0]-r0[0],3),round(c['punto'][1]-r0[1],3),c['punto'][2]]
    json.dump(e,open(CD+f'ev/{nm}.json','w'),ensure_ascii=False,indent=1)

def piece(fn):
    """los datos de una pieza sin construirla"""
    global REC
    REC=[];fn();r=REC[0];REC=None;return r
def chainloop(nm,plan,meta={}):
    """bucle largo: plan [(pieza, cuadro de arranque, ritmo, dx, dz, fuerza, tramo (a,b) usado)]. Las piezas se pisan: la siguiente entra mientras la anterior todavia vuelve"""
    n=plan[-1]['T']+1;items=[];H_={'L':[],'R':[]};push=[];src=[]
    for j,p in enumerate(plan[:-1]):
        r=piece(p['fn']);T,v,m=p['T'],p.get('v',1.),r['n'];g=lambda t,T=T,v=v:int(round(T+t/v));src.append(f"{r['nm'][13:]} @ {T/120:.1f} s: {r['meta'].get('captura','')}")
        for it in r['items']:
            def mk(n_,it=it,m=m,T=T,v=v): G,P=it['mk'](m)[:2];x=np.clip((np.arange(n_)-T)*v,0,m-1.001);return sample(G,x),sample(P,x)+np.array([p_['dx']*.5,0,0])
            p_=dict(dx=p.get('dx',0.));q=dict(mk=(lambda n_,mk=mk,d=p.get('dx',0.):(lambda o:(o[0],o[1]-[0,0,0]))(mk(n_))),a=g(it['a']),blend=int(it['blend']/v),t=g(it['t']),hands={})
            if 'look' in it: q['look']=[(g(a),b+p.get('ly',0),c) for a,b,c in it['look']]
            if 'ov' in it: q['ov']=[(r_,ax,[(T+a/v,w) for a,w in ks]) for r_,ax,ks in it['ov']]
            if 'arms' in it: q['arms']=[(s,a,b,[(T+c/v,w) for c,w in ks],*ch) for s,a,b,ks,*ch in it['arms']]
            if 'swiv' in it: q['swiv']={s:[(T+a/v,w) for a,w in ks] for s,ks in it['swiv'].items()}
            if 'body' in it: q['body']=[(b[0],b[1],g(b[2]),g(b[3]),b[4],b[5],b[6]*p.get('F',1.)) for b in it['body']]
            if 'steps' in it: q['steps']={s:[(g(a),g(b),xy,yw) for a,b,xy,yw in st] for s,st in it['steps'].items()}
            if 'feetc' in it: q['feetc']={s:[dict(c,t0=g(c['t0']),t1=g(c['t0'])+c['t1']-c['t0'],x=c['x']+p.get('dx',0),z=c['z']+p.get('dz',0),F=c['F']*p.get('F',1.)) for c in cs] for s,cs in it['feetc'].items()}
            items.append(q)
        if r.get('push') is not None: push.append([(T+a/v,w) for a,w in r['push']])
        for s in'LR':
            for c in r['hands'][s]:
                c=dict(c);a,b=c['t0'],c['t1'];hold=b-a
                if a<0: 
                    if H_[s] and H_[s][-1].get('end'): H_[s][-1]['t1']=g(b);H_[s][-1].pop('end')
                    elif not H_[s]: c.update(t1=g(b));H_[s].append(c)
                    continue
                c['t0']=g(a);c['t1']=c['t0']+hold if hold<14 else g(b);c['x']=c['x']+p.get('dx',0)*(1 if c['kind']!='free' else 0);c['z']=c['z']+p.get('dz',0);c['F']=min(1.,c.get('F',0)*p.get('F',1.))
                if c.get('track'): c['track']=[(g(q[0]),q[1]+p.get('dx',0),q[2]+p.get('dz',0),*q[3:]) for q in c['track']];c['t0'],c['t1']=c['track'][0][0],c['track'][-1][0]
                if b>m: c['end']=True;c['t1']=n+99;c['x']+=p.get('ex',[.02,-.015,.03,0,-.02,.025][(j*2+(s=='L'))%6]);c['z']+=p.get('ez',[-.05,.03,-.02,.05,-.08,.01,-.035][(j*3+(s=='R'))%7]);c['tilt']=c.get('tilt',8)+[6,-4,9,0,-6][(j+(s=='R'))%5]
                if H_[s] and c['t0']<=H_[s][-1]['t0']: continue
                H_[s].append(c)
    # apoyos demasiado cortos o que la pieza siguiente pisa: se sacan
    for s in'LR':
        o=[]
        for c in H_[s]:
            if c['t1']-c['t0']<2: continue
            if o and c['t0']-o[-1]['t1']<8:
                if o[-1]['t1']-o[-1]['t0']>20 and c['t0']-10>o[-1]['t0']+4: o[-1]['t1']=c['t0']-10
                else: continue
            o.append(c)
        H_[s]=o;e=o[-1];e.pop('end',0);e.update(x=P0[s]['x'],z=P0[s]['z'],tilt=P0[s]['tilt'],pitch=P0[s]['pitch'],t1=n+99)
    last=piece(plan[-2]['fn'])['out'];T,v=plan[-2]['T'],plan[-2].get('v',1.);fat=plan[-1]['fat']
    ov=[('torso','x',[(a,-5.5*w) for a,w in fat])];sig=curve(fat,n);br=[(a,0) for a in(0,)]
    compose(nm,items,n,hands=H_,out=(int(T+last[0]/v),n-16),push=push or None,ov=ov,low=sig*.022,meta=dict(captura=src,plan=[(piece(p['fn'])['nm'],p['T'],p.get('v',1.)) for p in plan[:-1]],**meta))
