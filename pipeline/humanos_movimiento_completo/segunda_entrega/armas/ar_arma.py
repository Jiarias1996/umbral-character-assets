"""each human's own way of holding, aiming, firing and reloading, on the skeleton of humano 01 (arma.py and arma_actions.py with settings of his own), before h_arm takes it to his body.
Steps and travel are the captured ones; only the two feet of the standing aim are set apart (a step while raising, and back while lowering)."""
from ar_gait import *
import copy,json
import arma_actions as AA
from arma_actions import prog,ual,RH_,LH_,fing,inhand,zero,lhand_w,OPEN,HOLD
from arma import lhand,SUP,FORE,GR,TRIG,REL,Base,SOCK,sl,blend,mid,lefthand,handof,sockof,Rz,E,pose,ENDS,RUNW,CY,NOAIM
from scipy.interpolate import PchipInterpolator
import inspect
_src=inspect.getsource(arma.pose)
for _a,_b in(("need=np.clip(D-lim,0,.09)","need=.012*np.logaddexp(0,(D-lim)/.012);need=.09*np.tanh(need/.09)"),("D=np.minimum(D,(a+c)*.9985)","D=(a+c)*.998-.006*np.logaddexp(0,((a+c)*.998-D)/.006)")): assert _a in _src;_src=_src.replace(_a,_b)
exec(_src,arma.__dict__);pose=arma.pose
EYE0=np.array([0.,-.0473,1.5885]);CFG0=copy.deepcopy(arma.cfg);LV=('Pistol_Low','Pistol_Aim','Shotgun_Low','Shotgun_Aim')
class Roll(dict):
    files=property(lambda s:list(s))
class P_:   # the human being made
    mk=None;feet=None;store={}
