"""Canonical source loader: Blender axes (Z up), subject walking along -Y, left = +X, original proportions and timing."""
import numpy as np,sys
sys.path.insert(0,'/home/claude/scripts')
from bvh import BVH
CMU=0.0254/0.45
MAP={'cmu':dict(hips='Hips',sp1='LowerBack',sp2='Spine',sp3='Spine1',neck='Neck',neck1='Neck1',head='Head',cla='Shoulder',ua='Arm',fa='ForeArm',hand='Hand',th='UpLeg',sh='Leg',ft='Foot',toe='ToeBase'),
 'xs':dict(hips='Hips',sp1='Chest',sp2='Chest2',sp3='Chest4',neck='Neck',neck1='Neck',head='Head',cla='Collar',ua='Shoulder',fa='Elbow',hand='Wrist',th='Hip',sh='Knee',ft='Ankle',toe='Toe')}
C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
class Src:
    def __init__(s,path,a=None,b=None,heading=None):
        s.kind='xs' if '100style' in path else 'cmu';B=BVH(path,0.01 if s.kind=='xs' else CMU);s.b=B;s.fps=B.fps;M=MAP[s.kind]
        if s.kind=='cmu' and a is None: a=1
        sl=slice(a,b);P=np.einsum('ij,nkj->nki',C,B.P)[sl];G=(C@B.G@C.T)[sl]
        ends={k:np.einsum('ij,nj->ni',C,B.end(k))[sl] for k in B.ends}
        h=P[:,0];d=h[-1]-h[0] if heading is None else heading;ang=np.arctan2(d[0],-d[1]);c,q=np.cos(-ang),np.sin(-ang);Z=np.array([[c,-q,0],[q,c,0],[0,0,1]])
        o=h[0]*[1,1,0];s.P=np.einsum('ij,nkj->nki',Z,P-o);s.G=Z@G;s.ends={k:np.einsum('ij,nj->ni',Z,v-o) for k,v in ends.items()}
        s.Zrot=Z;s.n=len(s.P);s.M=M;s.names=B.names;s.par=B.par
        # common dictionary of joints
        J={};R={}
        for k in('hips','sp1','sp2','sp3','neck','neck1','head'): J[k]=s.P[:,B.i(M[k])];R[k]=s.G[:,B.i(M[k])]
        for S_ in('Left','Right'):
            for k in('cla','ua','fa','hand','th','sh','ft','toe'): J[S_[0]+k]=s.P[:,B.i(S_+M[k])];R[S_[0]+k]=s.G[:,B.i(S_+M[k])]
            J[S_[0]+'toeend']=s.ends[S_+M['toe']]
        J['headend']=s.ends['Head'];s.J=J;s.R=R
def ang(a,b): return np.degrees(np.arccos(np.clip((a*b).sum(-1)/np.linalg.norm(a,axis=-1)/np.linalg.norm(b,axis=-1),-1,1)))
def unit(v): return v/np.linalg.norm(v,axis=-1,keepdims=True)
