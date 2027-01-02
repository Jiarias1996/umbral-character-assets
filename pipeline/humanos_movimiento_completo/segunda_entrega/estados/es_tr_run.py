"""Scared_Run: pelvis, legs, feet and travel are those of the captured Run already in use (two cycles, CMU 09_07); trunk, head, clavicles and arms come from a captured
run of somebody who feels followed (100STYLE Followed), matched step by step.   tr_run.py out.npz     + resample: tr_run.py 120 in.npz out.npz"""
import sys;_a=sys.argv[1:];sys.argv=['x'];sys.path.insert(0,'/home/claude/scripts')
import os;os.environ.setdefault('W_','/home/claude/work/N/')
import numpy as np,json
from scipy.spatial.transform import Rotation as Ro
from compose import slerp,N,I,par,RR,RH,smoothstep
def fk(G,H0):
    H=np.zeros((len(G),len(N),3));H[:,1]=H0
    for i in range(2,len(N)): p=par[i];H[:,i]=H[:,p]+np.einsum('nij,j->ni',G[:,p]@RR[p].T,RH[i]-RH[p])
    return H
def resamp(G,H,m,TV=None):
    n=len(G)-1;x=np.linspace(0,n,m+1);i=np.minimum(x.astype(int),n-1);w=x-i;Q=np.zeros((m+1,)+G.shape[1:])
    from scipy.interpolate import CubicSpline
    for b in range(G.shape[1]):
        q=Ro.from_matrix(G[:,b]).as_quat();q*=np.cumprod(np.r_[1,np.where((q[1:]*q[:-1]).sum(1)<0,-1,1)])[:,None];z=CubicSpline(np.arange(n+1),q)(x);Q[:,b]=Ro.from_quat(z).as_matrix()
    return Q,CubicSpline(np.arange(n+1),H)(x)
def strikes(H,s,fps):   # foot most in front of the pelvis
    y=-(H[:-1,I[s+'Foot'],1]-H[:-1,1,1]);return y
if __name__=='__main__':
    if _a[0]=='120':
        d=dict(np.load(_a[1]));n=len(d['G'])-1;m=int(round(n/float(d['fps'])*120));m+=m%2;G,H=resamp(d['G'].astype(float),d['H'].astype(float),m);o={k:d[k] for k in('names','TV','travel')};np.savez(_a[2],G=G,H=H,fps=120.,ev=json.dumps({'L':[],'R':[]}),**o);print(n,'->',m);sys.exit()
    R=np.load('/home/claude/work/N/cmp/Run.npz');g,h=R['G'].astype(float),R['H'].astype(float);L=len(g)-1;TV=np.array(R['TV'],float) if 'TV' in R else np.array([0,-float(R['travel']),0]);G=np.concatenate([g[:-1],g]);H=np.concatenate([h[:-1],h+TV]);n=2*L
    F=np.load('/home/claude/work/V2/estados/w/r3_r.npz');fg,fh=resamp(F['G'].astype(float),F['H'].astype(float),n)
    # the phase: thigh swing of both, best shift
    th=lambda G_:np.stack([np.einsum('nji,nj->ni',G_[:-1,1],G_[:-1,I[s+'UpperLeg'],:,1])[:,1:] for s in('Left','Right')],1).reshape(n,-1)
    a,b=th(G),th(fg);a=a-a.mean(0);b=b-b.mean(0);c=[(a*np.roll(b,k,0)).sum()/np.sqrt((a*a).sum()*(b*b).sum()) for k in range(n)];k=int(np.argmax(c));print('desfase',k,'parecido de piernas',round(c[k],3))
    fg=np.concatenate([np.roll(fg[:-1],k,0),np.roll(fg[:-1],k,0)[:1]])
    up=[i for i in range(2,len(N)) if not any(q in N[i] for q in('Leg','Foot','Toes','Knee'))];
    for i in up: p=par[i];l=np.einsum('nji,njk->nik',fg[:,p],fg[:,i]);G[:,i]=G[:,p]@l
    Hn=fk(G,H[:,1]);Hn[:,0]=H[:,0];print('piernas iguales, mm',np.abs(Hn[:,51:]-H[:,51:]).max()*1000)
    np.savez(_a[0],names=N,G=G,H=Hn,fps=120.,TV=TV*2,travel=float(np.linalg.norm(TV*2)),ev=json.dumps({'L':[],'R':[]}));print('Scared_Run',n,'cuadros',n/120,'s',np.linalg.norm(TV)*2/(n/120),'m/s')
