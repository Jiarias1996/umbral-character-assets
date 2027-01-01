import sys;sys.path.insert(0,'/home/claude/scripts')
from src import *;from gait import metrics
from scipy.signal import butter,filtfilt
K=['hips','sp1','sp2','sp3','neck','neck1','head']+[s+k for s in'LR' for k in('ua','fa','th','sh','ft','toe')]
def rotd(a,b): return np.degrees(np.arccos(np.clip((np.einsum('...ji,...jk->...ik',a,b).trace(axis1=-2,axis2=-1)-1)/2,-1,1)))
for i in('07_01','07_02','07_03','07_06','07_07','07_08','16_15','16_58','16_31','35_01','35_02','35_03','08_02','49_01'):
    try:S=Src(f'/home/claude/mocap/cmu/{i}.bvh')
    except FileNotFoundError: continue
    r,ev=metrics(S.J,S.fps);b,a=butter(3,8/60);ns={k:np.sqrt(np.mean((S.J[k]-filtfilt(b,a,S.J[k],axis=0))**2))*1000 for k in('Lhand','Rhand','head','Lsh','Lft','Rft')}
    out=[]
    for m in(1,2):
        T=np.mean(np.r_[np.diff(ev['L'][0]),np.diff(ev['R'][0])]);best=(9e9,)
        for L in range(int(T*m-4*m),int(T*m+4*m)+1):
            for f in range(3,S.n-L-3):
                d=np.array([rotd(S.R[k][f],S.R[k][f+L]) for k in K]);z=abs(S.J['hips'][f,2]-S.J['hips'][f+L,2])*100
                c=d.mean()+z
                if c<best[0]: best=(c,f,L,d.mean().round(1),d.max().round(1),K[d.argmax()],round(z,1))
        out.append(best[1:])
    print(i,'noise_mm',{k:round(v,1) for k,v in ns.items()},out,'fingerbase',np.degrees(np.ptp(S.b.R[1:,S.b.i('LeftFingerBase')][:,[1,2],[0,0]],axis=0)).round(1),'faTwist',np.degrees(np.ptp(S.b.R[1:,S.b.i('LeftForeArm')][:,[1,2,0],[0,0,1]],axis=0)).round(1))
