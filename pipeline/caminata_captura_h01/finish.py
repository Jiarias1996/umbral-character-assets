"""last pass over a clip, joins untouched: a foot in the air turns smoothly (no one-frame kink after toe-off) and the knees lose the small
jerks that the change from one capture to the next leaves.   finish.py file ... [cyc:file]"""
import sys;_v=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts');from polish import *
import os
def smoothstep(x): x=np.clip(x,0,1);return x*x*x*(x*(6*x-15)+10)
SG=float(os.environ.get('SG','3.5'))
def air(G,H,cyc):
    n=len(G);c=clearance(G,H);e=np.ones(n) if cyc else smoothstep(np.arange(n)/10)*smoothstep((n-1-np.arange(n))/10)
    for s,F in full.items():
        f,t=I[F+'Foot'],I[F+'Toes'];z=H[:,t,2];w=smoothstep((z-np.sort(z)[:max(3,n//20)].mean()-.004)/.018)
        w=np.maximum(w,smoothstep((c[s]-.004)/.012))*e
        for j in(f,t):
            q=Ro_(G[:,j]);m=3*int(SG*2);
            if cyc: q=np.r_[q[-m-1:-1],q,q[1:m+1]]
            q=q*np.cumprod(np.r_[1,np.where((q[1:]*q[:-1]).sum(1)<0,-1,1)])[:,None];g=gf(q,SG,axis=0,mode='nearest');g=g[m:-m] if cyc else g;G[:,j]=slerp(G[:,j],Ro.from_quat(unit(g)).as_matrix(),w)
    return G
from scipy.spatial.transform import Rotation as Ro
Ro_=lambda M:Ro.from_matrix(M).as_quat()
for f in _v:
    cyc=f.startswith('cyc:');f=f[4:] if cyc else f;d=dict(np.load(f));G0,H0=d['G'].copy(),d['H'].copy();n=len(G0);G=air(G0.copy(),H0,cyc);cl0=clearance(G0,H0);cl=clearance(G,H0)
    # the sole keeps the height it had over the floor
    A={s:H0[:,I[F+'Foot']]+np.c_[np.zeros(n),np.zeros(n),np.where(cl0[s]>.004,np.maximum(.3*np.minimum(cl0[s],.01)-cl[s],0),0)] for s,F in full.items()};DR=np.einsum('nij,kj->nik',G[:,I['Hips']],RR[I['Hips']]);P=H0[:,I['Hips']]-np.einsum('nij,j->ni',DR,RH[I['Hips']]-hc);G,H,_=legs(G,P,A)
    for i in(I['Root'],): G[:,i],H[:,i]=G0[:,i],H0[:,i]
    cl=clearance(G,H);st={}
    for s,F in full.items():
        p=H[:,I[F+'Toes'],:2];u=np.r_[np.linalg.norm(np.diff(p,axis=0),axis=1),0]*1000;x=cl[s]<.0035;st[s]=x
    sg=float(os.environ.get('KS','4'));tg={s:target(knee(H,s),float(os.environ.get('KM','9')),3.,sg,cyc) for s in full};pin=None
    if not cyc:
        for s in full: k=knee(H,s);e=smoothstep(np.arange(n)/8)*smoothstep((n-1-np.arange(n))/8);tg[s]=k*(1-e)+tg[s]*e
        pin=(np.arange(n)<2)|(np.arange(n)>=n-2)
    fw=None
    h=np.einsum('nij,j->ni',DR,np.array([0,-1.,0]))[:,:2];h=np.stack([gf(h[:,0],12),gf(h[:,1],12)],1);h/=np.linalg.norm(h,axis=1,keepdims=True)
    G2,H2,x=polish(G,H,None,st,tg,dict(cyc=cyc,sw=(40.,3.),pz=(150.,3.),py=(300.,3.),step=6.,wk=1.,wks=1.,fwd=h,min=6.),pin);H2[:,I['Root']],G2[:,I['Root']]=H0[:,I['Root']],G0[:,I['Root']]
    if not cyc: G2[[0,1,-2,-1]],H2[[0,1,-2,-1]]=G0[[0,1,-2,-1]],H0[[0,1,-2,-1]]
    X=x['x'];print(f.split('/')[-1],'pelvis mm',(np.abs(X[:2]).max(1)*1000).round(1),'pies mm',(np.abs(X[2:]).max(1)*1000).round(1));d['G'],d['H']=G2,H2;np.savez(f,**d)
