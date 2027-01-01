"""exact join: the arms of one end of a clip become those of a given frame of another clip, the difference fading inside the clip (local rotations).
tr_pin.py clip.npz end(0|-1) other.npz frame fade_frames [all]    all = every bone, not only the arms"""
import sys,numpy as np
from scipy.spatial.transform import Rotation as Ro
r=np.load('/home/claude/work/FC/rig.npz');N=[str(x) for x in r['names']];par=r['par'];RR=r['R'].astype(float);RH=r['head'].astype(float)
def pin(f,end,o,k,m,all_=False):
    d=dict(np.load(f));e=np.load(o);G=d['G'].astype(float);H=d['H'].astype(float);n=len(G);A,AH=e['G'][k].astype(float),e['H'][k].astype(float);t=np.arange(n) if end==0 else n-1-np.arange(n);x=np.clip(1-t/m,0,1);w=x*x*x*(x*(6*x-15)+10);i0=0 if end==0 else n-1
    sel=[i for i in range(1,len(N)) if (all_ and not any(q in N[i] for q in('Leg','Foot','Toes','Knee'))) or any(q in N[i] for q in('UpperArm','LowerArm','Hand','Elbow','Thumb','Index','Middle','Ring','Little','Weapon'))]
    if not all_:
        R0=A[1]@G[i0,1].T;print('   tronco, diferencia en la union (grados)',np.degrees(max(np.linalg.norm(Ro.from_matrix(A[i]@G[i0,i].T).as_rotvec()) for i in range(1,8))).round(3),'| brazos',np.degrees(max(np.linalg.norm(Ro.from_matrix(A[i]@G[i0,i].T).as_rotvec()) for i in sel)).round(1))
    L={};
    for i in range(1,len(N)): p=par[i];L[i]=np.einsum('nji,njk->nik',G[:,p],G[:,i])
    for i in sel:
        p=par[i];T=A[p].T@A[i];v=Ro.from_matrix(L[i][i0].T@T).as_rotvec();L[i]=L[i]@Ro.from_rotvec(w[:,None]*v).as_matrix()
    for i in range(2,len(N)):
        p=par[i]
        if i in sel or p in sel: G[:,i]=G[:,p]@L[i]
        if (i in sel or p in sel): H[:,i]=H[:,p]+np.einsum('nij,j->ni',G[:,p]@RR[p].T,RH[i]-RH[p])
    d['G']=G;d['H']=H;np.savez(f,**d)
if __name__=='__main__': a=sys.argv;pin(a[1],int(a[2]),a[3],int(a[4]),int(a[5]),len(a)>6)
