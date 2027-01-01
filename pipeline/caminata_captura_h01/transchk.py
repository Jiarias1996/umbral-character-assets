"""joins, accelerations, foot slip and floor of the composed clips"""
import sys,json;sys.path.insert(0,'/home/claude/scripts');import numpy as np
from scipy.spatial.transform import Rotation as Ro
D=sys.argv[1];r=np.load('/home/claude/work/rig.npz');N=[str(x) for x in r['names']];I={n:i for i,n in enumerate(N)};V=r['v'];Wt=r['W'];Wt=Wt/Wt.sum(1,keepdims=True);RR=r['R'];RH=r['head']
L=lambda p:np.load(p);c={k:L(f'{D}/{k}.npz') for k in('Walk_To_Run','Run_To_Walk','Run_Stop')};w=L('/home/claude/work/c0702.npz');ru=L('/home/claude/work/r0907.npz');idl=L(f'{D}/Idle.npz')
def rel(d,i): H=d['H'][i]-d['H'][i,I['Root']];return d['G'][i],H
def join(a,i,b,j,t):
    ga,ha=rel(a,i);gb,hb=rel(b,j);va=(a['H'][i]-a['H'][i-1])*120;vb=(b['H'][j+1]-b['H'][j])*120;k=[q for q in range(len(N)) if N[q]!='Root' and 'Weapon' not in N[q]]
    an=np.degrees(Ro.from_matrix(np.einsum('nji,njk->nik',ga[k],gb[k])).magnitude());print(f'{t}: posición máx {np.linalg.norm(ha-hb,axis=1)[k].max()*1000:.2f} mm, giro máx {an.max():.2f}° {N[k[an.argmax()]]}, salto de velocidad máx {np.linalg.norm(va-vb,axis=1)[k].max():.3f} m/s {N[k[np.linalg.norm(va-vb,axis=1)[k].argmax()]]}')
join(w,-1,c['Walk_To_Run'],0,'caminata->a correr');join(c['Walk_To_Run'],-1,ru,0,'a correr->carrera');join(ru,-1,c['Run_To_Walk'],0,'carrera->a caminar');join(c['Run_To_Walk'],-1,w,0,'a caminar->caminata');join(ru,-1,c['Run_Stop'],0,'carrera->frenada');join(c['Run_Stop'],-1,idl,0,'frenada->quieto')
sj={k:L(f'/home/claude/work/{k}.npz') for k in('j55','j57')}
B=['Hips','UpperChest','Head','LeftHand','RightHand','LeftLowerLeg','RightLowerLeg','LeftFoot','RightFoot']
ac=lambda H:np.linalg.norm(np.diff(H,2,axis=0),axis=-1)*14400
for k,d in list(c.items())+[('captura 16_55',sj['j55']),('captura 16_57',sj['j57']),('caminata',w),('carrera',ru)]: a=ac(d['H'][:,[I[b] for b in B]]);print(f'{k:17s} acel '+' '.join(f'{b}:{a[:,i].max():.0f}@{a[:,i].argmax()}' for i,b in enumerate(B)))
for k,d in c.items():
    for s in('Left','Right'):
        q=Wt[:,[I[s+'Foot'],I[s+'Toes']]].sum(1)>.5;v=V[q];wt=Wt[q];P=[]
        for f in range(len(d['G'])): A=np.einsum('bij,bkj->bik',d['G'][f],RR);t=d['H'][f]-np.einsum('bij,bj->bi',A,RH);P.append(np.einsum('vij,vj->vi',np.einsum('vb,bij->vij',wt,A),v)+wt@t)
        P=np.array(P);z=P[:,:,2];sp=np.linalg.norm(np.diff(P[:,:,:2],axis=0),axis=2)*1000;con=(z[:-1]<.004)&(z[1:]<.004);sl=np.where(con,sp,0).max(1);air=z.min(1);print(f'  {k} {s}: desliza máx {sl.max():.1f} mm en {np.argsort(-sl)[:4].tolist()}, piso mín {z.min()*1000:.1f} mm en {z.min(1).argmin()}')
