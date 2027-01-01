"""Raise, lower, fire, pump and reload, standing. The timing and the path of the hands come from takes:
shotgun from CMU 79_96 (a person who shoulders, fires, pumps and lowers a long gun); pistol fire and reload from the Universal
Animation Library (CC0). Loading a shell is keyed by hand, there is no capture of it.   arma_actions.py outdir"""
import sys;sys.path.insert(0,'/home/claude/scripts');from arma import *
import importlib;_a=sys.argv;sys.argv=['x'];C_=importlib.import_module('compose');sys.argv=_a
from scipy.interpolate import PchipInterpolator
from src import Src
class Mixed(Base):
    """Idle for n frames that leaves from its first frame and arrives at its first frame: the first n frames turn into the last n"""
    def __init__(s,n):
        i=Base('Idle');L=i.L-1;t=np.arange(n+1);w=smooth(t/n) if n else t*0.;a,b=t,(t-n)%L;s.n='Idle';s.L=n+1;c=C_.Clip(W_+'cmp/Idle.npz');G=C_.slerp(i.G[a],i.G[b],w[:,None]);P=c.P[a]*(1-w)[:,None]+c.P[b]*w[:,None];s.G,s.H,_=C_.solve(G,P,{k:np.tile(c.A[k][0],(n+1,1)) for k in'LR'});s.G[:,0]=i.G[0,0];s.H[:,0]=i.H[0,0]
        for k in('yt','yp','lt','lp','zt','lz'): q=getattr(i,k);setattr(s,k,q[a]*(1-w)+q[b]*w)
        s.T0=s.G[:,I['UpperChest']]@RR[I['UpperChest']].T;s.turn=0.;s.d=i.d
_J=Src('/home/claude/mocap/cmu/79_96.bvh',heading=np.array([0,-1,0.])).J;_l=_J['Lth'][5]-_J['Rth'][5];_c=np.arctan2(_l[1],_l[0]);_M=np.array([[np.cos(_c),-np.sin(_c),0],[np.sin(_c),np.cos(_c),0],[0,0,1]]);_C=(_J['Lua']+_J['Rua'])/2
RH_,LH_=((_J[k]-_C)@_M for k in('Rhand','Lhand'))
def prog(a,b,n):
    """share of the way done by the right hand between two frames of the take, on n+1 frames"""
    p=RH_[a:b+1];u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(gf(p,2,axis=0),axis=0),axis=1))];u=u/u[-1];t=np.linspace(0,b-a,n+1);w=np.interp(t,np.arange(b-a+1),u);x=np.arange(n+1)/n;e=smooth(x/.45)*smooth((1-x)/.45);return np.clip(gf(w,2.5,mode='nearest')*e+smooth(x)*(1-e),0,1)
def rig_(o,dp,dR,ref=None):
    """move the weapon with both hands: dp metres and dR rotation, both in the heading frame"""
    R,p=o['W'];return dR@R,p+dp
U=np.load(W_+'ual_pistol.npz')
def ual(an):
    L,R=U[an+'|hand.L'],U[an+'|hand.R'];C=(U[an+'|upper_arm.L'][:,:3,3]+U[an+'|upper_arm.R'][:,:3,3])/2;rt=lambda M:(lambda u,_,v:u@v)(*np.linalg.svd(M[:,:3,:3]));rR,rL,rH=rt(R),rt(L),rt(U[an+'|head']);d=lambda r:r@r[0].T
    n=(len(R)-1)*2;t=np.arange(n+1)/2;f=lambda a:gf(np.stack([np.interp(t,np.arange(len(a)),a[:,i]) for i in range(a.shape[1])],1),2.5,axis=0,mode='nearest');g=lambda r:ex(f(lg(r)))
    dR=d(rR);rel=np.einsum('nji,nj->ni',dR,L[:,:3,3]-R[:,:3,3]);return dict(n=n,dp=f((R[:,:3,3]-C)-(R[0,:3,3]-C[0])),dR=g(dR),rel=f(rel-rel[0]),dL=g(d(rL)),dH=g(d(rH)))
def fing(a,b,w): return {k:np.atleast_2d(a[k])*(1-w[:,None])+np.atleast_2d(b[k])*w[:,None] for k in a}
OPEN=F_(Thumb=[5,5,5,0,10],Index=[18,20,12],Middle=[22,24,14],Ring=[24,26,16],Little=[26,26,16]);HOLD=F_(Thumb=[15,15,15,0,0],Index=[48,50,30],Middle=[52,52,32],Ring=[54,52,32],Little=[54,50,32])
def zero(o,n,k=10):
    """exact stance at both ends"""
    return smooth(np.arange(n+1)/k)*smooth((n-np.arange(n+1))/k)
