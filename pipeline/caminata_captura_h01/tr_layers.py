"""additive layers of the fear batch, MADE BY HAND (no capture brings breathing): Breath_Calm, Breath_Heavy (long irregular loops) and the look poses Look_Left, Look_Right, Look_Up, Look_Down.
Same form as the weapon layers: local pose = rest * difference, bones from the spine up, nothing at the reference pose.     tr_layers.py outdir"""
import sys;_o=sys.argv[1];sys.argv=['x','/tmp'];sys.path.insert(0,'/home/claude/scripts');import os,json;os.environ.setdefault('W_','/home/claude/work/N/')
import numpy as np;from scipy.spatial.transform import Rotation as Ro;from scipy.ndimage import gaussian_filter1d as gf
from compose import N,I,par,RR,RH
UP=[str(x) for x in np.load('/home/claude/work/N/capas/Add_Pistol_Aim_Fire.npz')['huesos']];os.makedirs(_o,exist_ok=True);ex=lambda a:Ro.from_rotvec(np.radians(a)).as_matrix()
IG=np.load('/home/claude/work/N/cmp/Idle.npz')['G'][0].astype(float)
def write(nm,n,Q,**k):
    """Q: bone -> world rotation vectors (degrees, n x 3) at the rest pose, parent still"""
    g=np.tile(RR,(n,1,1,1)).astype(float);h=np.tile(RH,(n,1,1)).astype(float)
    for b in UP:
        i=I[b];p=par[i];L=RR[p].T@RR[i];d=np.tile(np.eye(3),(n,1,1))
        if b in Q: q=ex(Q[b]);d=np.einsum('ji,njk,kl->nil',RR[i],q,RR[i])
        elif b.endswith('UpperArm') and b.replace('UpperArm','Shoulder') in Q:   # the arm keeps hanging while the collarbone rises (for the arm of Idle)
            s=I[b.replace('UpperArm','Shoulder')];q=np.einsum('ji,njk,kl->nil',RR[s],ex(Q[N[s]]),RR[s]);Lb=IG[s].T@IG[i];d=np.einsum('ji,nkj,kl->nil',Lb,q,Lb)
        g[:,i]=g[:,p]@L@d;h[:,i]=h[:,p]+np.einsum('nij,j->ni',g[:,p]@RR[p].T,RH[i]-RH[p])
    np.savez(f'{_o}/{nm}.npz',names=N,G=g.astype(np.float32),H=h,fps=120.,TV=np.zeros(3),travel=0.,huesos=UP,aditiva=1,a_mano=1,**k);print(nm,n-1,'cuadros',round((n-1)/120,2),'s')
def breaths(B):
    """B: (inhale s, hold s, exhale s, pause s, amplitude). In: quick at first, rounded at the top; out: falls fast and then lets go slowly"""
    v=[];a0=0.
    for i,(ti,th,te,tp,a,*_r) in enumerate(B):
        x=np.arange(round(ti*120))/round(ti*120);v+=list(a0+(a-a0)*np.sin(np.pi/2*x**.85)**1.6);v+=[a]*round(th*120);r=0. if i==len(B)-1 else B[i][5] if len(B[i])>5 else 0.
        x=np.arange(round(te*120))/round(te*120);v+=list(r+(a-r)*(np.exp(-3.*x)-np.exp(-3.))/(1-np.exp(-3.)));v+=[r]*round(tp*120);a0=r
    if len(v)%2: v.append(v[-1])
    return np.array(v)
def cyc(v,s): w=gf(v,s,mode='wrap');w=w-w.min();return np.r_[w,w[:1]]
def breathing(nm,B,A,sg,lag):
    v=breaths(B);k0=0;w=cyc(v,sg);w=np.r_[np.roll(w[:-1],-int(np.argmin(w[:-1]))),0];w=w/1.;m=len(w);dl=lambda s:np.r_[np.roll(w[:-1],int(s*120)),0];z=np.zeros(m);r=lambda x,y,zz:np.stack([x,y,zz],1)
    # the belly/low ribs lead, upper chest and collarbones follow, neck and head give back part of it so the eyes stay level
    f=lambda s:(lambda q:q-q[0])(np.r_[np.roll(w[:-1],int(s*120)),np.roll(w[:-1],int(s*120))[:1]])
    Q=dict(Chest=r(-A['ch']*f(0),z,z),UpperChest=r(-A['uc']*f(lag),z,z),Neck=r(A['nk']*f(lag),z,z),Head=r(A['hd']*f(lag*1.5),z,z),LeftShoulder=r(z,-A['cl']*f(lag),A['cl']*-.25*f(lag)),RightShoulder=r(z,A['cl']*.94*f(lag*1.1),A['cl']*.25*f(lag*1.1)))
    write(nm,m,Q,respiraciones=len(B));t=sum(sum(b[:4]) for b in B);print('   ',len(B),'respiraciones,',round(len(B)/t*60,1),'por minuto; inspirar',round(np.mean([b[0] for b in B]),2),'s, soltar',round(np.mean([b[2] for b in B]),2),'s, pausa',round(np.mean([b[3] for b in B]),2),'s');return w
breathing('Breath_Calm',[(1.45,.10,2.05,.62,1.),(1.55,.06,2.25,.48,1.08),(1.35,.08,1.95,.75,.9),(1.62,.12,2.35,.55,1.15),(1.42,.05,2.0,.68,.96)],dict(ch=.55,uc=1.05,nk=.55,hd=.75,cl=1.1),7,.10)
# heavy: fast, high in the chest, one caught breath and one long let-go
breathing('Breath_Heavy',[(.62,.03,.88,.10,1.),(.58,.02,.82,.08,1.05,.06),(.66,.03,.94,.12,.95),(.55,.02,.78,.06,1.1,.1),(.48,.30,1.15,.16,1.28),(.60,.03,.86,.10,.92,.05),(.64,.03,.9,.09,1.02),(.57,.02,.84,.14,.98),(.70,.06,1.12,.20,1.15)],dict(ch=1.5,uc=2.7,nk=1.3,hd=1.7,cl=3.0),4,.05)
# ---- look poses: share of each bone; the turn of the head carries a little tilt and nod, as necks do
Y=dict(Spine=.03,Chest=.07,UpperChest=.12,Neck=.28,Head=.50);P=dict(Chest=.07,UpperChest=.12,Neck=.31,Head=.50)
def pose(nm,yaw,pitch):
    Q={}
    for b in Y:
        q=Ro.from_euler('z',yaw*Y[b],degrees=True);tilt=0.
        if b in('Neck','Head') and yaw: q=Ro.from_euler('y',-.05*yaw,degrees=True)*Ro.from_euler('x',.03*abs(yaw),degrees=True)*q
        if pitch and b in P: q=Ro.from_euler('x',-pitch*P[b],degrees=True)*q
        Q[b]=np.tile(np.degrees(q.as_rotvec()),(3,1))
    write(nm,3,Q,mira_grados=[yaw,pitch])
pose('Look_Left',70,0);pose('Look_Right',-70,0);pose('Look_Up',0,30);pose('Look_Down',0,-40)