def load(n):
    """clips as arma.py asks for them: with this human's upper body while the weapon is low, with the capture's while aiming (only the height of the feet)"""
    k=(P_.aim,n)
    if k in P_.store: return P_.store[k]
    b,f=(n.split('@')+['0'])[:2];f=int(f)
    if f:
        d=load(b);L=len(d['G'])-1;TV=np.array(d['TV']) if 'TV' in d else np.array([0,-float(d['travel']),0]);q=np.arange(f,f+L+1);o=Roll(G=d['G'][q%L],H=d['H'][q%L]+(q//L)[:,None,None]*TV-TV*f/L,TV=TV,travel=d['travel'],fps=d['fps'])
    else:
        mk=P_.mk and dict(P_.mk);
        if mk and P_.aim: mk.update(gira=None,walk=[],run=[],elb=0,out=0,relb=0,rout=0)
        o=Roll(layer(b,mk))
    P_.store[k]=o;return o
arma.load=load
# ---- the feet of the standing aim
def swings(G,H):
    """per foot: frames where it leaves and lands for the first and last time"""
    B=rbase();o={}
    for k in'LR':
        c=B.clear(k,G,H);air=np.r_[False,c>.006,False];a=np.where(~air[:-1]&air[1:])[0];z=np.where(air[:-1]&~air[1:])[0]-1;q=[(int(i),int(j)) for i,j in zip(a,z) if j-i>12 and c[i:j+1].max()>.014]
        if not q: v=np.r_[0,np.linalg.norm(np.diff(H[:,I[FULL[k]+'Toes'],:2],axis=0),axis=1)*120];m=np.where(v>.12)[0];q=[(int(m.min()),int(m.max()))]
        o[k]=q
    return o
def plant(b,ft,kind):
    """kind: 'quieto' (all along), 'sale' (from standing), 'llega' (to standing), 'gira' (both), 'sube', 'baja' (raise, lower: one step)"""
    if not ft: return b
    n=b.L;G=np.array(b.G,float);H=np.array(b.H,float);Z=G[:,0]@RR[0].T;sg={'L':1.,'R':-1.};t=np.arange(n);S=swings(G,H) if kind in('sale','llega','gira') else {};old=G.copy();oldH=H.copy();A={};W={};B=rbase();lf={}
    for k,F in FULL.items():
        fx,fy,yaw=ft[k];off=np.array([sg[k]*fx,-fy,0.]);one=np.ones(n);a=Z[0]@off;z=Z[-1]@off;lz=np.zeros(n);yw=one*yaw
        if kind=='quieto': d=np.einsum('nij,j->ni',Z,off);w=one
        elif kind in('sube','baja'):
            # the left foot steps, the right one turns on its ball
            x=t/(n-1);x=x if kind=='sube' else 1-x;w=smooth((x-.04)/.72) if k=='L' else smooth((x-.35)/.5);d=off[None]*w[:,None];lz=(.030*np.sin(np.pi*w)**2*min(1,abs(fy)/.08)) if k=='L' else .006*np.sin(np.pi*w)**2;yw=yaw*w
        else:
            q=S[k];assert q,(b.n,kind,k,'el pie no se levanta')
            if kind=='sale': i,j=q[0];w=1-smooth((t-i)/max(j-i,1));d=a[None]*w[:,None];yw=yaw*w
            elif kind=='llega': i,j=q[-1];w=smooth((t-i)/max(j-i,1));d=z[None]*w[:,None];yw=yaw*w
            else: i,j=max(q,key=lambda p:p[1]-p[0]);w=smooth((t-i)/max(j-i,1));d=a[None]*(1-w)[:,None]+z[None]*w[:,None];w=one
        W[k]=w;ball=oldH[:,I[F+'Toes']];R=arma.E('z',0)[None]@Ro.from_euler('z',(sg[k]*yw)[:,None],degrees=True).as_matrix()
        for bn in('Foot','Toes'): G[:,I[F+bn]]=R@G[:,I[F+bn]]
        A[k]=ball+d+np.c_[lz*0,lz*0,lz]+np.einsum('nij,nj->ni',R,oldH[:,I[F+'Foot']]-ball)
        c=B.clear(k,G,np.where(np.arange(len(N))[None,:,None]==I[F+'Foot'],A[k][:,None],np.where(np.arange(len(N))[None,:,None]==I[F+'Toes'],(ball+d+np.c_[lz*0,lz*0,lz])[:,None],H)))
    w=gf((W['L']+W['R'])/2,7,mode='nearest');e0,e1=(W['L'][0]+W['R'][0])/2-w[0],(W['L'][-1]+W['R'][-1])/2-w[-1];w=w+e0*np.exp(-.5*(t/10)**2)+e1*np.exp(-.5*((n-1-t)/10)**2)
    if kind in('sube','baja'): x=t/(n-1);x=x if kind=='sube' else 1-x;w=smooth((x-.05)/.8)
    if kind in('sale','llega'): w=W['L'];
    px,py,pz,pyaw=ft['P'];DR=G[:,I['Hips']]@RR[I['Hips']].T;C=C_();P=H[:,I['Hips']]-np.einsum('nij,j->ni',DR,RH[I['Hips']]-C.hc);Zw=Z
    if kind=='gira': x=smooth(t/(n-1))[:,None];Zw=Z
    P=P+np.einsum('nij,nj->ni',Zw,np.c_[px*w,-py*w,-pz*w]);Q=Ro.from_euler('z',(pyaw*w)[:,None],degrees=True).as_matrix();G[:,I['Hips']]=Q@G[:,I['Hips']];DR=Q@DR
    for k,F in FULL.items(): leg0=G[:,I[F+'UpperLeg'],:,0].copy();G[:,I[F+'UpperLeg']]=Ro.from_euler('z',(sg[k]*ft[k][2]*.6*W[k]+pyaw*w*.3)[:,None],degrees=True).as_matrix()@G[:,I[F+'UpperLeg']];leg(G,DR,P,A[k],F,np.linalg.norm(oldH[:,I[F+'Foot']]-oldH[:,I[F+'UpperLeg']],axis=1))
    H2=H.copy();H2[:,I['Hips']]=P+np.einsum('nij,j->ni',DR,RH[I['Hips']]-C.hc);b.G=G;b.H=B.fk(G,H[:,0],H2[:,I['Hips']]);b.pies=S;return b
KIND={}
def kind_of(n):
    if n=='Idle': return 'quieto'
    if n not in ENDS: return None
    a,z=(e.split('@')[0]=='Idle' for e in ENDS[n]);return 'gira' if a and z else 'sale' if a else 'llega' if z else None
ENDS.setdefault('Walk_Back_Start',('Idle','Walk_Back'));ENDS.setdefault('Walk_Back_Stop',('Walk_Back','Idle'))
def variant(n,w):
    P_.aim=w.endswith('Aim');b=Base(n,{})
    if P_.aim and kind_of(n): b=plant(b,P_.feet[w.split('_')[0]],kind_of(n))
    o=arma.stance(b,w)
    if w+'_Run' in arma.cfg and n in RUNW: o=blend(o,arma.stance(b,w+'_Run'),RUNW[n](np.arange(b.L)/(b.L-1)))
    return (b,*pose(b,o))
# ---- the sights: eye over the weapon exactly as humano 01 has it, whatever the lean or the bend of the arms
def eye_off(w):
    b,G,H,_=variant_idle0(w);hd=I['Head'];e=H[0,hd]+G[0,hd]@RR[hd].T@(EYE0-RH[hd]);s=I['WeaponSocket_R'];R=G[0,s];fw=G[0,hd]@RR[hd].T@np.array([0,-1.,0]);return R.T@(e-H[0,s]),R.T@fw
def variant_idle0(w):
    P_.aim=True;b=copy.copy(Base('Idle',{}));
    for q in('G','H','T0','Hp','yt','yp','lt','lp','zt','lz','root'): setattr(b,q,np.array(getattr(b,q)[:2]))
    b.L=2;b=plant(b,P_.feet[w.split('_')[0]],'quieto');return (b,*pose(b,arma.stance(b,w)))
def zero_sights(mp=(None,None),ms=(None,None)):
    from scipy.optimize import least_squares
    c=arma.cfg['Pistol_Aim'];t=[REF['Pistol_Aim'][0].copy(),REF['Pistol_Aim'][1]]
    for i,v in zip((0,2),mp): t[0][i]=t[0][i] if v is None else v
    tp=t[0]
    for _ in range(4): d,_f=eye_off('Pistol_Aim');q=d-t[0];c['at']=[c['at'][0]+q[0]*-1*-1 if 0 else c['at'][0]-q[0],c['at'][1],c['at'][2]+q[2]]   # weapon frame: x right (= -X of the body), z up
    c=arma.cfg['Shotgun_Aim'];t=[REF['Shotgun_Aim'][0].copy(),REF['Shotgun_Aim'][1]]
    for i,v in zip((0,2),ms): t[0][i]=t[0][i] if v is None else v;h0=list(c['head']);n0=c['neck']
    def f(x):
        c['neck'],c['head']=n0+x[0],[h0[0]+x[1],h0[1]+x[2],h0[2]+x[3]];d,g=eye_off('Shotgun_Aim');return np.r_[(d-t[0])[[0,2]]*1000/2,(g-t[1])*60,np.array(x)*.05]
    r=least_squares(f,np.zeros(4),diff_step=1e-3);f(r.x);d,g=eye_off('Shotgun_Aim');e,_f=eye_off('Pistol_Aim');return dict(pistola_mm=np.round((e-tp)*1000,1).tolist(),escopeta_mm=np.round((d-t[0])*1000,1).tolist(),cuello=round(float(c['neck']),1),cabeza=np.round(c['head'],1).tolist())
NOF={'L':(0,0,0),'R':(0,0,0),'P':(0,0,0,0)}
def setup(mk,cf,feet):
    """start a human: gait manner, changes to the stances, feet"""
    P_.mk,P_.feet,P_.store=mk,feet,{};arma.cfg.clear();arma.cfg.update(copy.deepcopy(CFG0));Base.__init__.__defaults__[0].clear()
    for k,v in cf.items():
        if k.endswith('_Run') and k not in arma.cfg: arma.cfg[k]=copy.deepcopy(CFG0['Pistol_Low'])
        if 'carry' in v and not v['carry']: arma.cfg[k]=copy.deepcopy(CFG0['Shotgun_Low']);arma.cfg[k].pop('butt',None);arma.cfg[k]['left']=copy.deepcopy(CFG0['Pistol_Aim']['left']);arma.cfg[k]['clR']=[0,8];v={q:x for q,x in v.items() if q!='carry'}
        arma.cfg[k].update(copy.deepcopy(v))
    if 'Shotgun_Low' in cf: arma.cfg['Shotgun_Low@Stealth'].update({k:v for k,v in cf['Shotgun_Low'].items()});g_=list(cf['Shotgun_Low']['gun']);g_[1]=g_[1]*.35 if g_[1]>15 else g_[1] if g_[1]>-10 else max(g_[1]+14,-30);g_[0]+=6;arma.cfg['Shotgun_Low@Stealth']['gun']=g_   # crouched, the muzzle stays off the floor
REF={};setup(None,{},{'Pistol':NOF,'Shotgun':NOF})
for _w in('Pistol_Aim','Shotgun_Aim'): REF[_w]=eye_off(_w)
# ---- actions, from arma_actions.make with the hand of each human
Mix0=AA.Mixed
def Mixed(n):
    return plant(Mix0(n),P_.ft,P_.kd)
P_.ft=None;P_.kd='quieto';Part_={'M':Mixed}
def rotx(a): return Ro.from_euler('x',np.asarray(a)[:,None],degrees=True).as_matrix()
def hand_path(K,t,o,n,grip,k=10,sg=2.2):
    kt=[x[0] for x in K];W=np.stack([PchipInterpolator(kt,np.eye(len(K))[i])(t) for i in range(len(K))],1);W=W/W.sum(1,keepdims=True);pos=gf(sum(W[:,i:i+1]*K[i][1] for i in range(len(K))),sg,axis=0,mode='nearest');ez=zero(o,n,k)[:,None];return pos*ez+grip*(1-ez)
def bump(t,a,b,c,d): return smooth((t-a)/(b-a))*(1-smooth((t-c)/(d-c)))
def kick_time(n,pk,at,s,src):
    """a blow of powder climbs at once and comes back slowly: frame of the source for each frame; the peak pk is reached at frame `at`, the way back lasts s times"""
    t=np.arange(n+1.);x=np.clip(t/at,0,1);up=pk*np.sin(np.pi/2*x)**1.35;sp=(src-pk)/max(n-at,1)*1.25/s;dn=pk+np.maximum(t-at,0)*np.minimum(1,np.maximum(t-at,0)/8.)*sp;return np.where(t<at,up,np.minimum(dn,src))
def act(nm,p):
    """p: rec (recoil), lento (how long the recoil takes to settle), cuerpo (chest pushed back, degrees), mano (reload manner: prolija, apurada, lenta) and its small differences"""
    Mi=Part_['M'];P_.aim=True;k=nm.split('_')[0];ext={};P_.ft=P_.feet[k]
    if nm.endswith(('_Raise','_Lower')):
        up=nm.endswith('Raise');n={'Pistol_Raise':60,'Pistol_Lower':62,'Shotgun_Raise':54,'Shotgun_Lower':66}[nm];P_.kd='sube' if up else 'baja';b=Mi(n);P_.kd='quieto';w=prog(190,244,n) if up else prog(422,488,n);a,c=arma.stance(b,k+'_Low'),arma.stance(b,k+'_Aim');o=blend(a,c,w if up else 1-w);u=w if up else 1-w
        one=a['hL'] is not None or a['free']>0
        if k=='Pistol': o['W']=(o['W'][0],o['W'][1]+np.outer(np.sin(np.pi*u)**2,[.0,-.05*p.get('arco',1.),.0]))
        else:   # the stock goes round the side of the chest into the shoulder, never through it
            o['W']=(o['W'][0],o['W'][1]+np.outer(np.sin(np.pi*u)**2,[-.01,-.035*p.get('arco',1.),.0]))
        if o['hL'] is not None:
            Zb=Rz(b.lt);g=np.sin(np.pi*(1-(1-u)**1.8))**2;o['hL']=(o['hL'][0],o['hL'][1]+np.einsum('nij,nj->ni',Zb,np.c_[.10*g,-.13*g,u*0]))
        return b,o,ext
    if nm=='Shotgun_Aim_Fire':
        n=54;b=Mi(n);o=arma.stance(b,'Shotgun_Aim');g=p['rec'];s=p['lento'];pk=int(np.argmax(RH_[292:292+27,1]));q=292+kick_time(n,pk,9+3*max(s-1,0),s,27.);e=zero(o,n,5)*(1 if s<=1.05 else 1-.0);e=smooth(np.arange(n+1)/5)*smooth((n-np.arange(n+1))/(8+30*max(s-.8,0)));f=lambda P,i:(np.interp(q,np.arange(len(P)),P[:,i])-P[292,i]);back,up=f(RH_,1)*e*1.25*g,f(RH_,2)*e*1.0*g;k_=np.maximum(back,0)/max(back.max(),1e-6)
        T=o['T'];P0=mid(b,T,o['cl']);c=p['cuerpo'];o['T']=rotx(-c*1.3*k_)@T;d=mid(b,o['T'],o['cl'])-P0;o['W']=(rotx(-7.*g*(gf(k_,3)*e))@o['W'][0],o['W'][1]+d+np.c_[back*0,back*.55,up*.6]);o['Head']=rotx(-(.6+.35*c)*k_)@o['Head'];o['Neck']=rotx(-(.3+.25*c)*k_)@o['Neck'];return b,o,ext
    if nm=='Shotgun_Aim_Pump':
        n=66;b=Mi(n);o=arma.stance(b,'Shotgun_Aim');q=np.interp(np.arange(n+1),[0,n],[368,410]);f=lambda x:np.interp(q,np.arange(len(x)),gf(x,1.5));e=zero(o,n,8);sep=np.linalg.norm(LH_-RH_,axis=1);s=-(f(sep)-np.linspace(f(sep)[0],f(sep)[-1],n+1));s=np.maximum(s,0);s=s/s.max()*.095*e;dip=(f(RH_[:,2])-np.linspace(f(RH_[:,2])[0],f(RH_[:,2])[-1],n+1))*e
        g=p.get('bomba',1.);h=p.get('baja',0.);m=bump(np.arange(n+1),0,18,36,n)   # some take the gun off the cheek to work it
        o['left']=(o['left'][0]+np.c_[s*0,-s,s*0],o['left'][1]);ext['slide']=-s;R,p_=o['W'];bt=np.array([0,-.36,.015]);B0=p_+np.einsum('nij,j->ni',R,bt);R2=Ro.from_euler('xz',np.c_[-3.*g*s/.095+11*h*m,1.5*g*s/.095],degrees=True).as_matrix()@R;o['W']=(R2,(p_+np.einsum('nij,j->ni',R-R2,bt)*h if h else p_)+np.c_[dip*0,s*.08*g,dip*.5*g-.018*h*m]);o['Head']=o['Head']@ex(np.c_[9*h*m,0*m,-3*h*m]);o['T']=rotx(1.2*(g-1)*s/.095)@o['T'];return b,o,ext
    md=p['mano'];j=p.get('j',(0,0,0,0,0,0))   # small differences of this human
    if nm=='Shotgun_Aim_Load':
        n=204;b=Mi(n);o=arma.stance(b,'Shotgun_Aim');t=np.arange(n+1)*168/n;m=smooth(t/40)*smooth((168-t)/40);Z=Rz(b.lt);R,q_=o['W'];bt=np.array([0,-.36,.015]);B0=q_+R@bt
        dn,ro,hd_={'prolija':(5,-20,7),'apurada':(14,-32,13),'lenta':(24,-38,25)}[md];dn+=j[0];ro+=j[1]*2
        sh=bump(t,106,112,116,126)*(1 if md=='apurada' else 0)   # a knock when the shell misses the port
        R2=Z@ex(np.c_[dn*m+2.5*sh,0*m,(-4+j[2])*m])@tr(Z)@R@ex(np.c_[m*0,ro*m,m*0]);dq={'prolija':[-.008,-.02,-.02],'apurada':[-.012,-.055,-.03],'lenta':[-.02,-.065,-.06]}[md];o['W']=(R2,B0+np.einsum('nij,j->ni',Z,dq)*m[:,None]-R2@bt)
        R,q_=o['W'];A0=o['left'][1];wp=lambda q:q_+np.einsum('nij,j->ni',R,np.array(q,float));Hb=b.G[:,I['Hips']]@RR[I['Hips']].T;belt=b.H[:,I['Hips']]+np.einsum('nij,j->ni',Hb,[.17,-.17,.11]);port0,port1=wp([-.01,.07,-.055]),wp([0,.115,-.03]);gr=wp(o['left'][0]);z_=lambda v:np.einsum('nij,j->ni',Z,np.array(v,float))
        if md=='prolija': K=[(0,gr),(10,gr),(26,wp([-.05,.17,-.09])),(54,belt),(66,belt),(72,belt),(88,belt+z_([.06,-.20,.11])),(104,wp([-.05,.085,-.11])),(118,port0),(131,port1),(142,wp([-.03,.20,-.04])),(154,gr),(168,gr)]
        elif md=='apurada': K=[(0,gr),(9,gr),(26,wp([-.08,.20,-.13])),(52,belt+z_([.02,0,-.03])),(62,belt),(70,belt),(84,belt+z_([.05,-.20,.10])),(97,wp([-.035,.045,-.075])),(104,wp([-.022,.040,-.060])),(110,wp([-.05,.055,-.105])),(118,port0),(132,port1),(146,wp([-.06,.20,-.08])),(160,gr),(168,gr)]
        else: K=[(0,gr),(16,gr),(36,wp([-.06,.20,-.10])),(64,belt),(70,belt+z_([0,.012,-.012])),(80,belt),(98,belt+z_([.04,-.15,.07])),(109,wp([-.03,.075,-.10])),(118,port0),(133,port1),(138,port1),(150,wp([-.05,.20,-.06])),(162,gr),(168,gr)]
        pos=hand_path(K,t,o,n,gr,10,3);grip=R@A0;pb=Hb@lhand_w([-.75,.55,.1],[-.1,-.35,-.9]);pp=R@lhand([.0,.0,1],[.55,.8,.1]);w1=smooth((t-14)/40)*(1-smooth((t-78)/32));w2=smooth((t-78)/32)*(1-smooth((t-132)/26));Q=sl(sl(grip,pb,w1),pp,w2);o['hL']=handof('L',Q,pos);o['free']=1.
        g=smooth((t-10)/14)*(1-smooth((t-148)/12));cl=smooth((t-58)/10)*(1-smooth((t-126)/8));o['fL']={k_:np.atleast_2d(FORE[k_])*(1-g)[:,None]+(np.atleast_2d(OPEN[k_])*(1-cl)[:,None]+np.atleast_2d(HOLD[k_])*cl[:,None])*g[:,None] for k_ in FORE}
        pl=np.einsum('nij,j->ni',Z,unit(np.array([.9,.0,-.45])));o['pL']=unit(o['pL']*(1-m)[:,None]+pl*m[:,None])
        lk={'prolija':bump(t,60,84,118,140)*.9,'apurada':m,'lenta':m}[md];tw=(bump(t,24,48,72,96)*{'prolija':0,'apurada':8,'lenta':17}[md]);o['Head']=o['Head']@ex(np.c_[(hd_+j[3])*lk,0*m,-6*lk+tw]);o['Neck']=o['Neck']@ex(np.c_[.4*hd_*lk,0*m,.4*tw]);o['T']=o['T']@rotx({'prolija':0,'apurada':2,'lenta':4}[md]*m)
        ext.update(inhand(o,'cartucho',int(118*n/168),[-.004,.098,-.034],(int(66*n/168),int(131*n/168)),n));o['fR']=fing(TRIG,GR,smooth(t/12)*smooth((168-t)/12));return b,o,ext
    u=ual('Pistol_Shoot' if 'Fire' in nm else 'Pistol_Reload');n=60 if 'Fire' in nm else u['n'];b=Mi(n);o=arma.stance(b,'Pistol_Aim');e=zero(o,n,3 if 'Fire' in nm else 12);Z=Rz(b.lt)
    if 'Fire' in nm:
        g,s,c=p['rec'],p['lento'],p['cuerpo'];pk=int(np.argmax(np.linalg.norm(lg(u['dR']),axis=1)[:60]));tt=kick_time(n,pk,6+3*max(s-1,0),s,60.);e=smooth(np.arange(n+1)/3)*smooth((n-np.arange(n+1))/(8+32*max(s-.8,0)));W_s=lambda a:np.stack([np.interp(tt,np.arange(len(a)),a[:,i]) for i in range(a.shape[1])],1)
        HL,pL0=lefthand(o);R,q_=o['W'];l0=pL0-q_;rv_=W_s(lg(u['dR']))*e[:,None]*.72*g;an=np.linalg.norm(rv_,axis=1);k_=an/max(an.max(),1e-6);dp=W_s(u['dp'])*e[:,None]*.8*(.35+.65*g);T=o['T'];P0=mid(b,T,o['cl']);k_=gf(np.r_[np.zeros(20),k_,np.zeros(20)],3.5)[20:-20]*e;o['T']=rotx(-c*k_*1.15)@T;d=mid(b,o['T'],o['cl'])-P0
        o['W']=(Z@ex(rv_)@tr(Z)@R,q_+np.einsum('nij,nj->ni',Z,dp)+d*.8);o['Head']=rotx(-.55*c*k_)@o['Head'];o['Neck']=rotx(-.4*c*k_)@o['Neck'];o['hL']=None;ext['slide']=-.038*np.interp(np.arange(n+1),[0,1,4,6,11],[0,.6,1,1,0]);return b,o,ext
    t=np.arange(n+1);dz,dy,rk_,hd_,lean={'prolija':(-.02,.03,1.0,7,0),'apurada':(-.065,.05,1.15,14,2.5),'lenta':(-.15,.06,.75,27,2.5)}[md];dz+=j[0]*.01;dy+=j[1]*.01;cf_=arma.cfg['Pistol_Aim'];av=max(-cf_['at'][1]-(.335+.17*np.sin(np.radians(-cf_['blade']))),.0);dy=min(dy,av*.5);fy=np.clip((av-max(dy,0))/max(.9*u['dp'][:,1].max(),1e-3),.05,1);m=smooth(t/30)*smooth((n-t)/30);c=lambda a:a[:n+1]
    hh=lambda r:Z@ex(lg(c(r))*e[:,None]*rk_)@tr(Z);HL,pL0=lefthand(o);R,q_=o['W'];l0=pL0-q_;sh=bump(t,90,96,99,108)*(1 if md=='apurada' else 0);tap=bump(t,104,109,110,118)
    dR=Z@ex(np.c_[2.5*sh+(1.5*tap if md!='prolija' else 0),j[2]*m+(-6*m if md=='lenta' else 0*m),j[2]*.7*m])@tr(Z)@hh(u['dR']);p2=q_+np.einsum('nij,nj->ni',Z,c(u['dp'])*e[:,None]*[1,fy,1])*.9+np.einsum('nij,nj->ni',Z,np.c_[0*m,dy*m,dz*m+.006*tap-.005*sh])
    o['W']=(dR@R,p2);R,q2=o['W'];wp=lambda q:q2+np.einsum('nij,j->ni',R,np.array(q,float));dn=np.array([0,-.242,-.97]);mw=np.array([0,-.036,-.088]);Hb=b.G[:,I['Hips']]@RR[I['Hips']].T;belt=b.H[:,I['Hips']]+np.einsum('nij,j->ni',Hb,[.17,-.17,.11]);grip=q2+np.einsum('nij,nj->ni',dR,l0);gH=dR@HL;z_=lambda v:np.einsum('nij,j->ni',Z,np.array(v,float))
    if md=='prolija': K=[(0,grip),(11,grip),(27,wp([-.09,.03,-.14])),(38,wp([-.13,-.02,-.22])*.55+belt*.45),(50,belt),(60,belt),(64,belt),(79,belt*.35+wp(mw+dn*.14)*.65),(92,wp(mw+dn*.075)),(102,wp(mw)),(111,wp(mw)),(120,wp(mw+dn*.04+[-.03,0,0])),(138,grip),(n,grip)]
    elif md=='apurada': K=[(0,grip),(10,grip),(28,wp([-.09,.03,-.17])),(50,belt+z_([.02,0,-.03])),(58,belt),(64,belt),(78,belt*.3+wp(mw+dn*.13)*.7),(89,wp(mw+dn*.072+[-.020,.016,0])),(92,wp(mw+dn*.066+[-.022,.020,0])),(97,wp(mw+dn*.100+[-.006,-.004,0])),(104,wp(mw)),(113,wp(mw)),(123,wp(mw+dn*.06+[-.045,0,0])),(148,grip),(n,grip)]
    else: K=[(0,grip),(14,grip),(33,wp([-.06,.02,-.14])),(57,belt),(62,belt+z_([.0,.012,-.012])),(68,belt),(86,belt*.3+wp(mw+dn*.16)*.7),(96,wp(mw+dn*.080)),(104,wp(mw)),(116,wp(mw)),(128,wp(mw+dn*.045+[-.035,0,0])),(154,grip),(n,grip)]
    pos=hand_path(K,t,o,n,grip,10,2.2);pb=Hb@lhand_w([-.75,.55,.1],[-.1,-.35,-.9]);pm=handof('L',R@lhand([0,.24,.97],[.93,.30,-.1]),pos)[0];bb=handof('L',pb,pos)[0];s1=smooth((t-14)/34);s2=smooth((t-62)/30);s4=smooth((t-113)/32);Q=sl(sl(sl(gH,bb,s1),pm,s2),gH,s4)
    hp_=handof('L',Q@SOCK['L'][0].T,pos)[1];wg=np.maximum(1-smooth((t-10)/22),smooth((t-116)/30))[:,None];o['hL']=(Q,hp_*(1-wg)+pos*wg);o['free']=1.
    g=smooth((t-10)/12)*(1-smooth((t-124)/22));cl=smooth((t-52)/10)*(1-smooth((t-109)/8));o['fL']={k_:np.atleast_2d(SUP[k_])*(1-g)[:,None]+(np.atleast_2d(OPEN[k_])*(1-cl)[:,None]+np.atleast_2d(HOLD[k_])*cl[:,None])*g[:,None] for k_ in SUP}
    ext.update(inhand(o,'cargador',107,[0,0,0],(60,107),n));ext['sin_corredera']=1;lk={'prolija':bump(t,60,84,104,126),'apurada':m,'lenta':m}[md];tw=bump(t,22,46,64,88)*{'prolija':0,'apurada':7,'lenta':16}[md];o['Head']=o['Head']@ex(np.c_[(hd_+j[3])*lk,0*m,-3*lk+tw]);o['Neck']=o['Neck']@ex(np.c_[.35*hd_*lk,0*m,.35*tw]);o['T']=o['T']@rotx(lean*m)
    o['fR']=fing(TRIG,GR,smooth(t/12)*smooth((n-t)/12));pl=np.einsum('nij,j->ni',Z,unit(np.array([.88,.25,-.40])));o['pL']=unit(o['pL']*(1-m)[:,None]+pl*m[:,None]);return b,o,ext
ACTS=['Pistol_Raise','Pistol_Lower','Pistol_Aim_Fire','Pistol_Aim_Reload','Shotgun_Raise','Shotgun_Lower','Shotgun_Aim_Fire','Shotgun_Aim_Pump','Shotgun_Aim_Load']
MOV={'Walk':(1,1),'Walk_Back':(1,1),'Strafe_Left':(2,1),'Strafe_Right':(2,1),'Stealth':(2,1)}
SEQ={'Pistol_Aim':{'Reload':['Pistol_Aim_Reload'],'Fire':['Pistol_Aim_Fire']},'Shotgun_Aim':{'Load':['Shotgun_Aim_Load'],'Fire_Pump':['Shotgun_Aim_Fire','Shotgun_Aim_Pump']}}
class Loops(Base):
    def __init__(s,n,m):
        b=Base(n,{});l=b.L-1;t=np.arange(m*l+1);i=t%l;k=t//l;i[-1],k[-1]=l,m-1;s.n=n;s.L=len(t);s.TV=b.TV*m;s.turn=0.
        for q in('G','T0','Hp','yt','yp','lt','lp','zt','lz','root'): setattr(s,q,np.asarray(getattr(b,q))[i])
        s.H=b.H[i]+k[:,None,None]*b.TV;s.d=Roll(fps=120.,TV=s.TV,travel=float(np.abs(s.TV).max()))
class Part(Base):
    def __init__(s,b,a,n):
        for q in('G','H','T0','Hp','yt','yp','lt','lp','zt','lz','root'): setattr(s,q,getattr(b,q)[a:a+n+1])
        s.n=b.n;s.L=n+1;s.TV=b.TV;s.turn=0.;s.d=b.d
def moving(w,n,a_,p):
    P_.aim=True;b=Loops(n,MOV[n][0 if a_ in('Reload','Load') else 1]);G,H,_=pose(b,arma.stance(b,w));a=0;N_=b.L;x={}
    for nm in SEQ[w][a_]:
        box={}
        def M(k,a=a): box['n']=k;return Part(b,a,k)
        Part_['M']=M
        try: q_,o,e=act(nm,p)
        finally: Part_['M']=Mixed
        g,h,i=pose(q_,o);k=box['n'];q=slice(a,a+k+1);er=max(np.abs(g[[0,-1]]-G[[a,a+k]]).max(),np.abs(h[[0,-1]]-H[[a,a+k]]).max());assert er<2e-5,(w,n,a_,nm,er);G[q],H[q]=g,h
        if 'obj' in e: x=dict(obj=e['obj'],objR=np.tile(np.eye(3),(N_,1,1)),objP=np.zeros((N_,3)),objV=np.zeros(N_,bool));x['objR'][q],x['objP'][q],x['objV'][q]=e['objR'],e['objP'],e['objV']
        a+=k
    return b,G,H,x
NAMES=sorted(os.path.basename(f)[:-4] for f in __import__('glob').glob('/home/claude/work/N/arm/*.npz'))
def one(c,p):
    """any armed clip by its name -> Base, G, H, extras"""
    if c in ACTS: b,o,x=act(c,p);G,H,_=pose(b,o);return b,G,H,x
    w=next(q for q in LV if c.startswith(q));r=c[len(w)+1:]
    for a_ in SEQ.get(w,{}):
        if r.endswith('_'+a_): return moving(w,r[:-len(a_)-1],a_,p)
    b,G,H,_=variant(r,w);return b,G,H,{}
