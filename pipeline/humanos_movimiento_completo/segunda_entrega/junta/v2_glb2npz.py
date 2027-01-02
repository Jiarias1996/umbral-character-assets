"""clips of a delivered GLB of humano 01 back to 120 Hz npz (G,H of 61 bones).  v2_glb2npz.py file.glb outdir regex"""
import sys,json,struct,re,os,numpy as np
from scipy.spatial.transform import Rotation as Ro
from scipy.interpolate import CubicSpline
g,O,rx=sys.argv[1:4];os.makedirs(O,exist_ok=True);b=open(g,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];N=J['nodes'];par={c:i for i,x in enumerate(N) for c in x.get('children',[])};nid={x.get('name'):i for i,x in enumerate(N)}
T={5126:('<f4',4),5122:('<i2',2)}
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];t=T[a['componentType']][0];x=np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c);return x/32767. if t=='<i2' else x.astype(float)
ref=np.load('/home/claude/work/M/cmp/Walk.npz');nm=[str(x) for x in ref['names']];A=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
def world(a):
    ch={};L=0
    for q in a['channels']:
        if q['target']['path']=='weights': continue
        s=a['samplers'][q['sampler']];t=acc(s['input'])[:,0];L=max(L,round(t[-1]*60));ch[q['target']['node'],q['target']['path']]=(t,acc(s['output']))
    f=np.arange(L+1)/60.;R={};P={}
    def get(i):
        if i in R: return
        c=ch.get((i,'rotation'));d=ch.get((i,'translation'));ix=lambda c:np.arange(L+1) if len(c[0])==L+1 else np.searchsorted(c[0],f-1e-4).clip(0,len(c[1])-1)
        q=c[1][ix(c)] if c else np.tile(N[i].get('rotation',[0,0,0,1.]),(L+1,1));p=d[1][ix(d)] if d else np.tile(N[i].get('translation',[0,0,0.]),(L+1,1));r=Ro.from_quat(q)
        if i in par: get(par[i]);R[i]=R[par[i]]*r;P[i]=P[par[i]]+R[par[i]].apply(p)
        else: R[i]=r;P[i]=p
    for x in nm: get(nid[x])
    return np.stack([A@R[nid[x]].as_matrix() for x in nm],1),np.stack([P[nid[x]]@A.T for x in nm],1)
if rx=='TEST':
    G,H=world([a for a in J['animations'] if a['name']=='Walk'][0]);print(len(G),len(ref['G']),np.abs(G-ref['G'][::2]).max(),np.abs(H-ref['H'][::2]).max());sys.exit()
for a in J['animations']:
    c=a['name']
    if c.endswith('_InPlace') or not re.match(rx,c): continue
    G,H=world(a);m=len(G);t=np.arange(m);u=np.arange(2*m-1)/2.;q=np.stack([Ro.from_matrix(G[:,i]).as_quat() for i in range(len(nm))],1);s=np.sign((q[1:]*q[:-1]).sum(-1));s[s==0]=1;q[1:]*=np.cumprod(s,0)[...,None];loop=np.linalg.norm(H[-1]-H[-1,0]-H[0]+H[0,0])<1e-3 and 'Idle' in c
    Q=CubicSpline(t,q,axis=0)(u);Q/=np.linalg.norm(Q,axis=-1,keepdims=True);G2=Ro.from_quat(Q.reshape(-1,4)).as_matrix().reshape(len(u),len(nm),3,3);H2=CubicSpline(t,H,axis=0)(u);TV=H2[-1,0]-H2[0,0];np.savez(f'{O}/{c}.npz',names=nm,G=G2.astype(np.float32),H=H2,fps=120.,TV=TV,travel=-TV[1]);print(c,m,end=' ')
