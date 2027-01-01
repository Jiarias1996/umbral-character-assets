"""smallest extra arm abduction per frame that keeps forearm and hand outside hips/thighs (mesh test), smoothed. args: npz out.npz tol_mm"""
import bpy,numpy as np,sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from scipy.spatial.transform import Rotation as Ro
from scipy.ndimage import maximum_filter1d,median_filter,gaussian_filter1d
d=np.load(sys.argv[1]);r=np.load(sys.argv[4] if len(sys.argv)>4 else '/home/claude/work/rig.npz');tol=float(sys.argv[3])/1000;N=[str(x) for x in r['names']];I={n:i for i,n in enumerate(N)};V=r['v'];W=r['W'];W=W/np.maximum(W.sum(1,keepdims=True),1e-9);tri=r['tri'];RR=r['R'];RH=r['head']

_dirs=[Vector(x).normalized() for x in((1,.13,.07),(-1,.11,-.05),(.09,1,.12),(-.07,-1,.1),(.05,.08,1))]
def inside(tr,p):
    """robust inside test: parity of ray crossings in five directions, majority vote"""
    v=0
    for d_ in _dirs:
        o=Vector(p);n_=0
        for _ in range(24):
            h=tr.ray_cast(o,d_,3.0)
            if h[0] is None: break
            n_+=1;o=h[0]+d_*1e-4
        v+=n_%2
    return v>=3
GRID=sorted([(a,r_) for a in range(0,17,2) for r_ in range(0,31,5)],key=lambda x:x[0]*1.5+x[1])
ix=lambda f:[i for i,n in enumerate(N) if f(n)]
body_w=W[:,ix(lambda n:n in('Hips','Spine','Chest','UpperChest') or any(k in n for k in('Leg','Knee')))].sum(1)
n=len(d['G'])-1;fr=np.arange(0,n,int(sys.argv[5]) if len(sys.argv)>5 else 6);res={'Left':[],'Right':[]}
T=tri[(body_w>.85)[tri].all(1)]
for f in fr:
    A=np.einsum('bij,bkj->bik',d['G'][f],RR);t=d['H'][f]-np.einsum('bij,bj->bi',A,RH);P=np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',W,A),V)+W@t
    tr=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(x) for x in T]);th=d['G'][f][I['UpperChest']]@RR[I['UpperChest']].T
    for s,sg in(('Left',1),('Right',-1)):
        sel=np.where((W[:,ix(lambda n:n.startswith(s) and any(k in n for k in('LowerArm','Hand','Thumb','Index','Middle','Ring','Little')))].sum(1)>.9))[0][::2];o=d['H'][f][I[s+'UpperArm']]
        e_=d['H'][f][I[s+'LowerArm']];up=(o-e_)/np.linalg.norm(o-e_)
        def dep(a,r_):
            Q=(P[sel]-o)@Ro.from_rotvec(np.radians(sg*r_)*up).as_matrix().T;Q=Q@Ro.from_rotvec(np.radians(-sg*a)*th[:,1]).as_matrix().T+o;ds=[]
            for q in Q:
                l,nn,_,dist=tr.find_nearest(Vector(q),.12)
                if l is not None and (Vector(q)-l).dot(nn)<0 and dist>tol and inside(tr,q): ds.append(dist)
            ds=sorted(ds);return ds[-3] if len(ds)>2 else 0
        best=(9,0,0)
        for a,r_ in GRID:
            q=dep(a,r_)
            if q<best[0]-.001: best=(q,a,r_)
            if q<=tol: break
        res[s].append(best)
out={}
for s in res:
    q=np.array(res[s],float);print(s,'abd',q[:,1].astype(int),'rot',q[:,2].astype(int),'resto mm',(q[:,0]*1000).astype(int))
    for k,c in((1,''),(2,'r')):
        y=median_filter(q[:,k],3,mode='wrap');y=np.maximum(y,np.percentile(y,35));y=np.interp(np.arange(n),np.r_[fr,n],np.r_[y,y[0]]);y=gaussian_filter1d(maximum_filter1d(y,9,mode='wrap'),8,mode='wrap');out[c+s[0]]=np.r_[y,y[0]]
np.savez(sys.argv[2],**out)
