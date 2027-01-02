"""copia de scripts/h_rt.py con un solo cambio: el lado del codo no se decide por clip (en un clip con el brazo estirado podia salir al reves que en Idle)"""
"""carries a finished clip of humano 01 to another human.
Every step depends only on the pose of that frame (never on neighbouring frames), so clips that joined exactly still join exactly.
  legs   : same knee bend as the capture, feet on the same (scaled) marks, sole clearance measured on each boot
  trunk  : same rotations, plus the posture and the amplitudes of the character (h_estilos.py)
  arms   : same swing; the distance to the clothes that humano 01 kept is kept on the new body (fields measured on both meshes);
           hands that touch the body, the head or the floor are placed on the new surface
  python h_rt.py NN outdir clip.npz ..."""
import sys,os,json;sys.path.insert(0,'/home/claude/scripts')
import numpy as np
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import gaussian_filter,maximum_filter,gaussian_filter1d,maximum_filter1d
HW='/home/claude/work/H/'
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9);tr=lambda A:np.swapaxes(A,-1,-2)
ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1));mv=lambda A,v:np.einsum('nij,nj->ni',A,v);mc=lambda A,v:np.einsum('nij,j->ni',A,v)
def rv(v): return Ro.from_rotvec(np.radians(v)).as_matrix()
def ax(a,v): return rv(np.asarray(a)[:,None]*np.asarray(v,float))
def rx(a): return ax(a,(1,0,0))
def ry(a): return ax(a,(0,1,0))
def rz(a): return ax(a,(0,0,1))
def lg(R): return np.degrees(Ro.from_matrix(R).as_rotvec())
def slerp(A,B,w): return A@rv(lg(tr(A)@B)*np.reshape(w,(-1,1)) if np.ndim(w) else lg(tr(A)@B)*w)
def eul(M): return np.degrees(Ro.from_matrix(M).as_euler('ZYX')).T     # yaw, roll, pitch (pitch + = leaning back)
def meul(y,r,p): return Ro.from_euler('ZYX',np.stack([y,r,p],1),degrees=True).as_matrix()
FULL={'L':'Left','R':'Right'};SG={'L':1.,'R':-1.}
FING=[f'{f}{s}' for f in('Thumb',) for s in('Metacarpal','Proximal','Distal')]+[f'{f}{s}' for f in('Index','Middle','Ring','Little') for s in('Proximal','Intermediate','Distal')]
NT,NZ=72,110
def softmin(a,k,axis=-1): m=a.min(axis,keepdims=True);return (m-np.log(np.exp(-(a-m)/k).sum(axis,keepdims=True))*k).squeeze(axis)
def bil(F,a,b):   # periodic in a
    a=a%F.shape[0];b=np.clip(b,0,F.shape[1]-1.001);i=a.astype(int);j=b.astype(int);u=a-i;v=b-j;i1=(i+1)%F.shape[0];return (F[i,j]*(1-u)+F[i1,j]*u)*(1-v)+(F[i,j+1]*(1-u)+F[i1,j+1]*u)*v
