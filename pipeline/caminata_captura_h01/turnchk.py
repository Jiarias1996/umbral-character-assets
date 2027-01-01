"""joins (relative to the Root bone), accelerations, slip and floor of the turning clips"""
import sys;sys.path.insert(0,'/home/claude/scripts');import numpy as np
from scipy.spatial.transform import Rotation as Ro
D=sys.argv[1];r=np.load('/home/claude/work/rig.npz');N=[str(x) for x in r['names']];I={n:i for i,n in enumerate(N)};V=r['v'];Wt=r['W'];Wt=Wt/Wt.sum(1,keepdims=True);RR=r['R'];RH=r['head'];k=[q for q in range(len(N)) if N[q]!='Root' and 'Weapon' not in N[q]]
C={n:np.load(f'{D}/{n}.npz') for n in('Turn_Left_90','Turn_Right_90','Walk_Turn_Left_90','Walk_Turn_Right_90','Idle')};C['Walk']=np.load('/home/claude/work/c0702.npz')
def rel(d,i,v=False):
    R0=d['G'][i,0]@RR[0].T;h=(d['H'][i]-d['H'][i,0])@R0;g=np.einsum('ji,njk->nik',R0,d['G'][i]);j=i if i>=0 else len(d['G'])+i;a,b=(j-1,j) if j>0 else (0,1);return g,h,((d['H'][b]-d['H'][a])*120)@R0
for a,b in(('Idle','Turn_Left_90'),('Turn_Left_90','Idle'),('Idle','Turn_Right_90'),('Turn_Right_90','Idle'),('Walk','Walk_Turn_Left_90'),('Walk_Turn_Left_90','Walk'),('Walk','Walk_Turn_Right_90'),('Walk_Turn_Right_90','Walk')):
    g,h,v=rel(C[a],-1);g2,h2,v2=rel(C[b],0);an=np.degrees(Ro.from_matrix(np.einsum('nji,njk->nik',g[k],g2[k])).magnitude());dv=np.linalg.norm(v-v2,axis=1)[k];print(f'{a} -> {b}: {np.linalg.norm(h-h2,axis=1)[k].max()*1000:.2f} mm, {an.max():.2f}°, salto de velocidad {dv.max():.3f} m/s {N[k[dv.argmax()]]}')
B=['Hips','UpperChest','Head','LeftHand','RightHand','LeftLowerLeg','RightLowerLeg','LeftFoot','RightFoot']
for n in list(C)[:4]:
    d=C[n];a=np.linalg.norm(np.diff(d['H'][:,[I[b] for b in B]],2,axis=0),axis=-1)*14400;print(n,'acel '+' '.join(f'{b}:{a[:,i].max():.0f}@{a[:,i].argmax()}' for i,b in enumerate(B)))
    for s in('Left','Right'):
        q=Wt[:,[I[s+'Foot'],I[s+'Toes']]].sum(1)>.5;v=V[q];wt=Wt[q];P=[]
        for f in range(len(d['G'])): A=np.einsum('bij,bkj->bik',d['G'][f],RR);t=d['H'][f]-np.einsum('bij,bj->bi',A,RH);P.append(np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',wt,A),v)+wt@t)
        P=np.array(P);z=P[:,:,2];sp=np.linalg.norm(np.diff(P[:,:,:2],axis=0),axis=2)*1000;con=(z[:-1]<.004)&(z[1:]<.004);low=np.where(con.any(1),np.where(con,sp,1e9).min(1),0);sl=np.where(con,sp,0).max(1);print(f'  {s}: desliza máx {sl.max():.1f} mm en {np.argsort(-sl)[:4].tolist()}, punto más quieto {low.max():.1f} mm, piso mín {z.min()*1000:.1f} mm en {z.min(1).argmin()}')
