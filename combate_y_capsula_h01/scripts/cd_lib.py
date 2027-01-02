"""capsula, desesperada: motor. Cuerpo = captura encadenada; pies clavados; manos, pies, codo, hombro, rodilla y frente frenan en el vidrio curvo.
Ejes del clip: el Root arranca en (0,0) mirando a -Y; el centro de la capsula esta en CEN."""
from pk_build import *
from scipy.ndimage import maximum_filter1d
CD=W+'CD/'
# ---- MEDIDAS DE LA CAPSULA (regenerar si cambian)
RAD=1.00          # radio interior
DIST=.48          # Root en VIDRIO = (0,-DIST)
SKIN=.0015        # luz piel-vidrio en un contacto
ALT=2.30
class Cen: c=np.array([0.,DIST])
def rad(p): return np.hypot(p[...,0]-Cen.c[0],p[...,1]-Cen.c[1])
def outn(x,back=False):
    """normal hacia afuera y punto del vidrio a la altura lateral x (m, izquierda +)"""
    s=x/RAD;c=np.sqrt(1-s*s)*(1 if back else -1);n=np.array([s,c,0.]);return n,np.r_[Cen.c,0]+n*RAD
# ---- piel rapida: seis huesos por vertice
K6=6;_ix=np.argsort(-SW,1)[:,:K6];_w=np.take_along_axis(SW,_ix,1);_w=_w/_w.sum(1,keepdims=True)
_loc=np.einsum('pkij,pkj->pki',tr(RR)[_ix],V[:,None]-RH[_ix])       # vertice en ejes del hueso
def sk(G,H,q):
    o=np.zeros((len(G),len(q),3))
    for k in range(K6): i=_ix[q,k];o+=_w[q,k][None,:,None]*(np.einsum('npij,pj->npi',G[:,i],_loc[q,k])+H[:,i])
    return o
grp=lambda f:SW[:,[i for i,b in enumerate(N) if f(b)]].sum(1)
HANDV={s:np.where(grp(lambda b:b.startswith(F) and any(k in b for k in('Hand','Thumb','Index','Middle','Ring','Little')))>.97)[0] for s,F in full.items()}
FORE={s:np.where(grp(lambda b:b in(F+'LowerArm',F+'LowerArmTwist',F+'ElbowHelper'))>.6)[0][::3] for s,F in full.items()}
ELB={s:np.where((grp(lambda b:b in(F+'LowerArm',F+'LowerArmTwist',F+'ElbowHelper',F+'UpperArm'))>.95)&(np.linalg.norm(V-hd(F+'LowerArm'),axis=1)<.14))[0] for s,F in full.items()}
SHO={s:np.where((grp(lambda b:b in(F+'UpperArm',F+'Shoulder','UpperChest',F+'ElbowHelper',F+'LowerArm'))>.9)&(np.linalg.norm(V-hd(F+'UpperArm'),axis=1)<.27))[0] for s,F in full.items()}
KNE={s:np.where((grp(lambda b:b in(F+'UpperLeg',F+'LowerLeg',F+'KneeHelper'))>.95)&(np.linalg.norm(V-hd(F+'LowerLeg'),axis=1)<.13))[0] for s,F in full.items()}
FOOV={s:np.where(grp(lambda b:b in(F+'Foot',F+'Toes'))>.97)[0] for s,F in full.items()}
HEAD=np.where(SW[:,I['Head']]>.6)[0]
TRUNK=np.where(grp(lambda b:b in('Hips','Spine','Chest','UpperChest','Neck','Head','LeftShoulder','RightShoulder','LeftUpperArm','RightUpperArm'))>.9)[0][::6]
LEGV=np.where(grp(lambda b:any(k in b for k in('UpperLeg','LowerLeg','Knee')))>.9)[0][::5]
BODYV=np.r_[TRUNK,LEGV]
# ---- formas de la mano
STR=np.stack([RR[par[i]].T@RR[i] if i in FING else IL[i] for i in range(len(N))])       # dedos rectos, como en la T
def flat(ext=0.,spread=5.):
    L=STR.copy()
    for i in FING:
        b=N[i];sg=1 if b.startswith('Left') else -1
        if 'Thumb' in b:
            if 'Proximal' in b: L[i]=L[i]@eu('z',sg*-6.)
            continue
        if 'Proximal' in b: k=dict(Index=1.,Middle=.25,Ring=-.5,Little=-1.35)[next(q for q in('Index','Middle','Ring','Little') if q in b)];L[i]=L[i]@eu('z',sg*k*spread)
        L[i]=L[i]@eu('x',ext*(1. if 'Proximal' in b else .35))
    return L
