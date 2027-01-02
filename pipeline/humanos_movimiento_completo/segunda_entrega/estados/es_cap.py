"""captura -> esqueleto de la 01, en el lugar y con la pose de Idle como punto neutro (agente "estados").
Cada hueso recibe lo que el actor se aparto de SU propio parado (cuadros ref); los brazos cuelgan como los de ella cuando el actor los tiene colgando
y toman la direccion capturada tal cual a medida que se levantan. Los pies pisan donde pisa Idle, o dan los pasos capturados."""
import sys;sys.path.insert(0,'/home/claude/scripts');sys.path.insert(0,'/home/claude/work/V2/estados/scr')
import numpy as np
from src import Src;from es_path import path
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter1d as gf
from scipy.signal import butter,filtfilt
import h_rt;from h_rt import base,calib
B=calib();N=B.N;I=B.I;par=B.par;RH=B.RH;RR=B.RR;FU={'L':'Left','R':'Right'};hc=B.hc
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9);T_=lambda A:np.swapaxes(A,-1,-2)
ss=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(np.clip(x,0,1))
rvm=lambda v:Ro.from_rotvec(np.asarray(v)).as_matrix();lg=lambda R:Ro.from_matrix(R).as_rotvec()
def slerp(A,C,w): w=np.reshape(np.broadcast_to(w,(len(C),)),(-1,1));A=np.broadcast_to(A,C.shape);return A@rvm(lg(T_(A)@C)*w)
def gslerp(A,C,w):
    """mezcla cuadro a cuadro que no cambia de lado cuando la diferencia pasa por media vuelta"""
    s=A.shape;w=np.broadcast_to(w,(s[0],)).astype(float);v=lg((T_(A)@C).reshape(-1,3,3)).reshape(s[0],s[1],3);m=np.linalg.norm(v,axis=2,keepdims=True)
    if m.max()>2.2:
        alt=v*(1-2*np.pi/np.maximum(m,1e-6));f0=int(np.argmin(np.abs(w-.5)))
        for rg in(range(f0+1,s[0]),range(f0-1,-1,-1)):
            d=1 if rg.step>0 else -1
            for f in rg:
                k=(np.linalg.norm(alt[f]-v[f-d],axis=1)<np.linalg.norm(v[f]-v[f-d],axis=1))&(m[f,:,0]>1.5);v[f][k]=alt[f][k]
    return A@rvm((v*w[:,None,None]).reshape(-1,3)).reshape(s)
_d=np.load('/home/claude/work/M/cmp/Idle.npz');ID=dict(G=_d['G'].astype(float),H=_d['H'].astype(float));G0=ID['G'][0];H0=ID['H'][0]
DR0=G0[I['Hips']]@RR[I['Hips']].T;P0=H0[I['Hips']]-DR0@(RH[I['Hips']]-hc)
def mrot(R): return Ro.from_matrix(R).mean().as_matrix()
def frame(y,x): y=unit(y);x=unit(x-(x*y).sum(-1,keepdims=True)*y);return np.stack([x,y,np.cross(x,y)],-1)
_C={};_SALTA=set()
def load(t,ref,hz=7.,mirror=False,yaw=0.):
    k=(t,tuple(ref),hz,mirror,yaw)
    if k in _C: return _C[k]
    S=Src(path(t),heading=np.array([0,-1,0.]));l=S.J['Lth']-S.J['Rth'];a,b=(int(x*S.fps/120) for x in ref);l=l[a:b].mean(0);h=np.array([l[1],-l[0],0])
    S=Src(path(t),heading=h);f=S.fps;J={k_:v[1:] if 0 else v for k_,v in S.J.items()};R=dict(S.R)
    if S.kind=='cmu':
        for s,F in FU.items():
            q=S.G[:,S.b.i(F+'FingerBase')];p=S.G[:,S.b.i(F+'ForeArm')];L_=T_(p)@q   # la mano de CMU a veces salta: ahi queda solo la pronacion medida
            if np.degrees(np.linalg.norm(lg(T_(L_[1:-1])@L_[2:]),axis=1)).max()<20: R[s+'hand']=q
            else: _SALTA.add((t,s));R[s+'hand']=S.G[:,S.b.i(F+'Hand')]
    if yaw: q=Ro.from_euler('z',yaw,degrees=True).as_matrix();J={k_:v@q.T for k_,v in J.items()};R={k_:q@v for k_,v in R.items()}
    if mirror:
        M=np.array([-1,1,1.]);sw=lambda n:{'L':'R','R':'L'}.get(n[0],n[0])+n[1:] if n[0] in'LR' else n
        J={sw(n):v*M for n,v in J.items()};R={sw(n):v*M[None,:,None]*M[None,None,:] for n,v in R.items()}
    n=S.n;t0=np.arange(n)/f;m=int((n-1)/f*120)+1;t1=np.arange(m)/120.
    bb,aa=butter(3,hz/(f/2));lp=lambda x:filtfilt(bb,aa,x,axis=0,padlen=min(60,n-2))
    for q in J: v=lp(J[q]);J[q]=np.stack([np.interp(t1,t0,v[:,i]) for i in range(3)],1)
    for q in R:
        v=lp(R[q]);U,_,V=np.linalg.svd(v);v=U@V
        if m!=n: i=np.minimum((t1*f).astype(int),n-2);w=t1*f-i;v=slerp(v[i],v[i+1],np.clip(w,0,1))
        R[q]=v
    leg=np.median(np.linalg.norm(J['Lsh']-J['Lth'],axis=1)+np.linalg.norm(J['Lft']-J['Lsh'],axis=1))
    _C[k]=dict(J=J,R=R,n=m,leg=leg,t=t,mirror=mirror,kind=S.kind);return _C[k]
