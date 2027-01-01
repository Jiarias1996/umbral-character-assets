"""stock depth in the cheek, skin only. env RIG. fc_cheek.py clip.npz ..."""
import bpy,sys,os,numpy as np;sys.path.insert(0,'/home/claude/scripts')
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import props2
import scipy.sparse as s,scipy.sparse.csgraph as g
r=np.load(os.environ.get('RIG','/home/claude/work/FC/rig.npz'));N=list(r['names']);V=r['v'];W=r['W'].astype(float);t=r['tri'];R0=r['R'].astype(float);H0=r['head'];e=np.r_[t[:,:2],t[:,1:],t[:,[2,0]]]
l=g.connected_components(s.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(V),len(V))))[1];sk=l==np.argsort(-np.bincount(l))[1]
m=sk&(V[:,1]<.03)&(V[:,2]<1.64)&(V[:,2]>1.47);T=t[m[t].all(1)];rng=np.random.default_rng(1);o=props2.make('shotgun')[0].data;o.calc_loop_triangles();ov=np.array([x.co[:] for x in o.vertices]);ot=np.array([x.vertices[:] for x in o.loop_triangles])
oe=np.r_[ot[:,:2],ot[:,1:]];ol=g.connected_components(s.coo_matrix((np.ones(len(oe)),(oe[:,0],oe[:,1])),(len(ov),len(ov))))[1];CX=[]
for c in range(ol.max()+1):      # convex pieces of the gun that reach the cheek
    f=ot[ol[ot[:,0]]==c];cc=ov[ol==c].mean(0)
    if ov[ol==c][:,1].min()>-.1: continue
    nn=np.cross(ov[f[:,1]]-ov[f[:,0]],ov[f[:,2]]-ov[f[:,0]]);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12;nn*=np.sign(((ov[f[:,0]]-cc)*nn).sum(1))[:,None];CX.append((nn,(nn*ov[f[:,0]]).sum(1)))
k=rng.integers(0,len(T),20000);u=rng.random((20000,2));u[u.sum(1)>1]=1-u[u.sum(1)>1];U3=np.c_[1-u.sum(1),u]
use=np.where(W[m].max(0)>0)[0];w=N.index('WeaponSocket_R')
for c in sys.argv[1:]:
    d=np.load(c);D=[];n=len(d['G'])
    for f in range(0,n,max(1,n//24)):
        G=d['G'][f].astype(float);H=d['H'][f];X=np.zeros_like(V)
        for b in use: X[m]+=W[m,b][:,None]*((V[m]-H0[b])@(G[b]@R0[b].T).T+H[b])
        Q=((X[T[k]]*U3[:,:,None]).sum(1)-H[w])@G[w];mx=max((-(Q@n_.T-q_).max(1)).max()*1000 for n_,q_ in CX)
        D.append(mx)
    print(os.path.basename(c)[:-4],'hundido mm max %.1f med %.1f min %.1f'%(max(D),np.median(D),min(D)),flush=True)
