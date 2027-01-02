"""small tools on finished clips (G,H of 61 bones): local rotations, smoothing of a window, pin of a join"""
import sys;sys.path.insert(0,'/home/claude/scripts')
from h_rt import *
from scipy.ndimage import gaussian_filter1d as gf
_T={}
def body(n):
    if n not in _T: _T[n]=target(n) if n!='01' else base()
    return _T[n]
def loc(B,G): p=np.array(B.par);p[0]=0;L=tr(G[:,p])@G;L[:,0]=G[:,0];return L
def off(B,G,H): p=np.array(B.par);p[0]=0;return np.einsum('nbji,nbj->nbi',G[:,p],H-H[:,p])
def glo(B,L,O,r):
    G=np.zeros_like(L);H=np.zeros(L.shape[:2]+(3,));G[:,0]=L[:,0];H[:,0]=r
    for i in range(1,len(B.N)): p=B.par[i];G[:,i]=G[:,p]@L[:,i];H[:,i]=H[:,p]+np.einsum('nij,nj->ni',G[:,p],O[:,i])
    return G,H
def quat(L): 
    n,b=L.shape[:2];q=Ro.from_matrix(L.reshape(-1,3,3)).as_quat().reshape(n,b,4);s=np.sign((q[1:]*q[:-1]).sum(-1));s[s==0]=1;q[1:]*=np.cumprod(s,0)[...,None];return q
def suaviza(B,G,H,bones,a,b,sg):
    """gaussian on the local rotations of some bones between frames a and b (soft edges)"""
    L=loc(B,G);O=off(B,G,H);ix=[B.N.index(x) if isinstance(B.N,list) else list(B.N).index(x) for x in bones];q=quat(L[:,ix]);f=gf(q,sg,axis=0,mode='nearest');k=np.arange(len(G));w=np.clip(np.minimum((k-a)/sg,(b-k)/sg),0,1);w=(w*w*(3-2*w))[:,None,None];q=q*(1-w)+f*w;q/=np.linalg.norm(q,axis=-1,keepdims=True);L[:,ix]=Ro.from_quat(q.reshape(-1,4)).as_matrix().reshape(len(G),len(ix),3,3);return glo(B,L,O,H[:,0])
def rel(G,H,f): R=G[f,0];return R.T@G[f],(H[f]-H[f,0])@R