def hinge(Rp,u,f):
    c=np.cross(u,f);w=np.linalg.norm(c,axis=1);loc=np.einsum('nji,nj->ni',Rp,c);k=w>np.percentile(w,50);return unit(np.einsum('nij,j->ni',Rp,unit(loc[k].sum(0))))
def cap(t,a,b,ref,rate=1.,mirror=False,hz=7.,gain=1.,gh=None,gp=1.,aref=None,steps=False,cla=.28,yaw=0.,head_abs=0.,hang=(12,62),wr=.8,times=None,gira=1,frente=None,lim=None,libre=False):
    """cuadros a..b (a 120 Hz) de la toma t. ref: cuadros donde el actor esta parado tranquilo. gain: cuanto se aparta el tronco; gh: la cabeza; gp: la cadera; steps: da los pasos capturados"""
    # ref puede venir de otra toma del mismo actor: ('Neutral_ID',a,b)
    if isinstance(ref[0],str):
        Z=load(ref[0],ref[1:],hz,mirror);S=load(t,(a,b) if frente is None else frente,hz,mirror,yaw);r=slice(*[int(v) for v in ref[1:]])
    else: S=Z=load(t,ref,hz,mirror,yaw);r=slice(*[int(v) for v in ref])
    if aref is not None and isinstance(aref[0],str): Y=load(aref[0],aref[1:],hz,mirror);ar=slice(*[int(v) for v in aref[1:]])
    else: Y,ar=(S,slice(*[int(v) for v in aref])) if aref is not None else (Z,r)
    J,R=S['J'],S['R'];x=np.arange(0,int(round((b-a)/rate))+1)*rate+a if times is None else np.asarray(times,float);x=np.clip(x,0,S['n']-1.001);i=x.astype(int);w=x-i;n=len(x)
    at=lambda v:v[i]*(1-w)[:,None]+v[i+1]*w[:,None];atR=lambda v:slerp(v[i],v[i+1],w) if np.abs(w).max()>1e-6 else v[i]
    sc=B.leg/S['leg'];gh=gain if gh is None else gh;g=lambda D,k:rvm(lg(D)*k) if k!=1 else D
    D={q:atR(R[q])@mrot(Z['R'][q][r]).T for q in('hips','sp1','sp2','sp3','neck','neck1','head','Lth','Rth','Lft','Rft')}
    Qz=np.tile(np.eye(3),(n,1,1))
    if not steps and gira:   # el actor se acomoda girando los pies: los de ella no se mueven, asi que se descuenta el rumbo de los pies
        yq=sum(np.unwrap(np.arctan2(D[z][:,1,0],D[z][:,0,0]))/2 for z in('Lft','Rft'));yq=gf(yq,30,mode='nearest');Qz=Ro.from_euler('z',-yq[:,None]).as_matrix();D={q:Qz@v for q,v in D.items()}
    Dh,Dt,Dd=g(D['hips'],gain),g(D['sp3'],gain),g(D['head'],gh);Dn=slerp(Dt,Dd,.45);G=np.tile(G0,(n,1,1,1));put=lambda q,M:G.__setitem__((slice(None),I[q]),M@G0[I[q]])
    G[:,0]=G0[0];put('Hips',Dh);put('Spine',slerp(Dh,Dt,.30));put('Chest',slerp(Dh,Dt,.68));put('UpperChest',Dt);put('Neck',Dn);put('Head',Dd)
    for s,F in FU.items():
        sg=1. if s=='L' else -1.;ff=lambda S_:(lambda u_,f_:(lambda hx:(frame(u_,hx),frame(f_,hx)))(hinge(S_['R'][s+'ua'],u_,f_)))(S_['J'][s+'fa']-S_['J'][s+'ua'],S_['J'][s+'hand']-S_['J'][s+'fa']);u0,f0=ff(S);U,F_=Qz@atR(u0),Qz@atR(f0);uY,fY=ff(Y);uo,fo=mrot(uY[ar]),mrot(fY[ar]);iu,il,ih=(I[F+q] for q in('UpperArm','LowerArm','Hand'))
        def corr(V,o,g_):
            an=np.degrees(np.arccos(np.clip(V[:,:,1]@o[:,1],-1,1)));k=1-ss((an-hang[0])/(hang[1]-hang[0]));c=np.cross(o[:,1],g_[:,1]);z=np.linalg.norm(c);sw=c/max(z,1e-9)*np.arctan2(z,o[:,1]@g_[:,1]);T0=o.T@rvm(sw).T@g_;tw=np.arctan2(T0[0,2],T0[2,2])
            return rvm(k[:,None]*sw)@V@rvm(k[:,None]*np.array([0,tw,0])),k   # el giro sobre el propio hueso no mueve el codo
        G[:,iu],k1=corr(U,uo,G0[iu]);G[:,il],_=corr(F_,fo,G0[il])
        # the collarbone goes with the arm when the arm is raised (CMU has no collarbones)
        el=np.degrees(np.arccos(np.clip(np.einsum('ni,ni->n',G[:,iu,:,1],-Dt[:,:,2]),-1,1)));up=cla*np.maximum(el-30,0)*ss((el-30)/30);loc=np.einsum('nji,nj->ni',Dt,G[:,iu,:,1]);side=np.clip(sg*loc[:,0],-1,1);fw=np.clip(-loc[:,1],-1,1)
        put(F+'Shoulder',Dt@rvm(np.radians(np.stack([0*up,-sg*up,-sg*up*.5*np.clip(fw-side,-.5,1)],1))))
        K=T_(f0)@R[s+'hand'];Ko=mrot((T_(fY)@Y['R'][s+'hand'])[ar]);K_=atR(K)@Ko.T;qk=Ro.from_matrix(K_).as_quat();ta=np.unwrap(2*np.arctan2(qk[:,1],qk[:,3]));ta=ta-2*np.pi*np.round(np.median(ta)/(2*np.pi));sw=K_@rvm(np.outer(-ta,[0,1,0]));fl=lg(sw)*wr;tw=np.outer(ta,[0,1.,0]);m=np.linalg.norm(fl,axis=1,keepdims=True);fl=fl*np.minimum(1,np.radians(50)/np.maximum(m,1e-6));tw=np.clip(tw,-np.radians(95),np.radians(95))
        base_=G0[il].T@G0[ih];G[:,ih]=G[:,il]@rvm(fl)@rvm(tw)@base_;G[:,I[F+'LowerArmTwist']]=G[:,il]@rvm(tw*.6)@(G0[il].T@G0[I[F+'LowerArmTwist']]);G[:,I[F+'ElbowHelper']]=slerp(G[:,iu],G[:,il],.5)
        for q in range(61):
            if N[q].startswith(F) and N[q][len(F):].startswith(('Thumb','Index','Middle','Ring','Little')) or N[q]=='WeaponSocket_'+s: p=par[q];G[:,q]=G[:,p]@(G0[p].T@G0[q])
        for q in('UpperLeg','LowerLeg','KneeHelper'): put(F+q,g(D[s+'th'],gain))
    def rela(S_):
        hp=(S_['J']['Lth']+S_['J']['Rth'])/2;tm=(S_['J']['Ltoe']+S_['J']['Rtoe'])/2;fl=np.percentile(np.minimum(S_['J']['Ltoe'][:,2],S_['J']['Rtoe'][:,2]),25);return hp,tm,hp[:,2]-fl
    hp,tm,hz_=rela(S);hp0,tm0,hz0=rela(Z);out=dict(G=G,n=n,x=x,S=S,sc=sc);ft={};P=np.zeros((n,3))
    P[:,2]=(at(hz_[:,None])[:,0]-np.mean(hz0[r]))*sc
    if steps:
        hr=hp[max(int(x[0])-5,0):int(x[0])+6].mean(0);P[:,:2]=((at(hp)-hr)*sc)[:,:2];cor=0
        for s,F in FU.items():
            tb=J[s+'toe'];b0=H0[I[F+'Toes']];fc=(at(tb)-at(tb)[:8].mean(0))*sc;ft[s]=stepper(s,fc,D[s+'ft'],P);cor=cor+gf(ft[s][0][:,:2]-b0[:2]-fc[:,:2],24,axis=0,mode='nearest')/2
        v0=(at(hp)-at(tm))[:8].mean(0);v1=(hp0[r]-tm0[r]).mean(0);P[:,:2]+=(v0-v1)[:2]*sc
    else:
        v=gf(at(hp)-at(tm),6,axis=0,mode='nearest');v=np.einsum('nij,nj->ni',Qz,v);P[:,:2]=(v-(hp0[r]-tm0[r]).mean(0))[:,:2]*sc;cor=0
        for s,F in FU.items():
            ft[s]=(np.tile(H0[I[F+'Toes']],(n,1)),np.tile(np.eye(3),(n,1,1)),np.ones(n))
            if libre=='mundo':   # de rodillas: todo en el piso de la toma, con el origen donde queda parado al final
                om=tm0[r].mean(0);b=(at(J[s+'toe'])-Z['J'][s+'toe'][r].mean(0))*sc;fl=np.percentile(np.minimum(J['Ltoe'][:,2],J['Rtoe'][:,2]),25);b[:,2]=np.maximum((at(J[s+'toe'])[:,2]-fl)*sc-.004,-.005);ft[s]=(H0[I[F+'Toes']]+b,D[s+'ft'],np.zeros(n));P[:,:2]=((at(hp)-om)-(hp0[r]-tm0[r]).mean(0))[:,:2]*sc
            elif libre:   # de rodillas: cada pie va donde lo lleva la captura, respecto del punto medio de los dos
                tb=J[s+'toe'];q=np.einsum('nij,nj->ni',Qz,at(tb)-at(tm));q0=(Z['J'][s+'toe'][r]-tm0[r]).mean(0);b=(q-q0)*sc;fl=np.percentile(np.minimum(J['Ltoe'][:,2],J['Rtoe'][:,2]),25);b[:,2]=(at(tb)[:,2]-fl)*sc;b[:,2]=np.maximum(b[:,2],-.01);ft[s]=(H0[I[F+'Toes']]+b,D[s+'ft'],np.zeros(n))
    if lim: P[:,0]=lim[0]*np.tanh(P[:,0]/lim[0]);P[:,1]=lim[1]*np.tanh(P[:,1]/lim[1])
    P[:,:2]+=cor;P=P*[gp,gp,gp]+P0;out.update(P=P,ft=ft);return out