class Body:
    def __init__(s,path):
        r=np.load(path);s.N=[str(x) for x in r['names']];s.I={n:i for i,n in enumerate(s.N)};s.par=r['par'];s.RH=r['head'];s.RT=r['tail'];s.RR=r['R'];s.v=r['v'];s.W=r['W'];I=s.I
        d=lambda a,b:np.linalg.norm(s.RH[I[a]]-s.RH[I[b]])
        s.LT,s.LS={},{};s.UA,s.FA={},{}
        for k,F in FULL.items(): s.LT[k],s.LS[k]=d(F+'UpperLeg',F+'LowerLeg'),d(F+'LowerLeg',F+'Foot');s.UA[k],s.FA[k]=d(F+'UpperArm',F+'LowerArm'),d(F+'LowerArm',F+'Hand')
        s.leg=np.mean([s.LT[k]+s.LS[k] for k in'LR']);s.arm=np.mean([s.UA[k]+s.FA[k] for k in'LR']);s.hc=(s.RH[I['LeftUpperLeg']]+s.RH[I['RightUpperLeg']])/2
        tri=r['tri'];v=s.v;T=v[tri];ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);g=np.random.default_rng(1);k=g.choice(len(tri),60000,p=ar/ar.sum());u=g.random((60000,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u)
        s.P=T[k,0]+u[:,:1]*(T[k,1]-T[k,0])+u[:,1:]*(T[k,2]-T[k,0]);w=s.W[tri[k]];s.PW=w[:,0]+u[:,:1]*(w[:,1]-w[:,0])+u[:,1:]*(w[:,2]-w[:,0])
        s.foot();s.fields();s.arms();s.regions()
    def g(s,*n): return s.PW[:,[s.I[x] for x in n]].sum(1)
    def regions(s):
        """points of hips, back and head, to rest them on the floor"""
        s.reg={};rg=np.random.default_rng(5)
        for nm,bs in(('cad',('Hips','Spine')),('pec',('Chest','UpperChest','LeftShoulder','RightShoulder')),('cab',('Head',))):
            q=np.where(s.PW[:,[s.I[b] for b in bs]].sum(1)>.55)[0];q=rg.choice(q,min(len(q),900),replace=False);s.reg[nm]=(s.P[q],s.PW[q])
    def low(s,nm,G,H):
        P,W=s.reg[nm];z=0
        for i in np.where(W.max(0)>.01)[0]: z=z+(np.einsum('nb,vb->nv',(G[:,i]@s.RR[i].T)[:,2],P-s.RH[i])+H[:,i,2][:,None])*W[None,:,i]
        return softmin(z,.0015)+.0015*np.log(6)
    def foot(s):
        """level frame of each boot: the sole as it stands on the floor (rest pose may be tilted), its long axis and its points"""
        s.F0,s.sole,s.T0={}, {}, {}
        for k,F in FULL.items():
            q=s.g(F+'Foot',F+'Toes')>.5;p=s.P[q];a=s.RH[s.I[F+'Foot']];p=p[p[:,2]<.09];low=p[p[:,2]<.045];c=low[:,:2].mean(0);e=np.linalg.svd(low[:,:2]-c,full_matrices=False)[2][0];e=e*np.sign(-e[1]);yaw=np.degrees(np.arctan2(e[0],-e[1]))
            t=(p[:,:2]-c)@e;L0,L1=np.percentile(t,1),np.percentile(t,99);b=np.linspace(L0,L1,14);zz=[];tt=[]
            for i in range(13):
                m=(t>=b[i])&(t<b[i+1])
                if m.sum()>4: zz.append(np.percentile(p[m,2],3));tt.append((b[i]+b[i+1])/2)
            zz,tt=np.array(zz),np.array(tt);LL=L1-L0;hl=tt<L0+.33*LL;bl=(tt>L0+.5*LL)&(tt<L0+.82*LL);i,j=np.where(hl)[0][zz[hl].argmin()],np.where(bl)[0][zz[bl].argmin()];pit=np.degrees(np.arctan2(zz[j]-zz[i],tt[j]-tt[i]))   # + toe higher than heel
            R=Ro.from_euler('z',yaw,degrees=True).as_matrix()@Ro.from_euler('x',pit*1.,degrees=True).as_matrix();lev=Ro.from_euler('z',yaw,degrees=True).as_matrix()   # foot axes in the rest pose; level axes
            fix=lev@np.diag([1.,1,1])@Ro.from_euler('x',pit,degrees=True).as_matrix()@lev.T   # world rotation that sets the boot level (+x lowers the toe: -y goes down)
            s.F0[k]=(Ro.from_euler('z',-yaw,degrees=True).as_matrix()@fix@s.RR[s.I[F+'Foot']]);s.T0[k]=s.RR[s.I[F+'Foot']].T@s.RR[s.I[F+'Toes']]
            w=s.PW[q][:,[s.I[F+'Foot'],s.I[F+'Toes']]];pp=s.P[q];m=pp[:,2]<.05;pp,w=pp[m],w[m];n=len(pp);sel=np.random.default_rng(2).choice(n,min(n,420),replace=False);s.sole[k]=(pp[sel],w[sel,1]>w[sel,0]);s.__dict__.setdefault('foot_info',{})[k]=(round(yaw,1),round(pit,1),round(LL*1000))
    def fields(s):
        """radius of the clothes round the trunk, the head and the thighs, as a function of angle and height"""
        I=s.I;tk=['Hips','Spine','Chest','UpperChest'];B=s.PW;tr_=B[:,[I[x] for x in tk]].sum(1);legs=s.g('LeftUpperLeg','RightUpperLeg');sh=s.g('LeftShoulder','RightShoulder','LeftUpperArm','RightUpperArm');m=((tr_+legs+.6*s.g('LeftShoulder','RightShoulder'))>.5)&(np.abs(s.P[:,0])<s.RH[I['LeftUpperArm']][0]+.01)&(s.P[:,2]>s.hc[2]-.10);p=s.P[m]
        s.z0,s.z1=s.hc[2]-.10,s.RH[I['Neck']][2]+.02;zc=np.linspace(s.z0,s.z1,NZ);yy_=np.array([(lambda q:(np.percentile(q,97)+np.percentile(q,3))/2 if len(q)>5 else np.nan)(p[np.abs(p[:,2]-z)<.02,1]) for z in zc]);o_=~np.isnan(yy_);s.yc=gaussian_filter(np.interp(zc,zc[o_],yy_[o_]),3);s.zc=zc
        y0=np.interp(p[:,2],zc,s.yc);s.trunk=s.field(np.arctan2(p[:,0],-(p[:,1]-y0)),p[:,2],np.hypot(p[:,0],p[:,1]-y0),s.z0,s.z1)
        h=s.g('Head')+s.g('Neck')>.6;p=s.P[h];hd=s.RH[I['Head']];s.hcen=np.array([0,np.median(p[p[:,2]>hd[2]+.06][:,1]),hd[2]+.09]);d=p-s.hcen;r=np.linalg.norm(d,axis=1);s.head=s.field(np.arctan2(d[:,0],-d[:,1]),np.arcsin(np.clip(d[:,2]/r,-1,1)),r,-np.pi/2,np.pi/2)
        s.thigh={}
        for k,F in FULL.items():
            i=I[F+'UpperLeg'];q=(s.g(F+'UpperLeg',F+'LowerLeg',F+'KneeHelper',F+'Foot')>.5)|((s.P[:,0]*SG[k]>0)&(s.P[:,2]<s.hc[2]+.06)&(s.g('Hips')>.3));L=(s.P[q]-s.RH[i])@s.RR[i];s.thigh[k]=s.field(np.arctan2(L[:,0],L[:,2]),L[:,1],np.hypot(L[:,0],L[:,2]),-.06,s.LT[k])
    def field(s,th,z,r,z0,z1):
        a=((th/(2*np.pi)*NT)%NT).astype(int);b=((z-z0)/(z1-z0)*(NZ-1)).round();k=(b>=0)&(b<NZ);a,b,r=a[k],b[k].astype(int),r[k];F=np.zeros((NT,NZ));np.maximum.at(F,(a,b),r);F=np.maximum(F,0);M=maximum_filter(F,(3,5),mode=('wrap','nearest'));F=np.where(F>0,F,M)
        for _ in range(60):
            if (F>0).all(): break
            M=maximum_filter(F,3,mode=('wrap','nearest'));F=np.where(F>0,F,M)
        return gaussian_filter(F,(1.6,2.2),mode=('wrap','nearest'))
    def arms(s):
        """thickness of sleeve, wrist and hand"""
        s.rad={}
        for k,F in FULL.items():
            o={};I=s.I;a,e,w=(s.RH[I[F+x]] for x in('UpperArm','LowerArm','Hand'));g=s.g(F+'UpperArm',F+'LowerArm',F+'LowerArmTwist',F+'ElbowHelper')>.5;p=s.P[g]
            for nm,A,B,t0,t1 in(('ua',a,e,.45,.85),('el',e,w,-.12,.15),('f1',e,w,.25,.5),('f2',e,w,.55,.8),('wr',e,w,.82,1.)):
                d=B-A;L2=d@d;t=(p-A)@d/L2;q=(t>t0)&(t<t1);o[nm]=float(np.percentile(np.linalg.norm(p[q]-A-np.outer(t[q],d),axis=1),80)) if q.sum()>10 else .05
            h=[s.I[F+'Hand']]+[s.I[F+x] for x in FING];p=s.P[s.PW[:,h].sum(1)>.6];m=s.RH[I[F+'MiddleProximal']];o['kn']=float(np.percentile(np.abs(p[np.linalg.norm(p-m,axis=1)<.05]-m)[:,2],85))+.004;s.rad[k]=o
    # ---- posed geometry
    def fk(s,G,root,hips):
        n=len(G);H=np.zeros((n,len(s.N),3));H[:,0]=root
        for i,b in enumerate(s.N):
            if b=='Root': continue
            if b=='Hips': H[:,i]=hips
            else: p=s.par[i];H[:,i]=H[:,p]+mc(G[:,p]@s.RR[p].T,s.RH[i]-s.RH[p])
        return H
    def clear(s,k,G,H):
        v,t=s.sole[k];F=FULL[k];f,j=s.I[F+'Foot'],s.I[F+'Toes'];a=((v-s.RH[f])@s.RR[f]);b=((v-s.RH[j])@s.RR[j]);za=np.einsum('nj,vj->nv',G[:,f,2],a)+H[:,f,2][:,None];zb=np.einsum('nj,vj->nv',G[:,j,2],b)+H[:,j,2][:,None];return softmin(np.where(t[None],zb,za),.0006)+.0006*np.log(8)
    def totrunk(s,G,H,q):
        """points q (n,m,3) in the coordinates of the rest trunk, blending the trunk bones by height"""
        tk=['Hips','Spine','Chest','UpperChest'];o=0;ws=0;lim=[s.RH[s.I[b]][2] for b in tk]+[9.];lim[0]=-9.
        for j,b in enumerate(tk):
            i=s.I[b];l=np.einsum('ab,ncb,nmc->nma',s.RR[i],G[:,i],q-H[:,i][:,None])+s.RH[i];z=l[...,2];out=np.maximum(np.maximum(lim[j]-z,z-lim[j+1]),0);w=np.exp(-out/.018)+1e-9;o=o+l*w[...,None];ws=ws+w
        return o/ws[...,None]
    def fromtrunk(s,G,H,l):
        tk=['Hips','Spine','Chest','UpperChest'];o=0;ws=0;lim=[s.RH[s.I[b]][2] for b in tk]+[9.];lim[0]=-9.
        for j,b in enumerate(tk):
            i=s.I[b];z=l[...,2];out=np.maximum(np.maximum(lim[j]-z,z-lim[j+1]),0);w=np.exp(-out/.018)+1e-9;q=np.einsum('nab,cb,nmc->nma',G[:,i],s.RR[i],l-s.RH[i])+H[:,i][:,None];o=o+q*w[...,None];ws=ws+w
        return o/ws[...,None]
    def polar(s,l):
        y0=np.interp(l[...,2],s.zc,s.yc);return np.arctan2(l[...,0],-(l[...,1]-y0)),l[...,2],np.hypot(l[...,0],l[...,1]-y0)
    def gaptrunk(s,l):
        th,z,r=s.polar(l);g=r-bil(s.trunk,th/(2*np.pi)*NT,(z-s.z0)/(s.z1-s.z0)*(NZ-1));return g+np.maximum(s.z0-z,0)*3+np.maximum(z-s.z1,0)*3,th,z
    def gapthigh(s,G,H,q):
        o=[]
        for k,F in FULL.items():
            i=s.I[F+'UpperLeg'];l=np.einsum('ncb,nmc->nmb',G[:,i],q-H[:,i][:,None]);r=np.hypot(l[...,0],l[...,2]);o.append(r-bil(s.thigh[k],np.arctan2(l[...,0],l[...,2])/(2*np.pi)*NT,(l[...,1]+.06)/(s.LT[k]+.06)*(NZ-1))+np.maximum(-.06-l[...,1],0)*3+np.maximum(l[...,1]-s.LT[k],0)*3)
        return np.minimum(*o)
    def headpol(s,G,H,q): i=s.I['Head'];l=np.einsum('ab,ncb,nmc->nma',s.RR[i],G[:,i],q-H[:,i][:,None])+s.RH[i]-s.hcen;r=np.linalg.norm(l,axis=-1);return np.arctan2(l[...,0],-l[...,1]),np.arcsin(np.clip(l[...,2]/r,-1,1)),r
    def gaphead(s,G,H,q): a,b,r=s.headpol(G,H,q);return r-bil(s.head,a/(2*np.pi)*NT,(b/np.pi+.5)*(NZ-1)),a,b
    def armpts(s,k,A,E,W,Hd):
        """sample points of the arm with their thickness"""
        r=s.rad[k];o=s.RH[s.I[FULL[k]+'MiddleProximal']]-s.RH[s.I[FULL[k]+'Hand']];i=s.I[FULL[k]+'Hand'];K=W+mc(Hd@s.RR[i].T,o);tip=W+mc(Hd@s.RR[i].T,o*1.55)
        return np.stack([A*.3+E*.7,E,E*.65+W*.35,E*.33+W*.67,W,K,tip],1),np.array([r['ua'],r['el'],r['f1'],r['f2'],r['wr'],r['kn'],r['kn']*.8])
class Smooth:
    """takes the one-frame jumps out of the corrections (never out of the captured motion): what is added to humano 01's pose is filtered in time,
    and left untouched at the frames where clips are joined, so the exact joins survive"""
    def __init__(s,Gs,keys=(),sg=6.,loop=None):
        n=s.n=len(Gs);L=tr(Gs[[0,-1],1])[:,None]@Gs[[0,-1],2:];s.loop=bool(n>2 and np.abs(L[0]-L[1]).max()<2e-3) if loop is None else loop;s.sg=sg;s.keys=sorted({0,n-1}|{k for k in keys if 0<k<n-1})
        t=np.arange(n);s.w=[(lambda u:np.exp(-.5*(u/(1.3*sg))**2))((t-k) if not s.loop else np.minimum(abs(t-k),n-1-abs(t-k))) for k in s.keys];M=np.array([[w[k] for w in s.w] for k in s.keys])
        if s.loop: s.keys=s.keys[:-1];s.w=s.w[:-1];M=M[:-1,:-1]
        s.W=np.stack(s.w,1)@np.linalg.pinv(M)   # cardinal bumps: 1 at their key, 0 at the others
    def v(s,x,pin=None):
        if s.n<8: return x
        x=np.asarray(x,float);p_=x if pin is None else pin;q=gaussian_filter1d(x[:-1],s.sg,axis=0,mode='wrap') if s.loop else gaussian_filter1d(x,s.sg,axis=0,mode='nearest')
        if s.loop: q=np.concatenate([q,q[:1]])
        return q+np.tensordot(s.W,(p_-q)[s.keys],1)
    def R(s,A,B):   # B = A @ D, with D filtered
        if s.n<8: return B
        D=tr(A)@B;q=Ro.from_matrix(D).as_quat();sg_=np.sign((q[1:]*q[:-1]).sum(1));sg_[sg_==0]=1;q[1:]*=np.cumprod(sg_)[:,None];
        if s.loop and q[0]@q[-1]<0: return B   # turned all the way round: leave it
        q=s.v(q);return A@Ro.from_quat(q/np.linalg.norm(q,axis=1,keepdims=True)).as_matrix()
S0=None
def base():
    global S0
    if S0 is None: S0=Body('/home/claude/work/FC/rig.npz')
    return S0
STY0=dict(lean=0,pelvis=0,neck=0,head=0,sh_fw=0,sh_up=0,hip_yaw=1,hip_roll=1,sway=1,tho_yaw=1,tho_roll=1,head_yaw=1,swing=1,elbow=0,abd=0,hrot=0,toe=0,width=0,stride=1,crouch=0,fing=0)
def gain(x,k,a): return x+(k-1)*a*np.tanh(x/a)
def cross(M,xs,want):
    """first x of a growing table M(n,m) where it reaches want (clamped to the ends)"""
    want=np.minimum(want,M[:,-1]-1e-3);n,m=M.shape;j=np.clip((M<want[:,None]).sum(1),1,m-1);i=np.arange(n);a,b=M[i,j-1],M[i,j];return xs[j-1]+(xs[j]-xs[j-1])*np.clip((want-a)/np.maximum(b-a,1e-7),0,1)
def leg_ik(s,G,P,DR,A,hx):
    """P hip-centre, DR pelvis delta, A ankle targets, hx knee hinge per side -> thigh and shin rotations; returns ankle really reached"""
    R={}
    for k,F in FULL.items():
        Hp=P+mc(DR,s.RH[s.I[F+'UpperLeg']]-s.hc);d=A[k]-Hp;D=np.linalg.norm(d,axis=1);a,b=s.LT[k],s.LS[k];M_=(a+b)*.9990;q_=(a+b)*.0035;D2=M_-q_*np.logaddexp(0,(M_-D)/q_);e=unit(d);x=(a*a-b*b+D2*D2)/(2*D2);h=np.sqrt(np.maximum(a*a-x*x,0));X=unit(hx[k]-(hx[k]*e).sum(1,keepdims=True)*e);fw=np.cross(X,e);kn=Hp+e*x[:,None]+fw*h[:,None];an=Hp+e*D2[:,None];fr=lambda y:(lambda y:np.stack([X,y,np.cross(X,y)],-1))(unit(y));G[:,s.I[F+'UpperLeg']]=fr(kn-Hp);G[:,s.I[F+'LowerLeg']]=fr(an-kn);G[:,s.I[F+'KneeHelper']]=slerp(G[:,s.I[F+'UpperLeg']],G[:,s.I[F+'LowerLeg']],.5);R[k]=D/(a+b)
    return R
def fingers(S,T,Gs,G):
    """fingers, sockets and helper bones from the arms already placed"""
    I,J=S.I,T.I
    for k,F in FULL.items():
        h0,h1=I[F+'Hand'],J[F+'Hand']
        for b in FING+['x']:
            if b=='x':
                nm='WeaponSocket_'+k;G[:,J[nm]]=G[:,h1]@(T.RR[h1].T@T.RR[J[nm]]);continue
            i,j=I[F+b],J[F+b];p,q=S.par[i],T.par[j];bs=(S.RR[p].T@S.RR[i]).T@(tr(Gs[:,p])@Gs[:,i]);G[:,j]=G[:,q]@(T.RR[q].T@T.RR[j])@T.FC[F+b]@bs
        b=F+'LowerArmTwist';rl=tr(G[:,J[F+'LowerArm']]@(T.RR[J[F+'LowerArm']].T@T.RR[h1]))@G[:,h1];qt=Ro.from_matrix(rl).as_quat();tw=2*np.degrees(np.arctan2(qt[:,1],qt[:,3]));tw=(tw+180)%360-180;G[:,J[b]]=G[:,J[F+'LowerArm']]@ax(tw*.6,(0,1,0))@(T.RR[J[F+'LowerArm']].T@T.RR[J[b]]);G[:,J[F+'ElbowHelper']]=slerp(G[:,J[F+'UpperArm']],G[:,J[F+'LowerArm']],.5)
def retarget(d,T,st=None,arms=True,dbg=None,sm=None):
    """d: dict with G,H (humano 01); T: Body of the target; st: style. returns G,H,info"""
    S=base();st={**STY0,**(st or {})};I=S.I;J=T.I;Gs=np.asarray(d['G'],float);Hs=np.asarray(d['H'],float);n=len(Gs);s_=T.leg/S.leg;k_=st['stride'];info={}
    sm=sm or Smooth(Gs,d.get('keys',()));back=lambda b:Gs[:,I[b]]@S.RR[I[b]].T@T.RR[J[b]]
    Z=Gs[:,0]@S.RR[0].T;r=Hs[:,0];Zt=tr(Z);D=lambda b:Gs[:,I[b]]@S.RR[I[b]].T
    Dh,Du=D('Hips'),D('UpperChest');Ps=Hs[:,I['Hips']]+mc(Dh,S.hc-S.RH[I['Hips']]);ups=Du[:,2,2];u=ss((Ps[:,2]/S.hc[2]-.42)/.32)*ss((ups-.35)/.45)   # 1 standing, 0 on the floor
    # ---- trunk
    yh,rh,ph=eul(Zt@Dh);yu,ru,pu=eul(Zt@Du);dyu=(yu-yh+180)%360-180
    yh2=yh+u*(gain(yh,st['hip_yaw'],9)-yh);rh2=rh+u*(gain(rh,st['hip_roll'],6)-rh);ph2=ph-u*st['pelvis']
    yu2=yu+u*(gain(dyu,st['tho_yaw'],12)-dyu);ru2=ru+u*(gain(ru,st['tho_roll'],6)-ru);pu2=pu-u*st['lean'] if True else pu
    # eul pitch: rotation about +x; leaning forward is a positive turn about +x seen from her left? checked below
    sx=S_FWD;ph2=ph+sx*u*st['pelvis'];pu2=pu+sx*u*st['lean']
    Dh2=Z@meul(yh2,rh2,ph2);Du2=Z@meul(yu2,ru2,pu2);Qh=Dh2@tr(Dh);Qu=Du2@tr(Du);G=np.zeros((n,len(T.N),3,3));G[:,0]=Z@T.RR[0];I3=np.tile(np.eye(3),(n,1,1))
    def put(b,DD): G[:,J[b]]=DD@T.RR[J[b]]
    put('Hips',Dh2);put('Spine',slerp(Qh,Qu,.35)@D('Spine'));put('Chest',slerp(Qh,Qu,.7)@D('Chest'));put('UpperChest',Du2)
    Dhd=D('Head');yd,rd,pd=eul(Zt@Dhd);dy=(yd-yu+180)%360-180;keep=.12   # the eyes stay near the horizon: only a part of the stoop reaches the head
    Hd2=Z@meul(yd+u*(gain(dy,st['head_yaw'],20)-dy),rd,pd+sx*u*(st['head']+keep*st['lean']))
    Dn=D('Neck');Qd=Hd2@tr(Dhd);put('Neck',ax(sx*u*st['neck'],(1,0,0)) @ I3 @ slerp(Qu,Qd,.45)@Dn if False else (Z@rx(sx*u*st['neck'])@Zt)@slerp(Qu,Qd,.45)@Dn);put('Head',Hd2)
    # ---- pelvis path and feet
    lat=mv(Zt,Ps-r);x2=lat[:,0]+u*(gain(lat[:,0],st['sway'],.05)-lat[:,0]);P=Ps*np.array([k_*s_,k_*s_,s_])+mv(Z,np.stack([(x2-lat[:,0])*s_,0*x2,0*x2],1));root=r*np.array([k_*s_,k_*s_,s_])
    # lying or sitting: hips, back and head rest on the floor as hers did, whatever the thickness of the body
    info['piso']=0.
    lo={q:S.low(q,Gs,Hs) for q in('cad','pec','cab')};ws={q:ss((.075-lo[q])/.055) for q in lo}
    if max(w_.max() for w_ in ws.values())>.01:
        tb=['Spine','Chest','UpperChest','LeftShoulder','RightShoulder','Neck','Head'];tilt=lambda a,b_:None
        for it in range(4):
            hips_=P-mc(Dh2,T.hc-T.RH[J['Hips']]);Ht=T.fk(G,root,hips_)
            for k_s,F in FULL.items(): G[:,J[F+'Shoulder']]=G[:,J['UpperChest']]@T.RR[J['UpperChest']].T@T.RR[J[F+'Shoulder']]
            e={q:(lo[q]*s_-T.low(q,G,Ht))*ws[q] for q in lo};base_=e['cad']+(1-ws['cad'])*np.maximum(e['pec'],0)*.5;P[:,2]+=base_;e['pec']=e['pec']-base_*ws['pec'];
            # raise or lower the chest by turning the spine round the horizontal axis across it
            def turn(a,b,err,names,wt,mx):
                v=Ht[:,J[b]]-Ht[:,J[a]];v=v*[1,1,0];L=np.linalg.norm(v,axis=1);ax_=unit(np.stack([v[:,1],-v[:,0],0*L],1));ang=np.degrees(np.clip(err/np.maximum(L,.12),-.5,.5))
                for nm_,w_ in zip(names,wt): G[:,J[nm_]]=rv(ax_*(np.clip(ang,-mx,mx)*w_)[:,None])@G[:,J[nm_]]
                return ang
            cu=turn('Hips','Neck',e['pec']*ws['cad']+(1-ws['cad'])*e['pec']*.5,['Spine','Chest','UpperChest','Neck','Head'],[.4,.75,1,1,1],9)
            Ht=T.fk(G,root,P-mc(Dh2,T.hc-T.RH[J['Hips']]));eh=(np.maximum(lo['cab'],0)*s_-T.low('cab',G,Ht))*ws['cab'];turn('Neck','Head',eh*.7,['Neck','Head'],[.7,1.],9.)
            info['piso']=max(info['piso'],float(np.abs(base_).max()))
        for b in tb:
            if 'Shoulder' not in b: G[:,J[b]]=sm.R(back(b),G[:,J[b]])
        o_=Ps*np.array([k_*s_,k_*s_,s_]);P=o_+mv(Z,sm.v(mv(Zt,P-o_)))
        Du2=G[:,J['UpperChest']]@T.RR[J['UpperChest']].T
    A,hx,cl,pl,kn,Dg={}, {}, {}, {}, {}, {}
    dw=T.wx+st['width']+.6*((T.RH[J['LeftUpperLeg']][0]-s_*S.RH[I['LeftUpperLeg']][0]))
    for k,F in FULL.items():
        f,t=I[F+'Foot'],I[F+'Toes'];DF=Gs[:,f]@S.FL[k].T;tz=rz(u*SG[k]*st['toe']);DF2=tz@DF;Gf=DF2@T.F0[k];bend=S.T0[k].T@(tr(Gs[:,f])@Gs[:,t])   # toe bend against the rest pose, in the axes of the toe bone
        bend=tr(np.tile(S.TB[k],(n,1,1)))@bend;G[:,J[F+'Foot']]=Gf;G[:,J[F+'Toes']]=Gf@T.T0[k]@bend
        sx_=DF[:,:,0]*[1,1,0];ln=np.linalg.norm(sx_,axis=1,keepdims=True);sd=sx_/np.maximum(ln,.35);ball=Hs[:,t]*[k_*s_,k_*s_,0]+sd*SG[k]*dw;a=ball-mc(Gf@T.RR[J[F+'Foot']].T,T.RH[J[F+'Toes']]-T.RH[J[F+'Foot']]);a[:,2]=0
        cs=S.clear(k,Gs,Hs);H_=np.zeros((n,len(T.N),3));H_[:,J[F+'Foot']]=a;H_[:,J[F+'Toes']]=a+mc(Gf@T.RR[J[F+'Foot']].T,T.RH[J[F+'Toes']]-T.RH[J[F+'Foot']]);ct=T.clear(k,G,H_);a[:,2]=np.where(cs>0,cs*s_,cs)-ct
        kv=np.einsum('ni,ni->n',Gs[:,I[F+'UpperLeg'],:,1],Gs[:,I[F+'LowerLeg'],:,1]);kn[k]=np.arccos(np.clip(kv,-1,1));cl[k]=cs;flat=ss((DF[:,2,2]-.8)/.17)*ss((.05-cs)/.04)
        q=Qh if 0 else I3;hx[k]=mv(rz(u*SG[k]*st['toe']*.7),Gs[:,I[F+'UpperLeg'],:,0]);pl[k]=flat
        # on the floor the legs follow the pelvis, not the marks (shorter steps must not bend a lying leg)
        Hp=P+mc(Dh2,T.RH[J[F+'UpperLeg']]-T.hc);fk=Hp+Gs[:,I[F+'UpperLeg'],:,1]*T.LT[k]+Gs[:,I[F+'LowerLeg'],:,1]*T.LS[k];wf=((1-u)*(1-flat))[:,None];a[:,:2]=a[:,:2]*(1-wf)+fk[:,:2]*wf;A[k]=a
    # pelvis height: the leg that carries the weight keeps the knee bend of the capture
    w={k:np.exp(-np.maximum(cl[k],0)/.018)+.02 for k in'LR'}
    for it in range(3):
        num=0
        for k,F in FULL.items():
            a,b=T.LT[k],T.LS[k];Ds=np.sqrt(a*a+b*b+2*a*b*np.cos(kn[k]));Hp=P+mc(Dh2,T.RH[J[F+'UpperLeg']]-T.hc);dx=np.linalg.norm((A[k]-Hp)[:,:2],axis=1);h=np.sqrt(np.maximum(Ds**2-dx**2,(.25*Ds)**2));num=num+w[k]*(A[k][:,2]+h-Hp[:,2])
        dz=num/(w['L']+w['R'])
        if it==0: P[:,2]+=u*(dz-st['crouch'])
        # never beyond the reach of a planted leg
        need=[]
        for k,F in FULL.items():
            Hp=P+mc(Dh2,T.RH[J[F+'UpperLeg']]-T.hc);dv=A[k]-Hp;dx=np.linalg.norm(dv[:,:2],axis=1);mx=(T.LT[k]+T.LS[k])*.9955;h=np.sqrt(np.maximum(mx*mx-dx*dx,.01));over=-dv[:,2]-h;need.append(.004*np.logaddexp(0,over/.004)*(1-ss((cl[k]-.10)/.16)))
        P[:,2]-=u*np.maximum(*need) if it else 0
    o_=Ps*np.array([k_*s_,k_*s_,s_]);P=o_+mv(Z,sm.v(mv(Zt,P-o_)))
    WK={}
    for k,F in FULL.items():   # a leg high in the air (kicks, running) keeps its own angles, whatever the length of the leg
        Hp=P+mc(Dh2,T.RH[J[F+'UpperLeg']]-T.hc);wk=sm.v(ss((cl[k]-.10)/.16))[:,None];WK[k]=wk[:,0];A[k]=A[k]*(1-wk)+(Hp+Gs[:,I[F+'UpperLeg'],:,1]*T.LT[k]+Gs[:,I[F+'LowerLeg'],:,1]*T.LS[k])*wk
    for k,F in FULL.items(): tv=mc(G[:,J[F+'Foot']]@T.RR[J[F+'Foot']].T,T.RH[J[F+'Toes']]-T.RH[J[F+'Foot']]);o_=Hs[:,I[F+'Toes']]*np.array([k_*s_,k_*s_,s_]);A[k]=o_+mv(Z,sm.v(mv(Zt,A[k]+tv-o_)))-tv   # seen from the ball of the foot, which is what stays planted
    hips=P-mc(Dh2,T.hc-T.RH[J['Hips']]);info['alcance']={k:float(v.max()) for k,v in leg_ik(T,G,P,Dh2,A,hx).items()}
    for k,F in FULL.items():
        for b in('UpperLeg','LowerLeg'): G[:,J[F+b]]=slerp(G[:,J[F+b]],Gs[:,I[F+b]],WK[k])
        G[:,J[F+'KneeHelper']]=slerp(G[:,J[F+'UpperLeg']],G[:,J[F+'LowerLeg']],.5)
    # ---- arms: first the captured swing on the new shoulders
    hgs={}
    def th(M): return tr(Du)@M
    for k,F in FULL.items():
        sg=SG[k];C=tr(Du)@D(F+'Shoulder');C=rz(np.full(n,-sg*0.))@C;csty=rz(u*sg*-st['sh_fw'])@ry(u*sg*-st['sh_up']);put(F+'Shoulder',Du2@csty@C)
        ua,la=th(Gs[:,I[F+'UpperArm']]),th(Gs[:,I[F+'LowerArm']]);hd=tr(Gs[:,I[F+'LowerArm']])@Gs[:,I[F+'Hand']]
        v=ua[:,:,1];hang=ss((-v[:,2]-.45)/.35)*u;fl=np.degrees(np.arctan2(-v[:,1],np.maximum(-v[:,2],.05)));dfl=(gain(fl-2,st['swing'],16)-(fl-2))*hang
        el=np.degrees(np.arccos(np.clip((ua[:,:,1]*la[:,:,1]).sum(1),-1,1)));hinge=ua[:,:,0]
        hgs[k]=hang;M=ry(-sg*hang*st['abd'])@rx(-dfl);ua2=M@ua;axh=ua2[:,:,0];de=st['elbow']*hang*ss((95-el)/50);sgn=np.sign(((np.cross(ua[:,:,1],la[:,:,1])*hinge).sum(1)).mean()) or 1.;la2=rv(axh*(sgn*de)[:,None])@M@la
        hr=rv(-ua2[:,:,1]*(0*de)[:,None]) if not st['hrot'] else rv(ua2[:,:,1]*(hang*st['hrot']*sg)[:,None]);ua2=hr@ua2;la2=hr@la2
        G[:,J[F+'UpperArm']]=Du2@ua2;G[:,J[F+'LowerArm']]=Du2@la2;G[:,J[F+'Hand']]=G[:,J[F+'LowerArm']]@(T.RR[J[F+'LowerArm']].T@T.RR[J[F+'Hand']])@(S.RR[I[F+'Hand']].T@S.RR[I[F+'LowerArm']])@hd if False else G[:,J[F+'LowerArm']]@hd@(S.RR[I[F+'Hand']].T@T.RR[J[F+'Hand']])
    H=T.fk(G,root,hips);XS=np.array([-14,-10,-7,-4,-2,0,2,4,7,10,14,19,25.]);info['abre']={}
    if arms:
        for k,F in FULL.items():
            sg=SG[k];iA,iE,iW=(I[F+x] for x in('UpperArm','LowerArm','Hand'));ps,rs=S.armpts(k,Hs[:,iA],Hs[:,iE],Hs[:,iW],Gs[:,iW])
            def gaps(B,GG,HH,p,rr): g1=B.gaptrunk(B.totrunk(GG,HH,p))[0];g2=B.gapthigh(GG,HH,p);return np.minimum(np.minimum(g1,g2),p[...,2])-rr
            # ease of each part, in the same order; only what is close matters
            K=S.armpts(k,Hs[:,iA],Hs[:,iE],Hs[:,iW],Gs[:,iW])[0][:,5:6];lt_=S.totrunk(Gs,Hs,K);g,tt,zz=S.gaptrunk(lt_);g=g[:,0]-rs[5];el=np.degrees(np.arccos(np.clip((Gs[:,iA,:,1]*Gs[:,iE,:,1]).sum(1),-1,1)));wb=np.maximum(ss((.085-g)/.06)*ss((el-50)/25),ss((.20-g)/.08)*ss((np.cos(tt[:,0])-.1)/.4)*ss((.09-sg*lt_[:,0,0])/.08)*ss((1.32-lt_[:,0,2])/.10))
            gh,a_,b_=S.gaphead(Gs,Hs,K);gh=gh[:,0]-rs[5];wh=ss((.075-gh)/.06);Ks=K[:,0];wz=ss((.13-Ks[:,2])/.09);wb=wb*(1-wh);ctc=np.minimum(wb+wh+wz,1.)
            gs=gaps(S,Gs,Hs,ps,rs);sel=slice(1,6);ms=softmin(gs[:,sel],.006)
            A0,E0,W0=H[:,J[F+'UpperArm']],H[:,J[F+'LowerArm']],H[:,J[F+'Hand']];Hd0=G[:,J[F+'Hand']];AX=Du2@np.array([0,1.,0]);M=[]
            for x in XS:
                Q=rv(AX*(-sg*x));q,rt=T.armpts(k,A0,A0+mv(Q,E0-A0),A0+mv(Q,W0-A0),Q@Hd0);M.append(softmin(gaps(T,G,H,q,rt)[:,sel],.006))
            M=np.stack(M,1);c0=int(np.argmin(np.abs(XS)));m0=M[:,c0];want=np.minimum(np.maximum(ms,np.minimum(.002,ms+.008)),.10);want=np.maximum(want+.30*np.sin(np.radians(st['abd']))*hgs[k],np.minimum(want,.003))
            # too close: open until the ease of humano 01 is back; too far: close, only an arm that hangs
            up_=np.maximum.accumulate(M[:,c0:]+np.linspace(0,1e-5,len(XS)-c0),axis=1);xo=cross(up_,XS[c0:],want)
            dn=np.minimum.accumulate(M[:,c0::-1]-np.linspace(0,1e-5,c0+1),axis=1);xc=-cross(-dn,-XS[c0::-1],-want)
            vz=-tr(Du2)[:,2,:]@np.zeros(3) if 0 else -np.einsum('nj,nj->n',Du2[:,:,2],unit(E0-A0));hg=ss((vz-.45)/.35)*u;x=np.where(m0<want,xo*ss((.10-m0)/.05),xc*hg*ss((.10-ms)/.05));x=np.clip(x,-9,25)*(1-ctc);info['abre'][k]=(round(float(x.min()),1),round(float(x.max()),1))
            Q=rv(AX*(-sg*x)[:,None]);Ef=A0+mv(Q,E0-A0);Wf=A0+mv(Q,W0-A0);Hf=Q@Hd0
            # hand on the body, the head or the floor: same place of the new surface
            zt=np.interp(zz,[S.RH[I[b]][2] for b in('Hips','Spine','Chest','UpperChest','Neck')],[T.RH[J[b]][2] for b in('Hips','Spine','Chest','UpperChest','Neck')]);zt=np.where(zz<S.RH[I['Hips']][2],zz-S.RH[I['Hips']][2]+T.RH[J['Hips']][2],zt);
            def onbody(t_): rad=bil(T.trunk,t_/(2*np.pi)*NT,(zt-T.z0)/(T.z1-T.z0)*(NZ-1))+(g+T.rad[k]['kn'])[:,None];return T.fromtrunk(G,H,np.stack([rad*np.sin(t_),np.interp(zt,T.zc,T.yc)-rad*np.cos(t_),zt],-1))[:,0]
            # a wide trunk and a short arm: the hand goes as far round as the same bend of the elbow allows
            ofk=mc(Hf@T.RR[J[F+'Hand']].T,T.RH[J[F+'MiddleProximal']]-T.RH[J[F+'Hand']]);ext=np.linalg.norm(Hs[:,iW]-Hs[:,iA],axis=1)/(S.UA[k]+S.FA[k]);XT=np.radians([0,10,20,30,42,55.]);DT=np.stack([np.linalg.norm(onbody(tt+sg*q)-ofk-A0,axis=1) for q in XT],1)/(T.UA[k]+T.FA[k]);sh_=cross(np.maximum.accumulate(-DT+np.linspace(0,1e-5,6),axis=1),XT,-np.minimum(ext+.01,.97));sh_=sm.v(sh_)*ss((-sg*np.sin(tt[:,0])+.35)/.4);Kb=onbody(tt+sg*sh_[:,None]);Hf=rv(AX*(sg*.8*np.degrees(sh_)*wb)[:,None])@Hf;info.setdefault('corre',{})[k]=round(float(np.degrees((sh_*(wb>.3)).max())))
            rr=bil(T.head,a_/(2*np.pi)*NT,(b_/np.pi+.5)*(NZ-1))[:,0]+gh+T.rad[k]['kn'];a_,b_=a_[:,0],b_[:,0];l=np.stack([rr*np.cos(b_)*np.sin(a_),-rr*np.cos(b_)*np.cos(a_),rr*np.sin(b_)],-1)+T.hcen-T.RH[J['Head']];Kh=H[:,J['Head']]+mv(G[:,J['Head']]@T.RR[J['Head']].T,l)
            Kf=Ks*[k_*s_,k_*s_,1.]+(P-Ps*[k_*s_,k_*s_,1.])*[1,1,0]*(0);Kf[:,2]=Ks[:,2]
            off=mc(Hf@T.RR[J[F+'Hand']].T,T.RH[J[F+'MiddleProximal']]-T.RH[J[F+'Hand']]);Wt=Wf.copy();wsum=np.maximum(wb+wh+wz,1.);c=np.zeros(n)
            for ww,KK in((wb,Kb),(wh,Kh),(wz,Kf)): Wt=Wt+((KK-off)-Wf)*(ww/wsum)[:,None];c=c+ww/wsum
            # two bones to the wrist; the elbow keeps its side and, if it must, opens. A forearm that crosses a wider belly goes over it: the wrist comes out as much as needed
            a,b=T.UA[k],T.FA[k];hs=mv(Q,G[:,J[F+'UpperArm'],:,0]);pl_=np.cross(Ef-A0,Wf-Ef);nn=np.linalg.norm(pl_,axis=1);m_=nn>.02;sgn=1.;ELB[k]=sgn;out=Du2[:,:,0]*sg;info.setdefault('mano',{})[k]=round(float(c.max()),2)
            cs_=np.maximum(c,ss((.17-Hs[:,iE,2])/.08));XE=np.array([0,8,16,26,38,52.]);gse=softmin(gs[:,0:4],.006);push=np.zeros((n,3));wantf=np.clip(gs[:,2:5],-.02,.01);rf=np.array([T.rad[k][z] for z in('f1','f2','wr')]);crossing=c*ss((el-45)/25)*u
            for it in range(5):
                Wp=Wt+mv(Du2,push);dv=Wp-A0;Dd=np.linalg.norm(dv,axis=1);D2=np.minimum(Dd,(a+b)*.9985);D2=np.maximum(D2,abs(a-b)+.03);e=unit(dv);xx=(a*a-b*b+D2*D2)/(2*D2);hh=np.sqrt(np.maximum(a*a-xx*xx,0));po=np.cross(e,hs*sgn);po=unit(po-(po*e).sum(1,keepdims=True)*e)
                oo=out-(out*e).sum(1,keepdims=True)*e;oo=oo/np.maximum(np.linalg.norm(oo,axis=1,keepdims=True),.25);co_=(po*oo).sum(1);dl=np.degrees(np.arctan2(np.linalg.norm(oo-co_[:,None]*po,axis=1),co_));tg=oo-co_[:,None]*po;tg=tg/np.maximum(np.linalg.norm(tg,axis=1,keepdims=True),.25)
                def elb(ang):
                    x_=np.radians(dl*np.tanh(np.reshape(ang,-1)*np.ones(n)/np.maximum(dl,8.)));q_=unit(po*np.cos(x_)[:,None]+tg*np.sin(x_)[:,None]);return A0+e*xx[:,None]+q_*hh[:,None]
                We=A0+e*D2[:,None];gg=[]
                for q in XE: E1=elb(q);pp=np.stack([A0*.3+E1*.7,E1,E1*.65+We*.35,E1*.33+We*.67],1);gg.append(softmin(gaps(T,G,H,pp,np.array([T.rad[k][z] for z in('ua','el','f1','f2')])),.006))
                gg=np.maximum.accumulate(np.stack(gg,1)+np.linspace(0,1e-5,len(XE)),axis=1);sw=cross(gg,XE,np.minimum(gse,.04))*cs_;E1=elb(sm.v(sw))
                if it==4 or crossing.max()<.01: break
                pf=np.stack([E1*.65+We*.35,E1*.33+We*.67,E1*.1+We*.9],1);gt,th_,_=T.gaptrunk(T.totrunk(G,H,pf));de=np.maximum(wantf-(gt-rf),0);im=(de/np.maximum(de.sum(1,keepdims=True),1e-4));am=np.sqrt((de**2).sum(1)/np.maximum(de.sum(1),1e-4)*de.max(1));dr=np.stack([(np.sin(th_)*im).sum(1),-(np.cos(th_)*im).sum(1),0*am],1);push=push+dr*(am*crossing)[:,None]*1.1;push=sm.v(push)
            # leaning on an elbow: a longer arm must not go through the floor
            lw=(1-u);ze=T.rad[k]['el']*.8+np.minimum(Hs[:,iE,2]-S.rad[k]['el']*.8,0);dz=sm.v(.004*np.logaddexp(0,(ze-E1[:,2])/.004)*lw)
            if dz.max()>.002:
                v_=E1-A0;z_=np.clip(v_[:,2]+dz,-a*.999,a*.999);hl=np.linalg.norm(v_[:,:2],axis=1);hv=v_[:,:2]/np.maximum(hl,.02)[:,None];hv=hv/np.maximum(np.linalg.norm(hv,axis=1,keepdims=True),1e-6);E2=A0+np.concatenate([hv*np.sqrt(np.maximum(a*a-z_*z_,0))[:,None],z_[:,None]],1);ws_=ss(dz/.01)[:,None];E1=A0+unit((E2-A0)*ws_+(E1-A0)*(1-ws_))*a;We=E1+unit(We-E1)*b;info.setdefault('codo_sube',{})[k]=round(float(dz.max()),3)
            if crossing.max()>.01: info.setdefault('sobre',{})[k]=round(float(np.linalg.norm(push,axis=1).max()),3)
            # rotations: hinge as captured
            pl_=np.cross(E1-A0,We-E1);ho=hs;nn=np.linalg.norm(pl_,axis=1)
            wq=ss((np.degrees(np.arcsin(np.clip(nn/(a*b),0,1)))-4)/10)[:,None];X=unit(unit(pl_)*sgn*wq+ho*(1-wq))
            def fr(y): y=unit(y);x_=unit(X-(X*y).sum(1,keepdims=True)*y);return np.stack([x_,y,np.cross(x_,y)],-1)
            oldL=Q@G[:,J[F+'LowerArm']];G[:,J[F+'UpperArm']]=fr(E1-A0);nl=fr(We-E1);G[:,J[F+'LowerArm']]=nl
            # the palm keeps its orientation against the surface when it touches, and follows the forearm when it does not
            G[:,J[F+'Hand']]=slerp(nl@tr(oldL)@Hf,Hf,c)
    for F in FULL.values():
        for b in('UpperArm','LowerArm','Hand'): G[:,J[F+b]]=sm.R(back(F+b),G[:,J[F+b]])
    fingers(S,T,Gs,G)
    # falling or leaning: the whole arm is lifted from the shoulder until elbow, palm and fingers stay on the floor and not under it
    tips=('ThumbDistal','IndexDistal','MiddleDistal','RingDistal','LittleDistal','IndexIntermediate','MiddleIntermediate','ThumbProximal')
    def lowest(B,g_,h_,F,k):
        z=[h_[:,B.I[F+'LowerArm'],2]-.8*B.rad[k]['el'],h_[:,B.I[F+'Hand'],2]-.8*B.rad[k]['wr']]
        for t_ in tips: i=B.I[F+t_];z.append(h_[:,i,2]-.009);z.append((h_[:,i]+mc(g_[:,i]@B.RR[i].T,B.RT[i]-B.RH[i]))[:,2]-.007)
        return np.stack(z,1)
    if (1-u).max()>.3:
        for it in range(4):
            H=T.fk(G,root,hips)
            for k,F in FULL.items():
                zs,zt=lowest(S,Gs,Hs,F,k),lowest(T,G,H,F,k);nd=(np.minimum(zs,0)-zt).max(1);nd=.002*np.logaddexp(0,nd/.002)*ss((.16-zs.min(1))/.08)
                d_=sm.v(maximum_filter1d(nd,7),nd);v_=H[:,J[F+'Hand']]-H[:,J[F+'UpperArm']];L_=np.linalg.norm(v_[:,:2],axis=1);ax_=np.stack([v_[:,1],-v_[:,0],0*L_],1)/np.maximum(L_,.05)[:,None];an=np.degrees(np.clip(d_/np.maximum(L_,.18),0,.5));Q=rv(ax_*an[:,None])
                for b in T.N:
                    if b.startswith(F) and b[len(F):].startswith(('UpperArm','LowerArm','Hand','Elbow','Thumb','Index','Middle','Ring','Little')) or b=='WeaponSocket_'+k: G[:,J[b]]=Q@G[:,J[b]]
    H=T.fk(G,root,hips)
    if dbg is not None: dbg.update(u=u,P=P,A=A,cl=cl)
    return G,H,info
S_FWD=1.;ELB={}
def calib():
    """things read once from humano 01: her boots as they stand in Idle, her relaxed fingers"""
    S=base()
    if hasattr(S,'FL'): return S
    d=np.load('/home/claude/work/M/cmp/Idle.npz');g=d['G'][0].astype(float);S.FL,S.TB={},{}
    for k,F in FULL.items():
        f,t=S.I[F+'Foot'],S.I[F+'Toes'];S.FL[k]=S.F0[k];S.TB[k]=np.eye(3)   # the level frame measured on the sole
    return S
def target(n):
    S=calib();T=Body(f'{HW}{n}/rig.npz') if n!='01' else S
    # fingers: same closing in the end, whatever the curl of the original mesh
    T.FC={};T.wx=json.load(open(f'{HW}{n}/ancho.json')) if n!='01' and os.path.exists(f'{HW}{n}/ancho.json') else 0.
    def curl(B,F,b):
        i=B.I[F+b];p=B.par[i];q=B.RR[p].T@B.RR[i];return q
    for F in FULL.values():
        for f in('Index','Middle','Ring','Little'):
            for j,sgm in enumerate(('Proximal','Intermediate','Distal')):
                b=f+sgm;h=F+'Hand'
                def flex(B):   # angle of this phalanx against the previous one (the palm for the first), + closes
                    i=B.I[F+b];pr=B.I[h] if j==0 else B.par[i];a=B.RT[B.par[i]]-B.RH[B.par[i]] if j else B.RH[B.I[F+f+'Proximal']]-B.RH[B.I[h]];c=B.RT[i]-B.RH[i];x=B.RR[i][:,0];a,c=unit(a),unit(c);return np.degrees(np.arctan2(np.cross(a,c)@x,a@c))
                T.FC[F+b]=Ro.from_euler('x',np.clip(flex(S)-flex(T),-14,14)*.8,degrees=True).as_matrix()
        for b in('ThumbMetacarpal','ThumbProximal','ThumbDistal'): T.FC[F+b]=np.eye(3)
    return T
def layer(d,T):
    S=calib();Gs=np.asarray(d['G'],float);n=len(Gs);G=np.einsum('nbij,bkj,bkl->nbil',Gs,S.RR,T.RR);H=T.fk(G,np.zeros((n,3)),np.tile(T.RH[T.I['Hips']],(n,1)));return G,H