PALMA=flat();SHAPE=dict(palm=PALMA,ham=FIST,knu=FIST,rel=IL,slide=flat(-4,7),claw=flat(-22,8))
def fk_hand(s,L):
    """piel y nudillo medio de la mano con los dedos L, muneca en el origen, ejes del hueso de la mano"""
    F=full[s];h=I[F+'Hand'];G=np.tile(np.eye(3),(1,len(N),1,1));H=np.zeros((1,len(N),3));
    for i in FING:
        if not N[i].startswith(F): continue
        p=par[i];G[0,i]=G[0,p]@L[i];H[0,i]=H[0,p]+G[0,p]@(RR[p].T@(RH[i]-RH[p]))
    return sk(G,H,HANDV[s])[0],H[0,I[F+'MiddleProximal']]
HC={k:{s:fk_hand(s,SHAPE[k]) for s in'LR'} for k in SHAPE}
DEF=dict(palm=dict(pitch=84,tilt=8),slide=dict(pitch=84,tilt=10),ham=dict(pitch=52,tilt=-14),knu=dict(pitch=4,tilt=0),claw=dict(pitch=80,tilt=8))
def handrot(s,kind,x,pitch=None,tilt=None,roll=0.,back=False):
    """orientacion de la mano en el contacto. pitch: cuanto se levantan los dedos respecto de la normal; tilt: hacia afuera (+) en el plano del vidrio; roll: giro sobre el eje de los dedos"""
    d=DEF[kind];pitch=d['pitch'] if pitch is None else pitch;tilt=d['tilt'] if tilt is None else tilt;n,_=outn(x,back);sg=1 if s=='L' else -1
    if back: sg=-sg
    up=np.array([0,0,1.]);la=np.cross(up,n)*-1;la=la*np.sign(la[0] or 1)      # hacia +X
    t=np.radians(tilt);p=np.radians(pitch);u=up*np.cos(t)+la*sg*np.sin(t);f=n*np.cos(p)+u*np.sin(p)
    fr=np.array([1. if s=='L' else -1.,0,0]);q=np.array([0,0,-1.]) if kind in('palm','slide','claw') else np.array([0,1.,0])      # lado de la mano que toca: palma o canto
    if kind=='knu': c=-up
    else: c=n
    c=c-(c@f)*f;c/=np.linalg.norm(c);A=np.stack([fr,q,np.cross(fr,q)],1);B=np.stack([f,c,np.cross(f,c)],1);D=Ro.from_rotvec(f*np.radians(roll)*(1 if s=='L' else -1)).as_matrix()@B@A.T
    return D@RR[I[full[s]+'Hand']]
def place(Yr,m,x,z,back=False,skin=SKIN):
    """muneca tal que la pieza Yr (relativa) toca el vidrio con su punto m en (x,z)"""
    n,g=outn(x,back);g=g+[0,0,z];W_=g-m;W_=W_-n*((W_+m-g)@n)
    for _ in range(12): W_=W_-n*(rad(W_+Yr).max()-(RAD-skin))
    return W_
def handgoal(s,c):
    k=c['kind'];R_=handrot(s,k,c['x'],c.get('pitch'),c.get('tilt'),c.get('roll',0),c.get('back',False));Y,m=HC[k][s];return place(Y@R_.T,R_@m,c['x'],c['z'],c.get('back',False)),R_
FTY={s:(V[FOOV[s]]-hd(F+'Foot')) for s,F in full.items()}
def footgoal(s,c):
    """planta (sole) o talon/canto (heel): la planta mira al vidrio, la punta hacia arriba girada tilt hacia afuera; pitch<90 = pega primero el talon"""
    n,_=outn(c['x'],c.get('back',False));up=np.array([0,0,1.]);la=np.cross(up,n)*-1;la=la*np.sign(la[0] or 1);sg=1 if s=='L' else -1;t=np.radians(c.get('tilt',8.));u=up*np.cos(t)+la*sg*np.sin(t);e=np.radians(c.get('heel',8.));toe=u*np.cos(e)-n*np.sin(e);so=n*np.cos(e)+u*np.sin(e)
    A=np.stack([[0,-1.,0],[0,0,-1.],np.cross([0,-1.,0],[0,0,-1.])],1);B=np.stack([toe,so,np.cross(toe,so)],1);D=B@A.T;Y=FTY[s]@D.T;return place(Y,D@(BALL[s]*.45+np.array([0,0,0.])),c['x'],c['z'],c.get('back',False)),D@RR[I[full[s]+'Foot']]