def stepper(s,fc,Df,P,thr=.14,merge=.035):
    """plants (ball of the foot still) stay exactly still; the captured path is kept in the air"""
    F=FU[s];b0=H0[I[F+'Toes']];n=len(fc);v=np.linalg.norm(np.gradient(gf(fc,4,axis=0),axis=0),axis=1)*120;st=(v<thr)
    from scipy.ndimage import binary_closing,binary_opening
    st=binary_opening(binary_closing(np.r_[np.ones(30,bool),st,np.ones(30,bool)],np.ones(9)),np.ones(15))[30:-30];e=np.diff(np.r_[0,st.astype(int),0]);iv=[list(q) for q in zip(np.where(e==1)[0],np.where(e==-1)[0]-1)]
    m=[np.median(fc[a:c+1],0) for a,c in iv];j=0
    while j<len(iv)-1:   # a wiggle of the boot is not a step
        if np.linalg.norm((m[j+1]-m[j])[:2])<merge and fc[iv[j][1]:iv[j+1][0]+1,2].max()-max(m[j][2],m[j+1][2])<.03: iv[j][1]=iv[j+1][1];m[j]=np.median(fc[iv[j][0]:iv[j][1]+1],0);del iv[j+1],m[j+1]
        else: j+=1
    yw=lambda R:np.degrees(np.arctan2(R[...,1,0],R[...,0,0]));Y=[float(yw(mrot(Df[a:c+1]))) for a,c in iv];K=len(iv);M=[b0[:2]+(q-m[0])[:2] for q in m];Y0=Y[0];Y=[y-Y0 for y in Y]
    for k in range(1,K): M[k]=M[k]-(M[-1]-b0[:2])*k/(K-1) if 0 else M[k]
    ball=np.zeros((n,3));yaw=np.zeros(n);pl=np.zeros(n);zg=fc[:,2]-np.median([q[2] for q in m])
    for k,(a,c) in enumerate(iv): ball[a:c+1,:2]=M[k];yaw[a:c+1]=Y[k];pl[a:c+1]=1
    for k in range(K-1):
        a,c=iv[k][1],iv[k+1][0];t=np.arange(a,c+1);w=ss((t-a)/max(c-a,1));e0=M[k]-fc[a,:2];e1=M[k+1]-fc[c,:2];ball[a:c+1,:2]=fc[t,:2]+e0*(1-w)[:,None]+e1*w[:,None];yaw[a:c+1]=Y[k]*(1-w)+Y[k+1]*w
    lift=gf((1-pl),3)*0+np.maximum(zg,0)*(1-pl);lift=gf(lift,3);ball[:,2]=b0[2]+lift
    # pitch of the boot: kept in the air and when the heel rises, flat when it is nearly flat
    e=Ro.from_matrix(Df).as_euler('ZXY',degrees=True);pt=e[:,1];pt=np.sign(pt)*np.maximum(np.abs(pt)-5,0)*ss((np.abs(pt)-5)/8);pt=gf(np.where(pl>0,np.maximum(pt,0),pt),4)
    return ball,Ro.from_euler('ZX',np.stack([yaw,pt],1),degrees=True).as_matrix(),pl