def make(nm):
    ext={}
    if nm in('Pistol_Raise','Pistol_Lower','Shotgun_Raise','Shotgun_Lower'):
        k,m=nm.split('_');n={'Pistol_Raise':60,'Pistol_Lower':62,'Shotgun_Raise':54,'Shotgun_Lower':66}[nm];b=Mixed(n);w=prog(190,244,n) if m=='Raise' else prog(422,488,n);a,c=stance(b,k+'_Low'),stance(b,k+'_Aim');o=blend(a,c,w) if m=='Raise' else blend(a,c,1-w)
        if k=='Pistol': o['W']=(o['W'][0],o['W'][1]+np.outer(np.sin(np.pi*w)**2,[.0,-.05,.0]))
        if o['hL'] is not None: Zb=Rz(b.lt);g=np.sin(np.pi*(1-(1-w)**1.8))**2;o['hL']=(o['hL'][0],o['hL'][1]+np.einsum('nij,nj->ni',Zb,np.c_[.10*g,-.13*g,w*0]))
        return b,o,ext
    if nm=='Shotgun_Aim_Fire':
        n=54;b=Mixed(n);o=stance(b,'Shotgun_Aim');q=np.arange(n+1)*.5+292;e=zero(o,n,5);f=lambda P,i:(np.interp(q,np.arange(len(P)),P[:,i])-P[292,i]);back,up=f(RH_,1)*e*1.25,f(RH_,2)*e*1.0;k=np.maximum(back,0)/max(back.max(),1e-6)
        T=o['T'];P0=mid(b,T,o['cl']);o['T']=np.einsum('nij,njk->nik',Ro.from_euler('x',-3.2*k[:,None],degrees=True).as_matrix(),T);d=mid(b,o['T'],o['cl'])-P0;o['W']=(Ro.from_euler('x',-5.*(gf(k,3)*e)[:,None],degrees=True).as_matrix()@o['W'][0],o['W'][1]+d+np.c_[back*0,back*.55,up*.6]);o['Head']=Ro.from_euler('x',-1.5*k[:,None],degrees=True).as_matrix()@o['Head'];return b,o,ext
    if nm=='Shotgun_Aim_Pump':
        n=66;b=Mixed(n);o=stance(b,'Shotgun_Aim');q=np.interp(np.arange(n+1),[0,n],[368,410]);f=lambda x:np.interp(q,np.arange(len(x)),gf(x,1.5));e=zero(o,n,8);sep=np.linalg.norm(LH_-RH_,axis=1);s=-(f(sep)-np.linspace(f(sep)[0],f(sep)[-1],n+1));s=np.maximum(s,0);s=s/s.max()*.095*e;dip=(f(RH_[:,2])-np.linspace(f(RH_[:,2])[0],f(RH_[:,2])[-1],n+1))*e
        o['left']=(o['left'][0]+np.c_[s*0,-s,s*0],o['left'][1]);ext['slide']=-s;o['W']=(Ro.from_euler('xz',np.c_[-3.*s/.095,1.5*s/.095],degrees=True).as_matrix()@o['W'][0],o['W'][1]+np.c_[dip*0,s*.08,dip*.5]);return b,o,ext
    if nm=='Shotgun_Aim_Load':   # one shell, by hand: fore-end, pouch on the belt, loading port, fore-end
        n=204;b=Mixed(n);o=stance(b,'Shotgun_Aim');t=np.arange(n+1)*168/n;m=smooth(t/40)*smooth((168-t)/40);Z=Rz(b.lt);R,p=o['W'];bt=np.array([0,-.36,.015]);B0=p+R@bt;R2=Z@E('x',0)[None]@ex(np.c_[11*m,0*m,-4*m])@tr(Z)@R@ex(np.c_[m*0,-26*m,m*0]);o['W']=(R2,B0+np.einsum('nij,j->ni',Z,[-.012,-.025,-.03])*m[:,None]-R2@bt)
        # left hand: points in the weapon frame near the weapon, in the trunk frame at the belt
        R,p=o['W'];A0=o['left'][1];wp=lambda q:p+np.einsum('nij,j->ni',R,np.array(q,float));belt=b.H[:,I['Hips']]+np.einsum('nij,j->ni',b.G[:,I['Hips']]@RR[I['Hips']].T,[.17,-.17,.11]);port0,port1=wp([-.01,.07,-.055]),wp([0,.115,-.03])
        K=[(0,wp(o['left'][0])),(12,wp(o['left'][0])),(30,wp([-.06,.20,-.10])),(61,belt),(75,belt),(90,belt+np.einsum('nij,j->ni',Z,[.05,-.19,.10])),(105,wp([-.06,.09,-.15])),(118,port0),(132,port1),(146,wp([-.05,.20,-.06])),(160,wp(o['left'][0])),(168,wp(o['left'][0]))]
        kt=[x[0] for x in K];W=np.stack([PchipInterpolator(kt,np.eye(len(K))[i])(t) for i in range(len(K))],1);pos=gf(sum(W[:,i:i+1]*K[i][1] for i in range(len(K))),3,axis=0,mode='nearest');ez=zero(o,n,10)[:,None];pos=pos*ez+wp(o['left'][0])*(1-ez)
        grip=R@A0;pb=b.G[:,I['Hips']]@RR[I['Hips']].T@lhand_w([-.75,.55,.1],[-.1,-.35,-.9]);pp=R@lhand([.0,.0,1],[.55,.8,.1]);w1=smooth((t-14)/40)*(1-smooth((t-78)/32));w2=smooth((t-78)/32)*(1-smooth((t-132)/26));Q=sl(sl(grip,pb,w1),pp,w2);o['hL']=handof('L',Q,pos);o['free']=1.
        g=smooth((t-10)/14)*(1-smooth((t-148)/12));cl=smooth((t-58)/10)*(1-smooth((t-126)/8));o['fL']={k:np.atleast_2d(FORE[k])*(1-g)[:,None]+(np.atleast_2d(OPEN[k])*(1-cl)[:,None]+np.atleast_2d(HOLD[k])*cl[:,None])*g[:,None] for k in FORE}
        pl=np.einsum('nij,j->ni',Z,unit(np.array([.9,.0,-.45])));o['pL']=unit(o['pL']*(1-m)[:,None]+pl*m[:,None]);o['Head']=o['Head']@ex(np.c_[14*m,0*m,-6*m]);o['Neck']=o['Neck']@ex(np.c_[5*m,0*m,0*m]);ww=smooth((t-30)/14)*(1-smooth((t-112)/14));o['fR']=fing(TRIG,GR,smooth(t/12)*smooth((168-t)/12));return b,o,ext
    if nm in('Pistol_Aim_Fire','Pistol_Aim_Reload'):
        u=ual('Pistol_Shoot' if 'Fire' in nm else 'Pistol_Reload');n=u['n'];n=60 if 'Fire' in nm else n;b=Mixed(n);o=stance(b,'Pistol_Aim');e=zero(o,n,3 if 'Fire' in nm else 12);c=lambda a:a[:n+1];Z=Rz(b.lt);k=.9 if 'Reload' in nm else .8;h=lambda r:Z@ex(lg(c(r))*e[:,None]*(.72 if 'Fire' in nm else 1.))@tr(Z)
        HL,pL0=lefthand(o);R,p=o['W'];l0=pL0-p;dR=h(u['dR']);p2=p+np.einsum('nij,nj->ni',Z,c(u['dp'])*e[:,None])*k;o['W']=(dR@R,p2)
        if 'Reload' in nm:
            r=np.einsum('nij,nj->ni',Z,c(u['rel'])*e[:,None])*.92;o['hL']=(h(u['dL'])@HL,p2+np.einsum('nij,nj->ni',dR,l0+r));o['free']=1.;a=np.linalg.norm(c(u['rel']),axis=1);g=np.clip(a/.12,0,1)*e;t=np.arange(n+1);cl=np.maximum(smooth((t-50)/14)*(1-smooth((t-92)/8)),smooth((t-104)/10)*(1-smooth((t-142)/10)));o['fL']={k:np.atleast_2d(SUP[k])*(1-g)[:,None]+(np.atleast_2d(OPEN[k])*(1-cl)[:,None]+np.atleast_2d(HOLD[k])*cl[:,None])*g[:,None] for k in SUP}
            m=smooth(t/30)*smooth((n-t)/30);o['Head']=o['Head']@ex(np.c_[11*m,0*m,-3*m]);o['fR']=fing(TRIG,GR,smooth(t/12)*smooth((n-t)/12));pl=np.einsum('nij,j->ni',Z,unit(np.array([.85,.35,-.4])));o['pL']=unit(o['pL']*(1-m)[:,None]+pl*m[:,None])
        else:
            back=np.maximum(-np.einsum('nij,ni->nj',Z,p2-p)[:,1]*-1,0);o['hL']=None
        return b,o,ext
def lhand_w(palm,fing_): return lhand(palm,fing_)
ACT=['Pistol_Raise','Pistol_Lower','Pistol_Aim_Fire','Pistol_Aim_Reload','Shotgun_Raise','Shotgun_Lower','Shotgun_Aim_Fire','Shotgun_Aim_Pump','Shotgun_Aim_Load']
if __name__=='__main__':
    out=sys.argv[1]
    for nm in(sys.argv[2].split(',') if len(sys.argv)>2 else ACT):
        b,o,x=make(nm);G,H,i=pose(b,o);save(f'{out}/{nm}.npz',b,G,H,**x);print(nm,b.L-1,round((b.L-1)/120,2),'s',{a:(round(v,2) if isinstance(v,float) else v) for a,v in i.items()})