# ---- camino de una mano o un pie: captura lejos del vidrio, exacto en el contacto, rebote
def lerpR(A,B,w): return sl(A,B,w)
def path(cap,capR,cs,goal):
    """cs ordenados por t0: dict(t0,t1,na,nb,reb). devuelve posicion, rotacion y peso de contacto"""
    n=len(cap);f=np.arange(n,dtype=float);Pp=cap.copy();Rr=capR.copy();hit=np.zeros(n);g=[goal(c) if c['kind']!='free' else (cap[int(np.clip((c['t0']+c['t1'])//2,0,n-1))],capR[int(np.clip((c['t0']+c['t1'])//2,0,n-1))]) for c in cs];off=np.zeros((n,3));w0=np.zeros(n);rebo=np.zeros((n,3));dd=[]
    for j,(c,(p,R_)) in enumerate(zip(cs,g)):
        t0,t1=c['t0'],c['t1'];a=max(t0,0);b=min(t1,n-1);na,nb=c.get('na',16),c.get('nb',20);pr=cs[j-1]['t1'] if j else -10**6;nx=cs[j+1]['t0'] if j+1<len(cs) else 10**6
        na=min(na,t0-pr);nb=min(nb,nx-t1)
        wa=np.where(f<=t0,smooth5((f-(t0-na))/na),0);wb=np.where(f>=t1,1-smooth5((f-t1)/nb),0);m=(f>=t0)&(f<=t1)
        d=p-cap[a];dd.append((d,p-cap[b]))
        if t1<n-1 and c['kind']!='free': n_=outn(c['x'],c.get('back',False))[0];x=np.maximum(f-t1,0);rb=c.get('reb',.022*c.get('F',0)/.7)*(x/5)*np.exp(1-x/5)*(1-smooth5((f-t1)/max(nb,8)));rebo-=np.outer(rb*(f>t1),n_)
        fr=c['kind']=='free';tk=c.get('track')
        if fr: dd[-1]=(np.zeros(3),np.zeros(3));off[m]=0;hit[m]=-1;c['_r']=None;continue
        if tk:
            mi=np.where(m)[0];X=PchipInterpolator([q[0] for q in tk],[q[1] for q in tk])(mi);Z=PchipInterpolator([q[0] for q in tk],[q[2] for q in tk])(mi);TI=PchipInterpolator([q[0] for q in tk],[q[3] if len(q)>3 else c.get('tilt',10) for q in tk])(mi);Q_=[goal(dict(c,x=float(x_),z=float(z_),tilt=float(t_))) for x_,z_,t_ in zip(X,Z,TI)];pp=np.stack([q[0] for q in Q_]);RT=np.stack([q[1] for q in Q_]);off[m]=pp-cap[m];hit[m]=1;dd[-1]=(pp[0]-cap[a],pp[-1]-cap[b]);c['_rt']=(mi,RT)
            va=0;nr=min(max(na,c.get('nr',22)),t0-pr);nq=min(max(nb,c.get('nr',22)),nx-t1);c['_r']=(R_,a,b,nr,nq);continue
        off[m]=p-cap[m];hit[m]=1
        va=Ro.from_matrix(tr(capR[a])@R_).as_rotvec();vb=Ro.from_matrix(tr(capR[b])@R_).as_rotvec();nr=min(max(na,c.get('nr',22)),t0-pr);nq=min(max(nb,c.get('nr',22)),nx-t1)
        c['_r']=(R_,a,b,nr,nq)
    # entre dos contactos el corrimiento pasa de uno al otro apenas suelta: la llegada tiene la velocidad de la captura
    for j in range(len(cs)+1):
        A_=dd[j-1][1] if j else np.zeros(3);B_=dd[j][0] if j<len(cs) else np.zeros(3);t1=cs[j-1]['t1'] if j else -1;t0=cs[j]['t0'] if j<len(cs) else n
        if t0<=0 or t1>=n-1: continue
        if j==0: na=cs[0].get('na',16);w=smooth5((f-(t0-na))/na)
        else: w=smooth5((f-t1)/max(1,t0-t1 if t0-t1<40 else min(t0-t1-14,62)))
        k=(f>t1)&(f<t0)&(hit==0);off[k]=(A_*(1-w)[:,None]+B_*w[:,None]+rebo)[k]
    Pp=cap+off
    for j,c in enumerate(cs):                    # desvio a mano del viaje previo a un contacto
        if 'via' in c: t1=max(cs[j-1]['t1'],0) if j else 0;k=(f>t1)&(f<c['t0']);u=(f[k]-t1)/(c['t0']-t1);Pp[k]+=(np.sin(np.pi*np.clip(u/c.get('vu',1.),0,1))**2)[:,None]*np.array(c['via'])
    for A_,B_,(ga,_),(gb,_2) in zip(cs,cs[1:],g,g[1:]):        # hueco corto entre dos apoyos: la mano se despega y vuelve, sin el viaje de la captura
        t1,t0=A_['t1'],B_['t0'];be=float(np.clip((52-(t0-t1))/20,0,1))
        if be<=0 or 'free' in(A_['kind'],B_['kind']) or 'heel' in A_ or t1<0: continue
        k=(f>t1)&(f<t0);u=(f[k]-t1)/(t0-t1);n_=outn((A_['x']+B_['x'])/2,A_.get('back',False))[0];pa,pb=(Pp[int(t1)],Pp[int(t0)]);dp=B_.get('pull',.07+.10*(t0-t1)/40);arc_=dp*(u/.62)**1.3*np.where(u<.62,1,0)*(2.3-1.3*(u/.62)**1.0)/1.0+dp*np.where(u>=.62,1-(np.maximum(u-.62,0)/.38)**1.8,0);arc_=gf(arc_,1.2,mode='nearest')*np.minimum(1,np.minimum(f[k]-t1,t0-f[k])/2.);X=pa+(pb-pa)*smooth5(u/.8)[:,None]-arc_[:,None]*n_;Pp[k]=Pp[k]*(1-be)+X*be
    fl=np.zeros(n);Q=Rr.copy();W_=np.zeros(n)          # orientacion: hacia la del contacto antes de llegar, y de vuelta despues; en huecos cortos no vuelve del todo
    for j,c in enumerate(cs):
        if c['_r'] is None: continue
        R_,a,b,nr,nq=c['_r'];pr=cs[j-1]['t1'] if j else -10**6;nx=cs[j+1]['t0'] if j+1<len(cs) else 10**6
        w0=max(0,.8-(c['t0']-pr)/110.);w1=max(0,.8-(nx-c['t1'])/110.);mid0=(pr+c['t0'])/2;mid1=(nx+c['t1'])/2
        w=np.where(f<c['t0'],np.maximum(smooth5((f-(c['t0']-nr))/(nr*.8)),w0*smooth5((f-pr)/max(c['t0']-pr,1)/.6)),np.where(f>c['t1'],np.maximum(1-smooth5((f-c['t1'])/nq),w1*(1-smooth5((f-c['t1'])/max(nx-c['t1'],1)/.6))),1.));k=w>1e-4;RT=np.broadcast_to(R_,Rr.shape).copy()
        if '_rt' in c: mi,Rq=c['_rt'];RT[mi]=Rq;RT[:mi[0]]=Rq[0];RT[mi[-1]+1:]=Rq[-1]
        c['_q']=(RT,w)
        Rr[k]=sl(Rr[k],RT[k],w[k])
    return Pp,Rr,np.maximum(hit,0)
def fingercurve(s,cs,n,base=None):
    """forma de los dedos en el tiempo, por contactos; los dedos llegan un instante despues que la palma"""
    f=np.arange(n,dtype=float);B_=np.tile(IL,(n,1,1,1)) if base is None else base.copy();q=[i for i in FING if N[i].startswith(full[s])]
    for j,c in enumerate(cs):
        pr=cs[j-1]['t1'] if j else -10**6;nx=cs[j+1]['t0'] if j+1<len(cs) else 10**6;S_=SHAPE[c.get('sh',{'free':'rel'}.get(c['kind'],c['kind']))];lead=min(c.get('lead',26),max(t_:=c['t0']-pr,1));
        same=j+1<len(cs) and cs[j+1]['kind']==c['kind'] and nx-c['t1']<90
        w=np.where(f<c['t0'],smooth5((f-(c['t0']-lead))/(lead*.75)),np.where(f>c['t1'],1-(.3 if same else 1)*smooth5((f-c['t1']-2)/(30 if same else 34)),1.))
        k=w>0
        for i in q: B_[k,i]=sl(B_[k,i],np.broadcast_to(S_[i],(int(k.sum()),3,3)).copy(),w[k])
        if c['kind'] in('palm','claw') and c['t0']>0:       # latigazo
            e=-c.get('whip',16.)*np.where(f<c['t0'],smooth5((f-c['t0']+12)/9),np.exp(-((f-c['t0'])/2.2)**2));e=np.where(np.abs(e)<.05,0,e)
            for i in q:
                if 'Thumb' not in N[i]: B_[:,i]=B_[:,i]@eu('x',e*(-1)*(1. if 'Proximal' in N[i] else .25))
    return B_
LA_=np.linalg.norm(hd('LeftLowerArm')-hd('LeftUpperArm'));LB_=np.linalg.norm(hd('LeftHand')-hd('LeftLowerArm'))
def armik(G,P,s,Wt,Rh,w=None,swiv=0.,clav=24.,hw=0.):
    """hombro -> muneca en Wt. El codo queda en el plano de la captura girado swiv grados (+ = codo hacia afuera/arriba). Devuelve G y lo que falto (m)"""
    F=full[s];G=G.copy();H=FK(G,P,P*0);u,l,h,c=I[F+'UpperArm'],I[F+'LowerArm'],I[F+'Hand'],I[F+'Shoulder'];n=len(G);mx=.992*(LA_+LB_)
    for _ in range(2):                              # si no llega, adelanta el hombro
        S_=H[:,u];d=Wt-S_;L_=np.linalg.norm(d,axis=1);ex=np.clip((L_-.93*(LA_+LB_))/.05,0,1);a=S_-H[:,c];ax=np.cross(a,d);ax/=np.maximum(np.linalg.norm(ax,axis=1,keepdims=True),1e-6);R_=eqrot(ax,np.radians(clav)*.5*gf(ex,3,mode='nearest'))
        for i in SUB[F+'Shoulder']: G[:,i]=R_@G[:,i]
        H=FK(G,P,P*0)
    S_=H[:,u];E0=H[:,l];W0=H[:,h];d=Wt-S_;L_=np.linalg.norm(d,axis=1);falta=np.maximum(L_-mx,0);Lc=np.clip(L_,.10,mx);dn=d/L_[:,None]
    e=E0-S_;d0=W0-S_;pe=e-(e*unit(d0)).sum(1,keepdims=True)*unit(d0);pe=np.einsum('nij,nj->ni',arc(d0,d),pe)
    bk_=np.sign(-G[:,1,1,2]+1e-9) if False else 1.;yh=gf(np.einsum('nij,j->ni',G[:,I['UpperChest']]@RR[I['UpperChest']].T,np.array([.75 if s=='L' else -.75,.35,-1.])),4,axis=0,mode='nearest');hint=yh;hint=hint-(hint*dn).sum(1,keepdims=True)*dn;k=(np.clip(np.linalg.norm(pe,axis=1)/.05,0,1)*smooth5(((unit(d0)*dn).sum(1)+.5)/.8))[:,None];hw=np.broadcast_to(hw,(n,))[:,None];pe=unit(unit(pe+1e-9)*k*(1-hw)+unit(hint)*((1-k)*.8+hw)+1e-9);pe=gf(pe,3.5,axis=0,mode='nearest');pe=unit(pe-(pe*dn).sum(1,keepdims=True)*dn+1e-9)
    sg=1 if s=='L' else -1;pe=np.einsum('nij,nj->ni',eqrot(dn,np.radians(np.broadcast_to(swiv,(n,)))*sg),pe)
    ca=(LA_**2+Lc**2-LB_**2)/(2*LA_*Lc);ca=np.clip(ca,-1,1);E=S_+dn*(LA_*ca)[:,None]+pe*(LA_*np.sqrt(1-ca**2))[:,None];Wn=S_+dn*Lc[:,None]
    uv,fv=unit(E-S_),unit(Wn-E);hx=np.cross(uv,fv);m=np.linalg.norm(hx,axis=1);x0=np.einsum('nij,nj->ni',arc(G[:,u,:,1],uv),G[:,u,:,0]);hx=hx/np.maximum(m,1e-6)[:,None];kk=smooth5((np.degrees(np.arcsin(np.clip(m,0,1)))-13)/20)[:,None];hx=hx*kk+x0*(1-kk);hx=gf(hx,2.5,axis=0,mode='nearest');hx=unit(hx-(hx*uv).sum(1,keepdims=True)*uv+1e-9)
    G[:,u]=frame(uv,hx);G[:,l]=frame(fv,hx);G[:,h]=Rh;return G,falta
def jolt(n,t0,a,tau=7.,om=.42,rise=1.5):
    x=np.arange(n)-t0;return a*np.where(x>0,np.exp(-x/tau)*np.sin(om*x)/.62*(1-np.exp(-x/rise)),0)