def idle_state(n): return dict(G=np.tile(G0,(n,1,1,1)),P=np.tile(P0,(n,1)),ft={s:(np.tile(H0[I[F+'Toes']],(n,1)),np.tile(np.eye(3),(n,1,1)),np.ones(n)) for s,F in FU.items()},n=n)
def mix(a,b,w):   # w 0 = a, 1 = b
    n=a['n'];w=np.broadcast_to(w,(n,)).astype(float);f={}
    for s in FU: f[s]=(a['ft'][s][0]*(1-w)[:,None]+b['ft'][s][0]*w[:,None],slerp(a['ft'][s][1],b['ft'][s][1],w),np.minimum(a['ft'][s][2],b['ft'][s][2]))
    return dict(G=gslerp(a['G'],b['G'],w),P=a['P']*(1-w)[:,None]+b['P']*w[:,None],ft=f,n=n)
def cut(a,i,j): return dict(G=a['G'][i:j].copy(),P=a['P'][i:j].copy(),ft={s:tuple(q[i:j].copy() for q in a['ft'][s]) for s in FU},n=len(a['G'][i:j]))
def cat(*L): return dict(G=np.concatenate([a['G'] for a in L]),P=np.concatenate([a['P'] for a in L]),ft={s:tuple(np.concatenate([a['ft'][s][q] for a in L]) for q in range(3)) for s in FU},n=sum(a['n'] for a in L))
def ends(a,e0=70,e1=70):
    n=a['n'];k=np.arange(n);w=np.minimum(ss(k/e0) if e0 else 1.,ss((n-1-k)/e1) if e1 else 1.);return mix(idle_state(n),a,w)
def loop(a,x):
    """a: cuadros -x..L. los ultimos x se funden con los x anteriores al primero -> bucle de L"""
    L=a['n']-1-x;m=cut(a,x,a['n']);p=idle_state(L+1);pre=cut(a,0,x+1);k=np.arange(L+1);w=np.zeros(L+1);w[L-x:]=ss(np.arange(x+1)/x);q=cut(m,0,L+1);
    for z in('G','P'): q[z][L-x:]=pre[z]
    for s in FU:
        for j in range(3): q['ft'][s][j][L-x:]=pre['ft'][s][j]
    return mix(m,q,w)
def breath(a,per=3.9,amp=1.,k0=0.,ir=.12):
    """respiracion hecha a mano (ninguna captura la trae): inspirar mas corto que soltar, pausa; 0 en los extremos del clip; numero entero de respiraciones"""
    n=a['n']-1;c=max(1,round(n/120/per));rg=np.random.default_rng(int(per*1000)+n);d=1+ir*rg.uniform(-1,1,c);d=d/d.sum()*n;A=1+ir*1.5*rg.uniform(-1,1,c);v=np.zeros(n+1);p=0
    for q in range(c):
        m=d[q];t=(np.arange(n+1)-p)/m;k=(t>=0)&(t<1);z=t[k];ti=.36;y=np.where(z<ti,np.sin(np.pi/2*np.clip(z/ti,0,1))**2,np.where(z<.86,(lambda e:(1-ss(e*.5+.0)*0)*(np.cos(np.pi/2*np.clip(e,0,1))**2))((z-ti)/(.86-ti)),0));v[k]=y*A[q];p+=m
    v=gf(np.r_[v[:-1]]*1.,6,mode='wrap');v=np.r_[v,v[:1]];v=v-v[0];lagv=np.r_[np.roll(v[:-1],12),0.];lagv=np.r_[lagv[:-1]-lagv[0],0];G=a['G']
    o=lambda ax,m,w_:rvm(np.radians(np.outer(w_,ax)*m*amp))
    Q={'Chest':o((1,0,0),-.9,v),'UpperChest':o((1,0,0),-1.9,lagv),'Neck':o((1,0,0),-.9,lagv),'Head':o((1,0,0),-.35,lagv)}
    for b,q in Q.items(): G[:,I[b]]=q@G[:,I[b]]
    for s,F in FU.items(): sg=1. if s=='L' else -1.;G[:,I[F+'Shoulder']]=Q['UpperChest']@o((0,-sg,.25*-sg),2.2,lagv)@G[:,I[F+'Shoulder']]
    a['resp']=c;return a
def finish(a,mano=None):
    """piernas por cinematica inversa sobre los pies, y cadena completa -> G,H"""
    G=a['G'].copy();P=a['P'].copy();n=len(G);A={};hx={}
    DR=G[:,I['Hips']]@RR[I['Hips']].T
    for s,F in FU.items():
        ball,Rf,pl=a['ft'][s];yw=np.arctan2(Rf[:,1,0],Rf[:,0,0]);flat=Ro.from_euler('z',yw[:,None]).as_matrix();lift=np.clip((ball[:,2]-H0[I[F+'Toes'],2])/.02,0,1)
        G[:,I[F+'Foot']]=Rf@G0[I[F+'Foot']];G[:,I[F+'Toes']]=slerp(flat,Rf,lift)@G0[I[F+'Toes']];A[s]=ball-np.einsum('nij,j->ni',G[:,I[F+'Foot']]@RR[I[F+'Foot']].T,RH[I[F+'Toes']]-RH[I[F+'Foot']]);hx[s]=G[:,I[F+'UpperLeg'],:,0]
    H_=np.zeros((n,61,3))
    for s,F in FU.items():
        H_[:,I[F+'Foot']]=A[s];H_[:,I[F+'Toes']]=a['ft'][s][0];c=B.clear(s,G,H_);c0=B.clear(s,G0[None],H0[None])[0];want=np.maximum(a['ft'][s][0][:,2]-H0[I[F+'Toes'],2],0)+c0;A[s][:,2]+=np.maximum(want-c,0)+np.minimum(want-c,0)*(want<c0+.001)
    # never beyond the reach of the legs
    def falta(P_,A_,DR_):   # cuadro a cuadro, sin mirar a los vecinos: las uniones siguen exactas
        q=[]
        for s,F in FU.items():
            Hp=P_+np.einsum('nij,j->ni',DR_,RH[I[F+'UpperLeg']]-hc);d=A_[s]-Hp;l=(B.LT[s]+B.LS[s])*.9955;q.append(.004*np.logaddexp(0,-(A_[s][:,2]+np.sqrt(np.maximum(l*l-(d[:,:2]**2).sum(1),1e-6))-Hp[:,2])/.004))
        return np.maximum(*q)
    f0_=falta(P0[None],{s:H0[None,I[F+'Foot']] for s,F in FU.items()},DR0[None])[0];P[:,2]-=falta(P,A,DR)-f0_
    out=dict(baja=float(a['P'][:,2].min()-P0[2]))
    for s,F in FU.items():
        q=np.array(hx[s]);Hp=P+np.einsum('nij,j->ni',DR,RH[I[F+'UpperLeg']]-hc);d=A[s]-Hp;D=np.minimum(np.linalg.norm(d,axis=1),(B.LT[s]+B.LS[s])*.9995);p,r=B.LT[s],B.LS[s];e=unit(d);X=unit(q-(q*e).sum(1,keepdims=True)*e);x=(p*p-r*r+D*D)/(2*D);h=np.sqrt(np.maximum(p*p-x*x,0));fw=np.cross(X,e);kn=Hp+e*x[:,None]+fw*h[:,None];an=Hp+e*D[:,None]
        fr=lambda y:(lambda y:np.stack([X,y,np.cross(X,y)],-1))(unit(y));G[:,I[F+'UpperLeg']]=fr(kn-Hp);G[:,I[F+'LowerLeg']]=fr(an-kn);G[:,I[F+'KneeHelper']]=slerp(G[:,I[F+'UpperLeg']],G[:,I[F+'LowerLeg']],.5)
    H=B.fk(G,np.zeros((n,3)),P-np.einsum('nij,j->ni',DR,hc-RH[I['Hips']]));return G,H,out
def save(f,G,H,**k): np.savez(f,names=N,G=G.astype(np.float32),H=H,TV=np.zeros(3),travel=0.,fps=120.,**k)
FING=('Thumb','Index','Middle','Ring','Little')
def dedos(a,sem=1,amp=5.,abre=0.,indice=None):
    """a mano: los dedos no quedan congelados (variacion lenta, distinta por dedo, 0 en los extremos); abre: grados que se abre la mano cuando el antebrazo se levanta; indice=(lado,a,b) estira el indice y cierra el resto"""
    G=a['G'];n=len(G);rg=np.random.default_rng(sem);k=np.arange(n);win=ss(k/40)*ss((n-1-k)/40)
    for s,F in FU.items():
        com=gf(rg.normal(size=n+800),70)[400:400+n];el=np.degrees(np.arccos(np.clip(-G[:,I[F+'LowerArm'],2,1],-1,1)));up=gf(ss((el-35)/45),8,mode='nearest')*win;L={}
        for q in range(61):
            if N[q].startswith(F) and N[q][len(F):].startswith(FING): L[q]=T_(G[:,par[q]])@G[:,q]
        for j,f in enumerate(FING):
            own=gf(rg.normal(size=n+800),55)[400:400+n];c=(com/com.std()*.7+own/own.std()*.6)*amp*win*(.4 if f=='Thumb' else 1.)-abre*up*(.5 if f=='Thumb' else 1.)
            if indice and indice[0]==s: w=ss((k-indice[1])/25)*ss((indice[2]-k)/25);c=c*(1-w)+w*(-30. if f=='Index' else 8. if f=='Thumb' else 38.)
            for q in L:
                if N[q][len(F):].startswith(f): L[q]=L[q]@rvm(np.radians(np.stack([-c*(.8 if 'Distal' in N[q] else 1.),0*c,0*c],1)))
        for q in L: G[:,q]=G[:,par[q]]@L[q]
    return a
